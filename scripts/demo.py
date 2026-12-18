"""Offline teaching example. One synthetic object, two clients, one event store."""
import json
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path


def connect(path):
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY, body TEXT, pending INTEGER)")
    return db


def read(db):
    return {i: json.loads(body) for i, body in db.execute("SELECT id, body FROM events ORDER BY id")}


def heads(events):
    return sorted(set(events) - {p for e in events.values() for p in e["parents"]})


def current(db):
    events = read(db)

    def depth(i):
        return 1 + max((depth(p) for p in events[i]["parents"]), default=0)

    winner = max(heads(events), key=lambda i: (events[i]["state"] == "done", depth(i), i))
    return events[winner]["state"]


def edit(db, uid, state):
    with db:
        body = json.dumps(dict(state=state, parents=heads(read(db))), sort_keys=True)
        db.execute("INSERT INTO events VALUES (?,?,1)", (uid, body))


def receive(db, uid, body):
    db.execute("INSERT OR IGNORE INTO events VALUES (?,?,0)", (uid, body))
    if db.execute("SELECT body FROM events WHERE id=?", (uid,)).fetchone()[0] != body:
        raise ValueError("Same ID with different content")


def sync(client, server, lose_reply=False):
    batch = client.execute("SELECT id, body FROM events WHERE pending=1").fetchall()
    with server:
        for uid, body in batch:
            receive(server, uid, body)
    if lose_reply:
        return
    with client:
        for uid, body in server.execute("SELECT id, body FROM events"):
            receive(client, uid, body)
        client.executemany("UPDATE events SET pending=0 WHERE id=?", [(i,) for i, _ in batch])


def check(ok):
    if not ok:
        raise RuntimeError("Sync invariant failed")


def demo(folder):
    with closing(connect(folder / "server")) as server, closing(connect(folder / "b")) as b:
        with closing(connect(folder / "a")) as a:
            edit(a, "1", "open")
            sync(a, server)
            sync(b, server)
            edit(a, "2", "done")
            edit(b, "3", "open")
            sync(b, server)
            sync(a, server, lose_reply=True)
        with closing(connect(folder / "a")) as a:
            check(a.execute("SELECT count(*) FROM events WHERE pending=1").fetchone()[0] == 1)
            sync(a, server)
            sync(b, server)
            check(current(a) == current(b) == "done" and heads(read(b)) == ["2", "3"])
            edit(b, "4", "open")
            sync(b, server)
            sync(a, server)
    with closing(connect(folder / "a")) as a, closing(connect(folder / "b")) as b:
        check(len(read(a)) == 4 and read(a) == read(b))
        for db in (a, b):
            check(current(db) == "open" and db.execute("SELECT sum(pending) FROM events").fetchone()[0] == 0)
        print("PASS events=4 pending=0 current=open")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        demo(Path(tmp))

