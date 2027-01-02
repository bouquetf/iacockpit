"""Prepare private loopback TLS credentials without starting or authorizing an issuer."""

import ctypes
import os
from pathlib import Path
import re
import secrets
import ssl
import stat
import subprocess
import sys
import tempfile

FILES = ("ca.pem", "server.pem", "server.key", "client.pem", "client.key")
OPENSSL = "C:/Program Files/Git/usr/bin/openssl.exe" if os.name == "nt" else "/usr/bin/openssl"
SYSTEM = Path("C:/Windows/System32")
INVALID = "Check identity files, permissions and certificate validity. No replacement was attempted."
UNAVAILABLE = "Check the private profile, OpenSSL and system permissions before retrying."


class IdentityError(Exception):
    """Expose only fixed messages at the command boundary."""


def _run(*args, cwd, data=b""):
    return subprocess.run(args, cwd=cwd, input=data, capture_output=True, check=True, timeout=10,
                          env=dict(os.environ, OPENSSL_CONF="/dev/null")).stdout


def _restrict(directory):
    if os.name == "nt":
        account = _run(SYSTEM / "whoami.exe", "/user", "/fo", "csv", "/nh", cwd=directory)
        sid = re.search(rb"S-1-[0-9-]+", account)
        if not sid:
            raise IdentityError(UNAVAILABLE)
        _run(SYSTEM / "icacls.exe", ".", "/inheritance:r", "/grant:r",
             f"*{sid[0].decode('ascii')}:(OI)(CI)F", cwd=directory)


def _check_permissions(directory):
    if os.name == "nt":
        # Verify the effective ACL on each file as well as the protected parent DACL.
        script = """
        $ErrorActionPreference = 'Stop'
        $sid = [Security.Principal.WindowsIdentity]::GetCurrent().User
        foreach ($name in '.', 'ca.pem', 'server.pem', 'server.key', 'client.pem', 'client.key') {
            $acl = Get-Acl -LiteralPath $name
            $rules = $acl.GetAccessRules($true, $true, [Security.Principal.SecurityIdentifier])
            if (($name -eq '.' -and !$acl.AreAccessRulesProtected) -or
                $rules.Count -ne 1 -or $rules[0].IdentityReference -ne $sid -or
                $rules[0].AccessControlType -ne 'Allow') { exit 1 }
        }
        """
        _run(SYSTEM / "WindowsPowerShell/v1.0/powershell.exe", "-NoProfile", "-NonInteractive",
             "-Command", script, cwd=directory)
    else:
        for path in (directory, *(directory / name for name in FILES)):
            info = path.lstat()
            if info.st_uid != os.getuid() or info.st_mode & 0o077:
                raise IdentityError(INVALID)


def _generate(directory):
    def key(*options):
        return _run(OPENSSL, "genpkey", "-algorithm", "EC", "-pkeyopt",
                    "ec_paramgen_curve:prime256v1", *options, cwd=directory, data=password)

    def issue(name, *options):
        return _run(OPENSSL, "req", "-new", "-x509", "-batch", "-days", "365", "-subj",
                    "/CN=iacockpit-" + name, "-passin", "stdin", *options, cwd=directory, data=password)

    # Git OpenSSL requires a file for -CAkey. Keep its one-time password only in memory.
    password = secrets.token_hex(32).encode() + b"\n"
    authority = directory / "temporary.key"
    authority.write_bytes(key("-aes-256-cbc", "-pass", "stdin"))
    (directory / "ca.pem").write_bytes(issue("ca", "-key", authority.name, "-addext",
                                             "basicConstraints=critical,CA:TRUE,pathlen:0",
                                             "-addext", "keyUsage=critical,keyCertSign"))
    for role in ("server", "client"):
        path = directory / (role + ".key")
        path.write_bytes(key())
        options = ("-addext", "subjectAltName=IP:127.0.0.1") if role == "server" else ()
        certificate = issue(role, "-CA", "ca.pem", "-CAkey", authority.name, "-key", path.name,
                            "-addext", "basicConstraints=critical,CA:FALSE", "-addext",
                            "extendedKeyUsage=" + role + "Auth", *options)
        (directory / (role + ".pem")).write_bytes(certificate)
    authority.unlink()
    if os.name != "nt":
        for name in FILES:
            (directory / name).chmod(0o600)


def _validate(directory):
    if directory.resolve(strict=True) != directory or not stat.S_ISDIR(directory.lstat().st_mode):
        raise IdentityError(INVALID)
    if (directory / "revoked.json").exists(follow_symlinks=False):
        raise IdentityError("Identity revoked. Contact the independent operator.")
    for name in FILES:
        path = directory / name
        info = path.lstat()
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 65536
                or path.resolve(strict=True) != path):
            raise IdentityError(INVALID)
    _check_permissions(directory)
    for name in FILES:
        label = b"PRIVATE KEY" if name.endswith(".key") else b"CERTIFICATE"
        if not re.fullmatch(b"-----BEGIN " + label + b"-----\n[A-Za-z0-9+/=\n]+-----END "
                            + label + b"-----\n", (directory / name).read_bytes()):
            raise IdentityError(INVALID)
    for role in ("server", "client"):
        cert = role + ".pem"
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER if role == "server" else ssl.PROTOCOL_TLS_CLIENT)
        context.load_cert_chain(directory / cert, directory / (role + ".key"), password=b"")
        options = ("-verify_ip", "127.0.0.1") if role == "server" else ()
        _run(OPENSSL, "verify", "-check_ss_sig", "-trusted", "ca.pem", "-purpose", "ssl" + role,
             *options, cert, cwd=directory)


def _publish(source, target):
    """Publish without replacing even an empty directory created by a concurrent writer."""
    if os.name == "nt":
        source.rename(target)
    else:
        # POSIX rename can silently replace an empty directory. Require Linux RENAME_NOREPLACE.
        rename = getattr(ctypes.CDLL(None, use_errno=True), "renameat2", None)
        if not rename or rename(-100, os.fsencode(source), -100, os.fsencode(target), 1):
            raise OSError(ctypes.get_errno(), "Cannot publish identity")


def _identity(create):
    reason = UNAVAILABLE
    try:
        home = Path.home()
        parent = home / ".iacockpit-ci"
        directory = parent / "attestation-issuer"
        if (not home.is_absolute() or home.resolve(strict=True) != home or parent.resolve() != parent
                or directory.is_relative_to(Path(__file__).resolve().parents[1])
                or any((root / ".git").exists() for root in directory.parents)):
            raise IdentityError(UNAVAILABLE)
        if os.name == "posix" and parent.exists():
            info = parent.lstat()
            if info.st_uid != os.getuid() or info.st_mode & 0o022:
                raise IdentityError(UNAVAILABLE)
        if create and not directory.exists(follow_symlinks=False):
            parent.mkdir(mode=0o700, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=parent) as temporary:
                stage = Path(temporary) / "identity"
                stage.mkdir(mode=0o777 if os.name == "nt" else 0o700)
                _restrict(stage)
                _generate(stage)
                _validate(stage)
                try:
                    _publish(stage, directory)
                except OSError:
                    if not directory.exists(follow_symlinks=False):
                        raise
        reason = INVALID
        _validate(directory)
        return directory
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
        raise IdentityError(reason) from None


def prepare():
    """Create a private identity once or validate the existing one."""
    return _identity(True)


def inspect_identity():
    """Validate an existing installation without provisioning anything."""
    return _identity(False)


def main():
    if sys.argv[1:] != ["prepare"]:
        print("Usage: python -B -m ci.issuer_identity prepare")
        return 2
    try:
        prepare()
    except IdentityError as error:
        print("Identity BLOCKED.", error)
        return 2
    print("Identity prepared. No authorization granted.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
