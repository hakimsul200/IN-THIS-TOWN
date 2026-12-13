"""Ground-truth test: every word is synthesised separately, so the true word times are known."""
import os, subprocess, sys, tempfile, wave
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "ci"))
import align

TR = "Bu kasabada her yalan söylediğinde biraz küçülürsün. Babam kekini yemediğini söyledi. Yüzünde krema vardı! Bir santim küçüldü. Öğretmen hafta sonu ödev okumayı sevdiğini söyledi."
EN = "In this town, every time you tell a lie, you shrink. My dad said he never touched the cake. There was frosting on his face! He lost one inch. The teacher said she loves grading homework on weekends."

def synth(text, voice, tmp):
    sents = align.split_sentences(text)
    chunks, truth, t = [], [], 0.0
    SR = 22050
    for si, s in enumerate(sents):
        for wi, w in enumerate(s.split()):
            p = os.path.join(tmp, "w.wav")
            subprocess.run(["espeak-ng", "-v", voice, "-s", "150", "-w", p, w], check=True, capture_output=True)
            f = wave.open(p); sr = f.getframerate(); a = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768; f.close()
            if sr != SR:
                a = np.interp(np.arange(0, len(a), sr / SR), np.arange(len(a)), a)
            a = np.trim_zeros(np.where(np.abs(a) > 0.01, a, 0), "fb")
            truth.append([t, t + len(a) / SR]); chunks.append(a); t += len(a) / SR
            gap = 0.55 if wi == len(s.split()) - 1 else 0.07
            chunks.append(np.zeros(int(gap * SR), np.float32)); t += gap
    y = np.concatenate(chunks)
    out = os.path.join(tmp, "v.wav")
    f = wave.open(out, "w"); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); f.close()
    return out, truth

def run(text, voice):
    with tempfile.TemporaryDirectory() as tmp:
        path, truth = synth(text, voice, tmp)
        res = align.align(path, text)
    assert len(res["times"]) == len(truth), (len(res["times"]), len(truth))
    err = np.array([abs(a[0] - b[0]) for a, b in zip(res["times"], truth)])
    return err

def test_turkish():
    e = run(TR, "tr"); print("TR mean %.3f max %.3f" % (e.mean(), e.max()))
    assert e.mean() < 0.15 and e.max() < 0.55

def test_english():
    e = run(EN, "en-us"); print("EN mean %.3f max %.3f" % (e.mean(), e.max()))
    assert e.mean() < 0.15 and e.max() < 0.55

if __name__ == "__main__":
    test_turkish(); test_english(); print("align OK")
