from app import theme as T


def fmt_time(sec):
    sec = int(sec)
    return f"{sec // 60:02d}:{sec % 60:02d}"


def say(widget, msg, ok=False):
    widget.text = msg
    widget.color = T.hx("#059669") if ok else T.ERROR