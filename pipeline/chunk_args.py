"""print 'A B CRF' for chunk i (read by the render job's shell)"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import config  # noqa: E402

prep = json.load(open(sys.argv[1], encoding="utf-8"))
c = prep["chunks"][int(sys.argv[2])]
print(c["a"], c["b"], config("render.json")[prep["mode"]]["crf"])
