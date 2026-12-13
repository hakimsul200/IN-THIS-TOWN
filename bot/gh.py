"""GitHub REST helpers (standard library only). GH_API overrides the base URL (tests use a local fake)."""
import base64
import json
import os
import urllib.request

BASE = os.environ.get("GH_API", "https://api.github.com")


def call(token, method, path, body=None):
    req = urllib.request.Request(BASE + path, method=method, data=(json.dumps(body).encode() if body is not None else None),
                                 headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
                                          "X-GitHub-Api-Version": "2022-11-28", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read().decode()
    return json.loads(raw) if raw.strip() else {}


def dispatch(token, repo, workflow, inputs, ref="main"):
    call(token, "POST", "/repos/%s/actions/workflows/%s/dispatches" % (repo, workflow), {"ref": ref, "inputs": inputs})


def latest_run(token, repo, workflow, job_id=None):
    runs = call(token, "GET", "/repos/%s/actions/workflows/%s/runs?per_page=10&event=workflow_dispatch" % (repo, workflow))["workflow_runs"]
    for r in runs:
        if job_id is None or job_id in (r.get("display_title") or "") or job_id in (r.get("name") or ""):
            return r
    return None


def run_jobs(token, repo, run_id):
    return call(token, "GET", "/repos/%s/actions/runs/%s/jobs?per_page=100" % (repo, run_id))["jobs"]


def cancel(token, repo, run_id):
    call(token, "POST", "/repos/%s/actions/runs/%s/cancel" % (repo, run_id))


def rerun_failed(token, repo, run_id):
    call(token, "POST", "/repos/%s/actions/runs/%s/rerun-failed-jobs" % (repo, run_id))


def get_file(token, repo, path, ref="main"):
    try:
        d = call(token, "GET", "/repos/%s/contents/%s?ref=%s" % (repo, path, ref))
    except Exception:  # noqa: BLE001
        return None, None
    return base64.b64decode(d["content"]).decode(), d["sha"]


def put_file(token, repo, path, text, sha=None, ref="main", msg="bot state"):
    body = {"message": msg, "content": base64.b64encode(text.encode()).decode(), "branch": ref}
    if sha:
        body["sha"] = sha
    call(token, "PUT", "/repos/%s/contents/%s" % (repo, path), body)
