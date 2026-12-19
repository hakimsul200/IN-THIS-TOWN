import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _tg import say  # noqa: E402

say(sys.argv[1], f"⚠️ Video çizilemedi: {sys.argv[2] if len(sys.argv) > 2 else 'bir adım hata verdi'}.\nNedeni için /log, takılan parçaları yeniden denemek için /devam yaz.")
