"""GitHub REST calls the bot needs (runs of render.yml, cancelling, releases)."""
import json
import urllib.error
import urllib.request


class _NoAuthRedirect(urllib.request.HTTPRedirectHandler):
    """the log download redirects to a signed storage URL; our token must not go along"""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        new = super().redirect_request(req, fp, code, msg, headers, newurl)
        if new is not None:
            new.headers.pop("Authorization", None)
            new.unredirected_hdrs.pop("Authorization", None)
        return new

API = "https://api.github.com"


def call(token, method, path, body=None):
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            raw = r.read()
            return r.status, (json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.load(e)
        except ValueError:
            return e.code, {}
    except (urllib.error.URLError, TimeoutError, OSError):
        return 0, {}


def dispatch(token, repo, workflow, ref, inputs):
    return call(token, "POST", f"/repos/{repo}/actions/workflows/{workflow}/dispatches", {"ref": ref, "inputs": inputs})[0] == 204


def runs(token, repo, workflow, per_page=10):
    s, d = call(token, "GET", f"/repos/{repo}/actions/workflows/{workflow}/runs?per_page={per_page}")
    return d.get("workflow_runs", []) if s == 200 else []


def run_of_job(token, repo, workflow, job_id):
    for r in runs(token, repo, workflow):
        if job_id in (r.get("display_title") or "") or job_id in (r.get("name") or ""):
            return r
    return None


def run_jobs(token, repo, run_id):
    s, d = call(token, "GET", f"/repos/{repo}/actions/runs/{run_id}/jobs?per_page=100")
    return d.get("jobs", []) if s == 200 else []


def cancel(token, repo, run_id):
    return call(token, "POST", f"/repos/{repo}/actions/runs/{run_id}/cancel")[0] in (202, 409)


def rerun_failed(token, repo, run_id):
    return call(token, "POST", f"/repos/{repo}/actions/runs/{run_id}/rerun-failed-jobs")[0] == 201


def releases(token, repo):
    s, d = call(token, "GET", f"/repos/{repo}/releases?per_page=50")
    return d if s == 200 and isinstance(d, list) else []


def delete_release(token, repo, rel):
    call(token, "DELETE", f"/repos/{repo}/releases/{rel['id']}")
    if rel.get("tag_name"):
        call(token, "DELETE", f"/repos/{repo}/git/refs/tags/{rel['tag_name']}")


def job_log(token, repo, job_id, max_bytes=400000):
    req = urllib.request.Request(f"{API}/repos/{repo}/actions/jobs/{job_id}/logs", headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.build_opener(_NoAuthRedirect).open(req, timeout=40) as r:
            return r.read(max_bytes * 4).decode("utf-8", "replace")[-max_bytes:]
    except Exception:  # noqa: BLE001
        return ""
