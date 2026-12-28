"""Read-only local TEST history and redacted reports, independent of Jenkins."""

from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import re
import tarfile

from . import deployment, evidence


def page(title, content):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>TEST · {title}</title>
<style>
body {{margin:auto; padding:1rem; max-width:66rem; font:1rem/1.6 system-ui; overflow-wrap:anywhere;
       color:#161616; background:white}}
article {{border-top:1px solid #525252}}
a {{display:inline-block; padding:.75rem .25rem; color:#003dab}}
a:focus-visible {{outline:3px solid #003dab}}
pre {{white-space:pre-wrap}}
</style></head><body><main><h1>TEST · {title}</h1>{content}</main></body></html>"""


def render(registry, path):
    deployments = {item["attempt"]: item for item in deployment.history(registry)}
    sections = []
    for row in reversed(registry.history()):
        attempt = row["id"]
        if not re.fullmatch("[a-f0-9]{32}", attempt):
            continue
        target = "/attempt/" + attempt
        if path not in ("/", target):
            continue
        item = deployments.get(attempt)
        status = item["status"] if item else "No deployment · " + row["status"]
        content = (f'<article><h2>{escape(row["ref"])}</h2><p>{escape(status)}</p>'
                   f'<p>Requested SHA <code>{escape(row["sha"])}</code></p>')
        if item:
            content += (f'<p>Tested SHA <code>{escape(item["tested_sha"])}</code></p>'
                        f'<p>Package SHA-256 <code>{escape(item["package_sha256"])}</code></p>')
            if item["reason"]:
                content += f'<p>{escape(item["reason"])}</p>'
            url = item["url"]
            if status == "ACTIVE" and re.fullmatch(r"http://127\.0\.0\.1:[1-9][0-9]{0,4}", url or ""):
                content += f'<a href="{url}" rel="noreferrer">Open TEST {url}</a> '
        if path == target:
            folder = registry.config.state.parent / "builds" / attempt
            try:
                if item:
                    selected = folder / "combined" if item["phase"] == "combined" else folder
                    if evidence.manifest_hash(selected) != item["manifest_sha256"]:
                        raise ValueError("Changed manifest")
                _, reports = evidence.summary(folder, row, 120)
            except (*deployment.ERRORS, AttributeError, IndexError, RecursionError, tarfile.TarError):
                reports = "Reports unavailable or inconsistent."
            return page("Attempt " + attempt, '<a href="/">All attempts</a>' + content
                        + "<h3>Reports</h3><pre>" + escape(reports) + "</pre></article>")
        sections.append(content + f'<a href="{target}">Reports for attempt {attempt}</a></article>')
    if path == "/":
        return page("Local deployments", "".join(sections) or "<p>No attempts yet.</p>")
    return None


def server_for(registry, port):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            # Both access and error logs can include raw request data.
            pass

        def do_GET(self):
            if self.headers.get_all("Host") != [f"127.0.0.1:{self.server.server_port}"]:
                self.send_error(403)
                return
            content = render(registry, self.path)
            if content is None:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", "text/html;charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(content.encode())

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


def serve(registry, port):
    with server_for(registry, port) as server:
        print(f"TEST http://127.0.0.1:{server.server_port}/", flush=True)
        server.serve_forever()
