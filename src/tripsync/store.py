import hashlib
import json
import secrets
import sqlite3
from contextlib import closing

from .plan import validate


class Trips:
    def __init__(self, home):
        home.mkdir(mode=0o700, parents=True, exist_ok=True)
        self.path = home / "trips.sqlite3"
        with closing(self.db()) as db, db:
            db.executescript(
                "CREATE TABLE IF NOT EXISTS trips(owner TEXT PRIMARY KEY,invite TEXT UNIQUE,start TEXT,days INTEGER); CREATE TABLE IF NOT EXISTS preferences(invite TEXT,name TEXT,data TEXT,PRIMARY KEY(invite,name));"
            )

    def db(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        return db

    def create(self, start, days):
        if not 1 <= days <= 7:
            raise ValueError("Choose one to seven days.")
        owner = secrets.token_urlsafe(24)
        invite = secrets.token_urlsafe(20)
        with closing(self.db()) as db, db:
            db.execute(
                "INSERT INTO trips VALUES(?,?,?,?)",
                (
                    hashlib.sha256(owner.encode()).hexdigest(),
                    invite,
                    start.isoformat(),
                    days,
                ),
            )
        return owner, invite

    def member_submit(self, token, p, cfg):
        validate(p, cfg)
        with closing(self.db()) as db, db:
            if not db.execute(
                "SELECT 1 FROM trips WHERE invite=?", (token,)
            ).fetchone():
                raise ValueError("Unknown invitation.")
            if (
                db.execute(
                    "SELECT count(*) FROM preferences WHERE invite=?", (token,)
                ).fetchone()[0]
                >= 20
            ):
                raise ValueError("This trip has reached its 20-traveller limit.")
            try:
                db.execute(
                    "INSERT INTO preferences VALUES(?,?,?)",
                    (token, p["name"].casefold(), json.dumps(p)),
                )
            except sqlite3.IntegrityError as exc:
                raise ValueError(
                    "Nickname already submitted; choose a different nickname."
                ) from exc

    def owner_view(self, token):
        with closing(self.db()) as db:
            row = db.execute(
                "SELECT invite,start,days FROM trips WHERE owner=?",
                (hashlib.sha256(token.encode()).hexdigest(),),
            ).fetchone()
            if not row:
                raise ValueError("Unknown organiser link.")
            return dict(row), [
                json.loads(r[0])
                for r in db.execute(
                    "SELECT data FROM preferences WHERE invite=? ORDER BY name",
                    (row["invite"],),
                )
            ]
