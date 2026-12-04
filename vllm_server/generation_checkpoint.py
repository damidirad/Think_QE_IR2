"""Durable per-sample checkpoints for one LiteLLM evaluation."""

import fcntl
import hashlib
import json
import sqlite3
import threading


def fingerprint(value):
    encoded = json.dumps(value, sort_keys=True, default=str).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


class GenerationCheckpoint:
    def __init__(self, path, resume, settings):
        self.lock = threading.Lock()
        self.run_lock = open(f"{path}.lock", "a")
        try:
            fcntl.flock(self.run_lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            self.run_lock.close()
            raise RuntimeError(f"Another job is using the output directory for {path}") from None

        self.db = None
        try:
            self.db = sqlite3.connect(path, check_same_thread=False)
            # Use SQLite's default rollback journal for shared Snellius storage.
            self.db.execute("PRAGMA synchronous=FULL")
            with self.db:
                self.db.execute("CREATE TABLE IF NOT EXISTS settings (signature TEXT NOT NULL)")
                self.db.execute("""CREATE TABLE IF NOT EXISTS samples (
                    round INTEGER NOT NULL, topic TEXT NOT NULL, sample INTEGER NOT NULL,
                    request TEXT NOT NULL, response TEXT NOT NULL,
                    PRIMARY KEY (round, topic, sample)
                )""")
                signature = fingerprint(settings)
                prior = self.db.execute("SELECT signature FROM settings").fetchone()
                if not resume:
                    self.db.execute("DELETE FROM samples")
                    self.db.execute("DELETE FROM settings")
                elif prior is not None and prior[0] != signature:
                    raise ValueError("Resume settings differ from the checkpoint. Restore the original "
                                     "experiment settings or use a new output directory or ETAG.")
                if not resume or prior is None:
                    self.db.execute("INSERT INTO settings (signature) VALUES (?)", (signature,))
            count = self.db.execute("SELECT count(*) FROM samples").fetchone()[0]
            print(f"Generation checkpoint: {count} saved samples in {path}", flush=True)
        except BaseException:
            self.close()
            raise

    def close(self):
        try:
            if self.db is not None:
                self.db.close()
        finally:
            self.run_lock.close()

    def load(self, key, request):
        with self.lock:
            row = self.db.execute(
                "SELECT request, response FROM samples WHERE round=? AND topic=? AND sample=?", key
            ).fetchone()
        if row is None:
            return None
        if row[0] != request:
            raise ValueError(f"Generation request changed for checkpoint key {key}. "
                             "Restore the original prompt or use a new output directory or ETAG.")
        return json.loads(row[1])

    def save(self, key, request, response):
        with self.lock, self.db:
            self.db.execute("INSERT INTO samples VALUES (?, ?, ?, ?, ?)",
                            (*key, request, json.dumps(response, ensure_ascii=False)))
