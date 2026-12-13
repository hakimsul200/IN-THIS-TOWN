import json, os, stat, sys, tempfile, time, threading
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "bot")); sys.path.insert(0, os.path.join(HERE, "..", "ci"))
import fakes
W = fakes.World(); srv = fakes.make(W); url = "http://127.0.0.1:%d" % srv.server_port
os.environ.update(TG_API=url, GH_API=url, TELEGRAM_TOKEN="TOK", GH_TOKEN="G", GITHUB_REPOSITORY="me/repo", GITHUB_RUN_ID="777", TOKEN_EXPIRES="01.03.2027")
tmp = tempfile.mkdtemp()
fake = os.path.join(tmp, "gh"); log = os.path.join(tmp, "gh.log")
old = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 5 * 86400)); new = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
open(fake, "w").write("#!/bin/sh\necho \"$@\" >> %s\nif [ \"$2\" = list ]; then echo '[{\"tagName\":\"video-old\",\"createdAt\":\"%s\"},{\"tagName\":\"video-new\",\"createdAt\":\"%s\"},{\"tagName\":\"v1\",\"createdAt\":\"%s\"}]'; fi\n" % (log, old, new, old))
os.chmod(fake, 0o755); os.environ["GH_BIN"] = fake
import finish, watch, notify, failed

def test_finish():
    v = os.path.join(tmp, "final.mp4"); open(v, "wb").write(b"x" * 3_000_000)
    sys.argv = ["finish", "--video", v, "--chat", "42", "--job", "j1", "--minutes", "50"]
    link = finish.publish(v, "j1", "me/repo"); assert link == "https://github.com/me/repo/releases/download/video-j1/final.mp4"
    assert finish.cleanup("me/repo") == 1                                 # only the old video-* release is deleted
    txt = open(log).read(); assert "release create video-j1" in txt and "release delete video-old" in txt and "video-new" not in txt.split("delete")[1] and "delete v1" not in txt
    import tg, messages as M; tg.send("TOK", 42, M.wrap(M.final(link, 50, 3)))
    assert link in W.sent[-1] and "01.03.2027" in W.sent[-1]

def test_watch():
    W.jobs = [{"name": "prepare", "status": "completed"}] + [{"name": "render (%d)" % i, "status": "completed", "conclusion": "success"} for i in range(8)]
    watch.watch("42", every=0.1)
    got = [m for m in W.sent if "bitti" in m]; assert any("%25 bitti, %75 kaldı" in m for m in got) and any("%75 bitti" in m for m in got), got
    assert len([m for m in got if "%25" in m or "%50" in m or "%75" in m]) == 3

def test_failed():
    sys.argv = ["x"]; import tg, messages as M; tg.send("TOK", 42, M.wrap(M.failed("parça 3")))
    assert "/devam" in W.sent[-1]

if __name__ == "__main__":
    test_finish(); test_watch(); test_failed(); print("ci scripts OK")
