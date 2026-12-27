"""Local Jenkins API. Never follow links or include response bodies in errors."""

import base64
import http.client
import json
import re
from urllib.parse import urlencode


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
        self.post_guard = post_guard
        self.port = config.port
        self.url = f"http://127.0.0.1:{config.port}"
        self.token = config.state.with_name("adapter.token")

    def request(self, path, fields=None):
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
        return self.request(f"/job/{row['job']}/buildWithParameters", parameters(row))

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
                path = f"/job/{job}/api/json?tree=allBuilds[number,result,building,{actions}]"
                jobs[job] = self.query(path)
            expected = parameters(row)
            for build in objects(jobs[job], "allBuilds"):
                if matches(build, expected):
                    result = build_result(build)
                    number = positive_id(build.get("number"))
                    yield row, ("finished" if result else "running"), (
                        f"{self.url}/job/{job}/{number}/"
                    ), result
                    break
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
