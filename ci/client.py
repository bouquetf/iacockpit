"""Local Jenkins API. Never follow links or include response bodies in errors."""

import base64
import hashlib
import http.client
import json
import re
import time
from urllib.parse import urlencode


def admission_owner(build, row):
    """Match the exact controller claim, including pre-report builds."""
    marker = f"Admitted {row['id']}"
    label = f"#{build['number']} {row['ref']} {row['sha']} - {marker}"
    return build.get("displayName") in (marker, label)


def publish(config, row):
    """Only this directory is shared read-only with the controller."""
    home = config.state.parent
    folder = home.with_name(home.name + ".authorizations")
    if (folder.resolve(strict=True) != folder or folder.is_relative_to(config.repository)
            or config.repository.is_relative_to(folder)):
        raise ValueError("Invalid authorization directory")
    origin = hashlib.sha256(config.key.encode()).hexdigest()
    binding = folder / "origin"
    # The installation-wide post_guard serializes first use and the actual POST.
    if not binding.exists():
        with binding.open("x", encoding="ascii") as stream:
            stream.write(origin)
    if binding.read_bytes() != origin.encode():
        raise ValueError("Unexpected installation")
    ticket = dict(origin=origin, issued=int(time.time() * 1000), job=row["job"], parameters=parameters(row))
    pending = folder / (row["id"] + ".pending")
    with pending.open("x", encoding="ascii") as stream:
        json.dump(ticket, stream)
    pending.replace(folder / row["id"])


def parameters(row):
    fields = dict(VERSION="1", REPOSITORY=row["repo"], REF=row["ref"], SHA=row["sha"],
                  ATTEMPT=row["id"], PARENT=row["parent"] or "")
    if row["pipeline"] == "027":
        fields.update(TARGET_REF=row["target_ref"], TARGET_SHA=row["target_sha"])
    return fields


def require_object(value) -> dict:
    if not isinstance(value, dict):
        raise ValueError("Expected a Jenkins JSON object")
    return value


def objects(data, key):
    values = data.get(key)
    if not isinstance(values, list):
        raise ValueError("Expected a Jenkins JSON array")
    for value in values:
        yield require_object(value)


def positive_id(value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError("Invalid Jenkins identifier")
    return value


def build_result(build):
    if not isinstance(build.get("building"), bool) or "result" not in build:
        raise ValueError("Invalid Jenkins build")
    result = build["result"]
    if result is not None and (not isinstance(result, str) or not result):
        raise ValueError("Invalid Jenkins result")
    return None if build["building"] else result


def matches(item, expected):
    for action in objects(item, "actions"):
        if "parameters" not in action:
            continue
        fields = {}
        for parameter in objects(action, "parameters"):
            name = parameter.get("name")
            if not isinstance(name, str) or "value" not in parameter:
                raise ValueError("Invalid Jenkins parameter")
            fields[name] = parameter["value"]
        if fields == expected:
            return True
    return False


class Jenkins:
    def __init__(self, config, post_guard):
        self.config = config
        self.post_guard = post_guard
        self.port = config.port
        self.url = f"http://127.0.0.1:{config.port}"
        self.token = config.state.with_name("adapter.token")

    def request(self, path, fields=None, *, admission=None):
        auth = base64.b64encode(b"adapter:" + self.token.read_bytes()).decode()
        headers = {"Authorization": "Basic " + auth}
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        try:
            if fields is None:
                conn.request("GET", path, headers=headers)
                response = conn.getresponse()
                if response.status != 200:
                    raise ConnectionError("Jenkins query failed")
                return json.loads(response.read())
            headers["Content-Type"] = "application/x-www-form-urlencoded"
            body = urlencode(fields)
            conn.connect()
            with self.post_guard() as allowed:
                if not allowed:
                    return "stopped", None
                if admission is not None:
                    publish(self.config, admission)
                conn.request("POST", path, body, headers)
            response = conn.getresponse()
            if response.status in (400, 401, 403, 404):
                return "rejected", None
            location = response.getheader("Location", "")
            match = re.fullmatch(r"(?:https?://[^/]+)?(/queue/item/[0-9]+/)", location)
            if response.status == 201 and match:
                return "queued", self.url + match[1]
            return "unknown", None
        except http.client.HTTPException:
            raise ConnectionError("Jenkins protocol error") from None
        finally:
            conn.close()

    def submit(self, row):
        return self.request(f"/job/{row['job']}/buildWithParameters", parameters(row), admission=row)

    def query(self, path) -> dict:
        return require_object(self.request(path))

    def lookup(self, rows):
        """Read the queue first so a build starting during lookup takes precedence."""
        actions = "actions[parameters[name,value]]"
        queue = self.query(f"/queue/api/json?tree=items[id,task[name],{actions}]")
        jobs = {}
        for row in rows:
            job = row["job"]
            if job not in jobs:
                path = f"/job/{job}/api/json?tree=allBuilds[number,displayName,result,building,{actions}]"
                jobs[job] = self.query(path)
            expected = parameters(row)
            # Only the controller's claim identifies the owner. A rejected
            # replay may have the same parameters and a lower build number.
            owners = []
            for item in objects(jobs[job], "allBuilds"):
                if matches(item, expected):
                    number = positive_id(item.get("number"))
                    result = build_result(item)
                    if admission_owner(item, row):
                        owners.append((number, result))
            if len(owners) > 1:
                yield row, "unknown", row["url"], None
            elif owners:
                number, result = owners[0]
                yield row, ("finished" if result else "running"), (
                    f"{self.url}/job/{job}/{number}/"
                ), result
            else:
                for item in objects(queue, "items"):
                    task = require_object(item.get("task"))
                    if not isinstance(task.get("name"), str):
                        raise ValueError("Invalid Jenkins task")
                    if task["name"] == job and matches(item, expected):
                        identifier = positive_id(item.get("id"))
                        yield row, "queued", f"{self.url}/queue/item/{identifier}/", None
                        break
                else:
                    yield row, "unknown", row["url"], None
