"""Start or reuse the qualified loopback issuer. No command grants authority."""

from contextlib import closing
import http.client
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import socket
import sqlite3
import ssl
import subprocess
import sys
import tempfile
import time

from . import issuer_identity as identity
from . import issuer_policy
from .issuer_policy import LIMIT, SHA256, MissingMandate, Policy, check_window, decode, now, read_file, require
from .promotion import CONTROL_ROOT

PROTOCOL = "iacockpit-attestation-v1"
HOST = "127.0.0.1"
PORT = 9443
ERRORS = (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, RuntimeError,
          http.client.HTTPException, sqlite3.Error, subprocess.SubprocessError, identity.IdentityError,
          MissingMandate)


def client_files(policy):
    target = policy.identity.parent / "attestation-service"
    files = {name: read_file(policy.identity / name, 65536) for name in ("ca.pem", "client.pem", "client.key")}
    files["installation.sha256"] = (policy.installation + "\n").encode("ascii")
    if not target.exists(follow_symlinks=False):
        with tempfile.TemporaryDirectory(dir=target.parent) as temp:
            stage = Path(temp) / "client"
            stage.mkdir(mode=0o777 if os.name == "nt" else 0o700)
            identity._restrict(stage)
            for name, data in files.items():
                with (stage / name).open("xb") as stream:
                    stream.write(data)
                if os.name != "nt":
                    (stage / name).chmod(0o600)
            try:
                identity._publish(stage, target)
            except OSError:
                if not target.exists(follow_symlinks=False):
                    raise
    require(target.resolve(strict=True) == target and {p.name for p in target.iterdir()} == files.keys())
    if os.name == "nt":
        script = """
        $ErrorActionPreference = 'Stop'
        $sid = [Security.Principal.WindowsIdentity]::GetCurrent().User
        foreach ($name in '.', 'ca.pem', 'client.pem', 'client.key', 'installation.sha256') {
            $acl = Get-Acl -LiteralPath $name
            $rules = $acl.GetAccessRules($true, $true, [Security.Principal.SecurityIdentifier])
            if (($name -eq '.' -and !$acl.AreAccessRulesProtected) -or
                $rules.Count -ne 1 -or $rules[0].IdentityReference -ne $sid -or
                $rules[0].AccessControlType -ne 'Allow') { exit 1 }
        }
        """
        identity._run(identity.SYSTEM / "WindowsPowerShell/v1.0/powershell.exe", "-NoProfile",
                      "-NonInteractive", "-Command", script, cwd=target)
    else:
        for path in (target, *target.iterdir()):
            info = path.lstat()
            require(info.st_uid == os.getuid() and not info.st_mode & 0o077)
    require(all(read_file(target / name, 65536) == data for name, data in files.items()))
    return target


def tls(directory, role):
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER if role == "server" else ssl.PROTOCOL_TLS_CLIENT)
    context.verify_mode = ssl.CERT_REQUIRED
    context.load_verify_locations(cafile=directory / "ca.pem")
    context.load_cert_chain(directory / (role + ".pem"), directory / (role + ".key"), password=b"")
    return context


def certificate(directory, role):
    return ssl.PEM_cert_to_DER_cert(read_file(directory / (role + ".pem"), 65536).decode("ascii"))


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        # Paths, nonces and evidence must never be logged.
        pass

    def send_error(self, code, *args):
        self.send_response_only(code)
        self.end_headers()
        self.close_connection = True

    def exchange(self):
        try:
            require(self.connection.getpeercert(binary_form=True) == self.server.client)
            nonce = self.headers["X-Attestation-Nonce"]
            require(self.headers.get_all("X-Attestation-Nonce") == [nonce] and SHA256.fullmatch(nonce)
                    and "Transfer-Encoding" not in self.headers and "Expect" not in self.headers)
            length = self.headers.get_all("Content-Length", [])
            binding = None
            if self.command == "PUT":
                require(self.headers.get_all("Content-Type") == ["application/json"] and len(length) == 1
                        and re.fullmatch("[1-9][0-9]{0,3}", length[0]) and int(length[0]) <= LIMIT)
                body = self.rfile.read(int(length[0]))
                require(len(body) == int(length[0]))
                binding = decode(body)
                require(isinstance(binding, dict))
            else:
                require(not length or length == ["0"])
            policy = self.server.policy
            identity._check_permissions(policy.identity)
            end = policy.mandate["expiresAtMs"]
            if self.path == "/v1/status":
                require(self.command == "GET" and policy.authorize() == policy.mandate)
                result = dict(state="READY")
            else:
                match = re.fullmatch("/v1/attestations/([a-f0-9]{64})", self.path)
                require(match)
                result = policy.resolve(match[1], binding)
                end = min(end, result.pop("deadline", end))
            start = now()
            require(start < end)
            raw = json.dumps(dict(protocol=PROTOCOL, installationSha256=policy.installation, qualified=True,
                                  nonce=nonce, issuedAtMs=start, expiresAtMs=min(end, start + 30000),
                                  **result)).encode()
            require(len(raw) <= LIMIT)
        except ERRORS:
            self.send_error(403)
            return
        self.send_response_only(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    do_GET = do_PUT = exchange


class Server(HTTPServer):
    allow_reuse_address = False

    def server_bind(self):
        if os.name == "nt":
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()

    def get_request(self):
        connection, address = super().get_request()
        connection.settimeout(5)
        return self.context.wrap_socket(connection, server_side=True), address

    def handle_error(self, request, client_address):
        # Close unexpected failures without emitting a traceback or request data.
        pass


def server(config_path):
    policy = Policy(config_path, identity.inspect_identity())
    context = tls(policy.identity, "server")
    instance = Server((HOST, PORT), Handler)
    try:
        client_files(policy)
        instance.policy = policy
        instance.context = context
        instance.client = certificate(policy.identity, "client")
        return instance
    except BaseException:
        instance.server_close()
        raise


def serve(config_path):
    with server(config_path) as instance:
        instance.timeout = 1
        policy = instance.policy
        authority = issuer_policy.AUTHORITY
        # Retire our own listener on configuration drift, renewal or revocation.
        while (now() < policy.mandate["expiresAtMs"]
               and not (authority / "revoked.json").exists(follow_symlinks=False)
               and not (policy.identity / "revoked.json").exists(follow_symlinks=False)
               and policy.read_config() == policy.config
               and decode(read_file(authority / "mandate.json")) == policy.mandate):
            instance.handle_request()


def ready(policy, context):
    nonce = secrets.token_hex(32)
    with closing(http.client.HTTPSConnection(HOST, PORT, context=context, timeout=5)) as connection:
        connection.connect()
        require(connection.sock.getpeercert(binary_form=True) == certificate(policy.identity, "server"))
        connection.request("GET", "/v1/status", headers={"X-Attestation-Nonce": nonce})
        response = connection.getresponse()
        raw = response.read(LIMIT + 1)
        require(response.status == 200 and len(raw) <= LIMIT and "Transfer-Encoding" not in response.headers
                and response.headers.get_all("Content-Length") == [str(len(raw))]
                and response.headers.get_all("Content-Type") == ["application/json"])
    reply = decode(raw)
    check_window(reply)
    require(reply["expiresAtMs"] - reply["issuedAtMs"] <= 300000
            and reply == dict(protocol=PROTOCOL, installationSha256=policy.installation, nonce=nonce,
                              qualified=True, state="READY", issuedAtMs=reply["issuedAtMs"],
                              expiresAtMs=reply["expiresAtMs"]) and reply["qualified"] is True)


def launch(config_path):
    options = (dict(creationflags=subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP)
               if os.name == "nt" else dict(start_new_session=True))
    bootstrap = "import sys; sys.path.insert(0,sys.argv.pop(1)); from ci.issuer import main; sys.exit(main())"
    return subprocess.Popen([sys.executable, "-I", "-B", "-c", bootstrap, str(CONTROL_ROOT),
                             "serve", "--config", str(config_path)], cwd=CONTROL_ROOT,
                            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            **options)


def ensure(config_path):
    policy = Policy(config_path, identity.prepare())
    context = tls(policy.identity, "client")
    try:
        ready(policy, context)
    except ConnectionRefusedError:
        process = launch(config_path)
        deadline = time.monotonic() + 20
        while True:
            time.sleep(0.25)
            try:
                ready(policy, context)
                break
            except ConnectionRefusedError:
                if process.poll() is not None or time.monotonic() >= deadline:
                    raise
    client_files(policy)
    require(policy.authorize() == policy.mandate)


def main():
    if len(sys.argv) != 4 or sys.argv[1] not in ("ensure", "serve") or sys.argv[2] != "--config":
        print("Usage: python -B -m ci.issuer ensure --config CONFIG")
        return 2
    try:
        path = Path(sys.argv[3]).absolute()
        if sys.argv[1] == "serve":
            serve(path)
            return 0
        ensure(path)
    except MissingMandate:
        print("Issuer BLOCKED. Independent strict attestation mandate missing. Contact the operator.")
        return 2
    except identity.IdentityError as error:
        print("Issuer BLOCKED.", error)
        return 2
    except ERRORS:
        print("Issuer BLOCKED. Check mandate, permissions, installation, registry and loopback service.")
        return 2
    print("Issuer READY")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
