"""Get the engine: download the public Town Story Engine at a fixed commit, lay our changed files over it, and
generate the 54 added places. Used by the GitHub workflow and works on any computer with Python 3.

    python ci/get_engine.py            (creates ./engine)

The engine is MIT licensed: https://github.com/CocajolaOffical/town-story-engine
"""
import os
import shutil
import sys
import tempfile
import time
import urllib.request
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHA = "709befbdfc002d8065014fffa1e86fe174f5b930"           # the exact upstream version these files were made for
URL = "https://codeload.github.com/CocajolaOffical/town-story-engine/zip/" + SHA


def main(dest=None):
    dest = dest or os.path.join(ROOT, "engine")
    tmp = tempfile.mkdtemp()
    z = os.path.join(tmp, "engine.zip")
    for attempt in range(1, 5):
        try:
            urllib.request.urlretrieve(URL, z)
            zipfile.ZipFile(z).testzip()
            break
        except Exception as e:  # noqa: BLE001
            print("download attempt %d failed: %s" % (attempt, e), flush=True)
            if attempt == 4:
                raise SystemExit("could not download the engine from " + URL)
            time.sleep(10 * attempt)
    zipfile.ZipFile(z).extractall(tmp)
    top = [d for d in os.listdir(tmp) if os.path.isdir(os.path.join(tmp, d))][0]
    shutil.rmtree(dest, ignore_errors=True)
    shutil.move(os.path.join(tmp, top), dest)
    ov = os.path.join(ROOT, "engine_overlay")
    for r, _, fs in os.walk(ov):
        for f in fs:
            src = os.path.join(r, f)
            dst = os.path.join(dest, os.path.relpath(src, ov))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
    sys.path.insert(0, os.path.join(dest, "bounce", "tools"))
    import make_sets
    make_sets.LIB = os.path.join(dest, "bounce", "render", "setlib")
    make_sets.main()
    shutil.rmtree(tmp, ignore_errors=True)
    print("engine ready in", dest)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
