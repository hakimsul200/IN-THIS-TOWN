"""The bot's memory: one small JSON file committed to the repo (state/tgbot_state.json)."""
import json
import os
import subprocess

PATH = "state/tgbot_state.json"
DEFAULT = {"offset": 0, "chat": None, "voice": None, "story": None, "job": None, "releases": {}, "last_error": ""}


class State:
    def __init__(self, path=PATH):
        self.path = path
        self.d = dict(DEFAULT)
        self.dirty = False

    def load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                self.d.update(json.load(f))
        except (OSError, ValueError):
            pass
        return self

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.d, f, ensure_ascii=False, indent=1)

    def push(self):
        """commit + push the state file (rebases on conflict); returns True when it is on the server"""
        self.save()
        def git(*a):
            try:
                return subprocess.run(["git", *a], capture_output=True, text=True, timeout=60, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
            except subprocess.TimeoutExpired:
                return subprocess.CompletedProcess(a, 1, "", "timeout")
        git("config", "user.name", "github-actions[bot]")
        git("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
        git("add", self.path)
        if git("diff", "--cached", "--quiet").returncode == 0:
            return True
        git("commit", "-m", "bot state")
        for _ in range(3):
            if git("push").returncode == 0:
                return True
            git("pull", "--rebase", "--autostash")
        return False
