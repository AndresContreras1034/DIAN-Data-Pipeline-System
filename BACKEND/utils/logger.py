from datetime import datetime

# =========================
# 🔥 OBSERVER PARA UI
# =========================
_listeners = []


def subscribe(callback):
    """La UI se registra aquí"""
    _listeners.append(callback)


def _emit(level, tag, msg):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    line = f"[{now}] [{tag}] {msg}"

    # consola
    print(line)

    # UI
    for cb in _listeners:
        try:
            cb(line, level, tag, msg)
        except:
            pass


def log(tag, msg):
    _emit("INFO", tag, msg)


def error(tag, msg):
    _emit("ERROR", tag, msg)


def warn(tag, msg):
    _emit("WARN", tag, msg)


def debug(tag, msg):
    _emit("DEBUG", tag, msg)


def success(tag, msg):
    _emit("OK", tag, msg)