"""Exact project-scoped runtime API; no write, settle, local decision cache, or log."""
import json
import os
import re
from urllib.parse import urlsplit, urlencode
from urllib.request import build_opener, HTTPRedirectHandler, Request

MAX_RESPONSE = 1024 * 1024

class ContextUnavailable(RuntimeError):
    pass

class TaskNotCurrent(ContextUnavailable):
    pass

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ContextUnavailable("Symbrel redirect refused")

class Runtime:
    def __init__(self, origin, project, token, *, opener=None):
        url = urlsplit(origin)
        if not url.hostname or url.username or url.password or url.path not in ("", "/") or url.query or url.fragment:
            raise ValueError("Use a bare trusted Symbrel origin")
        if url.scheme != "https" and not (url.scheme == "http" and url.hostname in ("localhost", "127.0.0.1", "::1")):
            raise ValueError("Use HTTPS")
        if not isinstance(project, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,119}", project) or ".." in project or project == "global":
            raise ValueError("Explicit non-global project required")
        if not isinstance(token, str) or not re.fullmatch(r"(?:dhw_[0-9a-f-]{36}\.)?dhub_[A-Za-z0-9_-]{43}", token):
            raise ValueError("Dedicated scoped runtime credential required")
        self.origin, self.project, self._token = origin.rstrip("/"), project, token
        self._opener = opener or build_opener(NoRedirect())

    @classmethod
    def from_env(cls, env=None):
        env = os.environ if env is None else env
        return cls(env.get("DHUB_RUNTIME_ORIGIN", "https://symbrel.com"), env.get("DHUB_PROJECT", ""), env.get("DHUB_AGENT_TOKEN", ""))

    def _get(self, path):
        req = Request(self.origin + path, headers={"Authorization": "Bearer " + self._token, "Accept": "application/json"})
        try:
            with self._opener.open(req, timeout=5) as response:
                raw = response.read(MAX_RESPONSE + 1)
            if len(raw) > MAX_RESPONSE:
                raise ValueError("oversized")
            data = json.loads(raw)
            if not isinstance(data, dict):
                raise ValueError("unexpected")
            return data
        except Exception:
            raise ContextUnavailable("Symbrel context unavailable; reconnect before consequential work") from None

    def context(self):
        data = self._get("/runtime/context?" + urlencode({"project": self.project}))
        if data.get("project") != self.project or type(data.get("revision")) is not int or data["revision"] < 0 or not isinstance(data.get("objects"), list):
            raise ContextUnavailable("Invalid or unauthorized context")
        if any(not isinstance(obj, dict) for obj in data["objects"]):
            raise ContextUnavailable("Invalid context object")
        return data

    def require_current_task(self, task_id):
        if not isinstance(task_id, str) or not re.fullmatch(r"T-\d+", task_id):
            raise TaskNotCurrent("Explicit tracked task required")
        task = self._get("/runtime/tasks/" + task_id)
        if task.get("id") != task_id or task.get("project") != self.project or task.get("status") != "active":
            raise TaskNotCurrent("Task is not current in this project; read context and realign")
        return task
