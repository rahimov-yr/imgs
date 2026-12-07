"""Shared history of pasted image groups for imgs, imgs-panel and imgs-bot.

~/Pictures/clip-stack/history.json = [{"id", "time", "source", "paths": [...]}, ...] (newest last)
Image files stay where they are; a file is deleted only when no group and not the panel use it.
"""
import fcntl, json, os, sys, time, uuid
from contextlib import contextmanager

DIR = os.path.expanduser("~/Pictures/clip-stack")
STACK = os.path.join(DIR, ".stack")
HIST = os.path.join(DIR, "history.json")
LOCK = os.path.join(DIR, ".history.lock")
SOURCES = {"terminal": "в терминал", "copy": "скопировано", "bot": "из бота в терминал", "cli": "Super+Shift+V"}


@contextmanager
def _locked():
    os.makedirs(DIR, exist_ok=True)
    with open(LOCK, "w") as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        yield


def _read():
    try:
        with open(HIST) as f:
            return json.load(f)
    except (OSError, ValueError):
        return []


def _write(groups):
    tmp = HIST + ".tmp"
    with open(tmp, "w") as f:
        json.dump(groups, f, ensure_ascii=False, indent=1)
    os.replace(tmp, HIST)


def load():
    """Groups, newest first, with missing files dropped."""
    groups = []
    for g in _read():
        paths = [p for p in g.get("paths", []) if os.path.isfile(p)]
        if paths:
            groups.append({**g, "paths": paths})
    return list(reversed(groups))


def add_group(paths, source):
    paths = [p for p in paths if os.path.isfile(p)]
    if not paths:
        return
    with _locked():
        groups = _read()
        groups.append({"id": uuid.uuid4().hex[:10], "time": time.time(), "source": source, "paths": paths})
        _write(groups)


def _in_stack():
    try:
        return {l.strip() for l in open(STACK) if l.strip()}
    except OSError:
        return set()


def _delete_unused(paths, groups):
    used = _in_stack() | {p for g in groups for p in g.get("paths", [])}
    for p in paths:
        if p not in used and os.path.dirname(p) == DIR:   # never touch files outside clip-stack
            try:
                os.remove(p)
            except OSError:
                pass


def delete_group(gid):
    with _locked():
        groups = _read()
        gone = [g for g in groups if g.get("id") == gid]
        groups = [g for g in groups if g.get("id") != gid]
        _write(groups)
        _delete_unused([p for g in gone for p in g.get("paths", [])], groups)


def clear():
    with _locked():
        groups = _read()
        _write([])
        _delete_unused([p for g in groups for p in g.get("paths", [])], [])


def cleanup(days=7):
    """Delete image files older than `days` that are neither on the panel nor in the history."""
    with _locked():
        groups = _read()
        used = _in_stack() | {p for g in groups for p in g.get("paths", [])}
        cutoff = time.time() - days * 86400
        for name in os.listdir(DIR) if os.path.isdir(DIR) else []:
            p = os.path.join(DIR, name)
            if name.startswith("img-") and p not in used:
                try:
                    if os.path.getmtime(p) < cutoff:
                        os.remove(p)
                except OSError:
                    pass


def label(g):
    t = time.localtime(g["time"])
    today = time.localtime()
    if t.tm_yday == today.tm_yday and t.tm_year == today.tm_year:
        day = "Сегодня"
    elif time.localtime(time.time() - 86400).tm_yday == t.tm_yday:
        day = "Вчера"
    else:
        day = time.strftime("%d.%m.%Y", t)
    n = len(g["paths"])
    return f"{day} {time.strftime('%H:%M', t)} · {n} шт. · {SOURCES.get(g.get('source'), '')}"


if __name__ == "__main__":   # used by the `imgs` shell script
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "add":
        add_group(sys.argv[3:], sys.argv[2])
    elif cmd == "cleanup":
        cleanup()
    elif cmd == "list":
        for g in load():
            print(label(g)); [print("   ", p) for p in g["paths"]]
    elif cmd == "clear":
        clear()
