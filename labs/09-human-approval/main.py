"""Review a model-drafted maintenance notice before putting it in a local outbox."""

import sqlite3
from contextlib import closing
from pathlib import Path
from uuid import uuid4

from labkit.cli import run
from labkit.model import Model, parser, show

DB = Path(__file__).parent / ".state" / "approval.sqlite"


def connect(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS requests(
            id TEXT PRIMARY KEY, draft TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            created TEXT DEFAULT CURRENT_TIMESTAMP, decided TEXT);
        CREATE TABLE IF NOT EXISTS outbox(id TEXT PRIMARY KEY, body TEXT NOT NULL);
    """)
    return db


def inspect_request(db, key):
    row = db.execute("SELECT * FROM requests WHERE id=?", (key,)).fetchone()
    if not row:
        raise ValueError("No request with that ID")
    return dict(row)


def propose(db, model, notice):
    draft = model.ask(
        notice,
        system="Draft a short maintenance notice. Do not invent dates or impact.",
        demo="Maintenance notice: " + notice,
    ).text
    key = uuid4().hex
    with db:
        db.execute("INSERT INTO requests(id,draft) VALUES (?,?)", (key, draft))
    return inspect_request(db, key)


def decide(db, key, decision):
    if decision not in ("approve", "reject"):
        raise ValueError("Explicit approval or rejection required")
    with db:
        changed = db.execute(
            """UPDATE requests SET status=?,decided=CURRENT_TIMESTAMP
            WHERE id=? AND status='pending'""",
            ("approved" if decision == "approve" else "rejected", key),
        )
        if changed.rowcount != 1:
            raise ValueError("Request missing or already decided")
        if decision == "approve":
            db.execute("INSERT INTO outbox SELECT id,draft FROM requests WHERE id=?", (key,))
    return inspect_request(db, key)


def main() -> None:
    cli = parser(__doc__)
    cli.add_argument(
        "action",
        choices=["propose", "review", "approve", "reject", "outbox"],
        nargs="?",
        default="propose",
    )
    cli.add_argument("id", nargs="?")
    cli.add_argument(
        "--notice", default="Search will pause for ten minutes on Saturday at 03:00 UTC."
    )
    cli.add_argument("--db", type=Path, default=DB)
    args = cli.parse_args()
    with closing(connect(args.db)) as db:
        if args.action == "propose":
            model = Model(args.live)
            show({"mode": model.mode, **propose(db, model, args.notice)})
        elif args.action == "outbox":
            show([dict(r) for r in db.execute("SELECT * FROM outbox")])
        elif not args.id:
            cli.error("Supply a request ID")
        elif args.action == "review":
            show(inspect_request(db, args.id))
        else:
            show(decide(db, args.id, args.action))


if __name__ == "__main__":
    run(main)
