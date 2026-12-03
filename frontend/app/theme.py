import json
import os
from functools import lru_cache
from pathlib import Path

from kivy.core.text import LabelBase
from kivy.graphics.texture import Texture
from kivy.utils import get_color_from_hex

PREF = Path.home() / ".quizapp_theme.json"


def _load_mode():
    try:
        return bool(json.loads(PREF.read_text()).get("dark", False))
    except (OSError, ValueError):
        return False


DARK = _load_mode()


def toggle_mode():
    PREF.write_text(json.dumps({"dark": not DARK}))


def hx(code):
    return tuple(get_color_from_hex(code))


def _p(light, dark):
    return hx(dark if DARK else light)


PRIMARY = _p("#4F46E5", "#6D64F2")
PRIMARY_DARK = _p("#4338CA", "#5A51E0")
CYAN = hx("#06B6D4")
CYAN_DARK = _p("#0891B2", "#22D3EE")
CYAN_BG = _p("#E6F8FB", "#17384D")
LAVENDER = hx("#A855F7")
PURPLE = _p("#7E22CE", "#C084FC")
LAV_BG = _p("#FAF5FF", "#2E2058")
NEUTRAL = _p("#1E1B4B", "#ECEBFF")
MUTED = _p("#464555", "#A8A6C6")
HINT = _p("#777587", "#8785A8")
OUTLINE = _p("#C7C4D8", "#4B4882")
CANVAS = _p("#FAFAFC", "#110F26")
SURFACE_CARD = _p("#FFFFFF", "#1C1941")
SURFACE_LOW = _p("#F6F2FF", "#23204D")
SURFACE = _p("#EFEBFF", "#2E2A63")
WASH = _p("#EEF2FF", "#27235E")
TRACK = _p("#E0E7FF", "#2E2B63")
SUCCESS = hx("#10B981")
SUCCESS_BG = _p("#ECFDF5", "#12382F")
ERROR = _p("#E11D48", "#FB5C7C")
ERROR_BG = _p("#FFF1F2", "#3F1727")
WHITE = (1, 1, 1, 1)
CLEAR = (0, 0, 0, 0)
BORDER = (1, 1, 1, 0.09) if DARK else (30 / 255, 27 / 255, 75 / 255, 0.08)
CHIP_BORDER = (1, 1, 1, 0.2) if DARK else (0.12, 0.1, 0.29, 0.16)


def _find(names):
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for folder in (os.path.join(base, "assets", "fonts"), r"C:\Windows\Fonts"):
        for name in names:
            path = os.path.join(folder, name)
            if os.path.exists(path):
                return path
    return None


FONT = "Roboto"
_regular = _find(["times.ttf", "LiberationSerif-Regular.ttf"])
if _regular:
    LabelBase.register(
        name="TNR",
        fn_regular=_regular,
        fn_bold=_find(["timesbd.ttf", "LiberationSerif-Bold.ttf"]) or _regular,
        fn_italic=_find(["timesi.ttf", "LiberationSerif-Italic.ttf"]) or _regular,
        fn_bolditalic=_find(["timesbi.ttf", "LiberationSerif-BoldItalic.ttf"]) or _regular,
    )
    FONT = "TNR"


@lru_cache(maxsize=None)
def gradient(c1, c2):
    steps = 64
    data = bytearray()
    for i in range(steps):
        t = i / (steps - 1)
        data += bytes(int((c1[k] + (c2[k] - c1[k]) * t) * 255) for k in range(4))
    tex = Texture.create(size=(steps, 1), colorfmt="rgba")
    tex.blit_buffer(bytes(data), colorfmt="rgba", bufferfmt="ubyte")
    tex.mag_filter = "linear"
    return tex