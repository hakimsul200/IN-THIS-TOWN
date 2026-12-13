import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "bot"))
import fakes

W = fakes.World(); srv = fakes.make(W); url = "http://127.0.0.1:%d" % srv.server_port
os.environ.update(TG_API=url, GH_API=url, TOKEN_EXPIRES="01.03.2027")
import tg, gh, bot as B
import importlib; importlib.reload(tg); importlib.reload(gh)
import state as S; importlib.reload(S); importlib.reload(B)

def run(seconds=1):
    b = B.Bot("TOK", "GHT", "me/repo", S.State("GHT", "me/repo").load()); b.run_once(seconds); return b

def last(): return W.sent[-1]

def test_all():
    W.msg(text="/status"); run(); assert not W.sent                       # not the owner yet: ignored
    W.msg(text="/start"); run(); assert "/status" in last() and "01.03.2027" in last()
    W.msg(text="/status"); run(); assert "Çalışan iş yok" in last()
    W.msg(audio={"file_id": "AUD1"}); run(); assert "Ses kaydı alındı" in last() and not W.dispatches
    W.msg(document={"file_id": "JS1", "file_name": "test1.json", "mime_type": "application/json"}); run()
    assert len(W.dispatches) == 1 and W.dispatches[0]["inputs"]["voice_file_id"] == "AUD1" and W.dispatches[0]["inputs"]["story_file_id"] == "JS1"
    assert "Çizim başlıyor" in last()
    # while running: status with matrix jobs
    W.jobs = [{"id": 1, "name": "prepare", "status": "completed", "conclusion": "success"}] + \
             [{"id": 10 + i, "name": "render (%d)" % i, "status": "completed" if i < 3 else "in_progress", "conclusion": "success" if i < 3 else None, "steps": []} for i in range(8)]
    W.msg(text="/status"); run(); assert "%37" in last() and "3 / 8" in last(), last()
    W.msg(text="/test"); run(); assert "Zaten bir çizim sürüyor" in last() or len(W.dispatches) == 1
    W.msg(text="/cancel"); run(); assert "durduruldu" in last() and W.cancelled
    W.msg(text="/status"); run(); assert "Çalışan iş yok" in last()
    # new job from pasted JSON text + wav document, order reversed
    W.jobs = []
    W.msg(text='{"beats":[{"text":"hi"}]}'); run(); assert "story.json alındı" in last()
    W.msg(document={"file_id": "W1", "file_name": "ses.WAV"}); run(); assert len(W.dispatches) == 2 and W.dispatches[1]["inputs"]["story_text"].startswith("{")
    # a failure, /log and /devam
    W.jobs = [{"id": 5, "name": "render (2)", "status": "completed", "conclusion": "failure", "steps": [{"name": "Draw", "conclusion": "failure"}]}]
    W.msg(text="/log"); run(); assert "Draw" in last() and "KeyError" in last()
    W.msg(text="/devam"); run(); assert W.rerun
    W.msg(text="/clear"); run(); assert "silindi" in last()
    W.msg(text="not json {"); run()
    W.msg(text="[1,"); run(); assert "geçerli JSON değil" in last()
    W.msg(document={"file_id": "X", "file_name": "foto.png"}); run(); assert "tanıyamadım" in last()
    W.msg(chat=999, text="/start"); n = len(W.sent); run(); assert len(W.sent) == n   # strangers are ignored
    print("bot OK,", len(W.sent), "messages")

if __name__ == "__main__":
    os.environ["STATE_LOCAL"] = tempfile.mktemp(suffix=".json")
    test_all()
