"""story.json repair tests: the mistakes that crashed the old bot must now be repaired, not fatal."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "ci"))
os.environ.setdefault("STUDIO_ENGINE", os.path.join(HERE, "..", "engine"))
import validate_story as V

def test_unknown_prop_and_dict_who():
    bad = {"cast": {"leo": "nonexistent_av"}, "beats": [
        {"text": "Leo found a bill.", "set": "streetx", "place": {"leo": [0, 0, 0], "zed": [1, 1]},
         "do": [{"who": "leo", "do": "hold", "item": "bill"}, {"who": "leo", "do": "flyaway"},
                {"who": {"a": 1}, "do": "walk"}, {"who": "leo", "do": "sit", "on": "chair"}]},
        {"line": "Second line.", "set": ["x"]}, {"nothing": 1}]}
    plan, rep, fatal = V.load(bad)
    assert fatal is None and len(plan["beats"]) == 2
    assert all(b["set"] in V._sets() for b in plan["beats"])
    assert plan["cast"]["leo"] in V._avatars() and "zed" in plan["cast"]
    assert len(rep) >= 6

def test_fatal_cases():
    for bad in ({"hello": 1}, [], "/nonexistent.json", {"beats": []}):
        assert V.load(bad)[2]

def test_turkish_text_kept():
    plan, rep, fatal = V.load({"beats": [{"text": "Bu kasabada yalan söylersen küçülürsün, Ayşe.", "set": "street_oldtown_tr"}]})
    assert fatal is None and plan["beats"][0]["set"] == "street_oldtown_tr" and "Ayşe" in plan["beats"][0]["text"] and not rep

def test_pasted_text_ok_and_sfx_off():
    plan, rep, fatal = V.load({"beats": [{"text": "Hi.", "set": "baseplate", "do": [{"do": "sfx", "who": None}]}]})
    assert fatal is None and plan["beats"][0]["do"] == []

if __name__ == "__main__":
    test_unknown_prop_and_dict_who(); test_fatal_cases(); test_turkish_text_kept(); test_pasted_text_ok_and_sfx_off(); print("validate OK")
