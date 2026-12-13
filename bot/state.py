"""Bot memory between runs: Telegram offset, the two pending files, the current run. Kept in state/bot_state.json in the
repo (written through the GitHub API with the workflow's own token). STATE_LOCAL=<file> keeps it in a local file (tests)."""
import json
import os

import gh

DEFAULT = {"offset": 0, "chat": None, "voice": None, "story": None, "job": None, "run_id": None, "started": None, "milestones": []}


class State:
    def __init__(self, token=None, repo=None):
        self.token, self.repo = token, repo
        self.local = os.environ.get("STATE_LOCAL")
        self.sha = None
        self.d = dict(DEFAULT)

    def load(self):
        if self.local:
            if os.path.exists(self.local):
                self.d = dict(DEFAULT, **json.load(open(self.local)))
            return self
        txt, self.sha = gh.get_file(self.token, self.repo, "state/bot_state.json")
        if txt:
            self.d = dict(DEFAULT, **json.loads(txt))
        return self

    def save(self):
        if self.local:
            json.dump(self.d, open(self.local, "w"))
            return
        for _ in range(3):
            try:
                gh.put_file(self.token, self.repo, "state/bot_state.json", json.dumps(self.d, indent=1), self.sha)
                _, self.sha = gh.get_file(self.token, self.repo, "state/bot_state.json")
                return
            except Exception:  # noqa: BLE001
                _, self.sha = gh.get_file(self.token, self.repo, "state/bot_state.json")
