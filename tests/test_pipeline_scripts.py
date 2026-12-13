"""fetch_inputs (Telegram download), a fatal story.json, and the time estimate message - all against the fake servers."""
import json, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "bot")); sys.path.insert(0, os.path.join(HERE, "..", "ci"))
import fakes
W = fakes.World(); srv = fakes.make(W); url = "http://127.0.0.1:%d" % srv.server_port
os.environ.update(TG_API=url, GH_API=url, TELEGRAM_TOKEN="TOK", TOKEN_EXPIRES="01.03.2027", STUDIO_ENGINE=os.path.join(HERE, "..", "engine"))
import fetch_inputs, announce, prepare, estimate, common as C, messages as M

def test_fetch():
    W.files["AUD1"] = b"ID3fakeaudio"; W.files["JS1"] = b'{"beats":[]}'
    d = tempfile.mkdtemp()
    s, v = fetch_inputs.fetch(d, False, "AUD1", "JS1", "", "TOK")
    assert open(v, "rb").read() == b"ID3fakeaudio" and open(s).read() == '{"beats":[]}'
    s, v = fetch_inputs.fetch(d, False, "AUD1", "", '{"beats":[{"text":"x"}]}', "TOK")
    assert json.load(open(s))["beats"][0]["text"] == "x"
    s, v = fetch_inputs.fetch(d, True, "", "", "", "TOK")                        # built-in test files
    assert os.path.getsize(v) > 1000 and json.load(open(s))["beats"]

def test_fatal_story_tells_user():
    d = tempfile.mkdtemp(); bad = os.path.join(d, "s.json"); open(bad, "w").write('{"hello": 1}')
    voice = os.path.join(HERE, "..", "assets", "test", "voice.mp3")
    out = os.path.join(d, "prepared.json")
    assert prepare.run(bad, voice, out, "fatal_test") == 2
    assert announce.main(out, "42", d) == 1
    assert "story.json kullanılamadı" in W.sent[-1] and "beats" in W.sent[-1]

def test_estimate_math():
    info = {"chunks": [{"g0": i * 150, "g1": (i + 1) * 150} for i in range(32)]}
    m = estimate.minutes(info, 10.0)                                              # 150 frames x 10 s, 32 chunks on 20 machines = 2 rounds
    assert 60 < m < 75, m
    text = M.estimate(4500, 32, m, 2)
    assert "32 parça" in text and "~" in text and "2 küçük sorun" in text

if __name__ == "__main__":
    test_fetch(); test_fatal_story_tells_user(); test_estimate_math(); print("pipeline scripts OK")
