"""At-least-once delivery made safe: dedupe in the same transaction as the effect,
retry transient failures with full-jitter backoff, and park poison messages."""
import random
import sqlite3


class Transient(Exception):
    pass


def backoff(attempt, base=0.1, cap=5.0):
    return random.uniform(0, min(cap, base * 2 ** attempt))


def handle(db, msg, failures):
    if msg["amount"] is None:
        raise ValueError("amount missing")              # permanent: retrying cannot help
    if failures.get(msg["id"], 0) > 0:
        failures[msg["id"]] -= 1
        raise Transient("upstream timeout")
    with db:                                            # one transaction for both writes
        new = db.execute("INSERT OR IGNORE INTO seen VALUES (?)", (msg["id"],)).rowcount
        if new:
            db.execute("UPDATE balance SET total = total + ?", (msg["amount"],))


def consume(db, messages, failures, max_attempts=4):
    dead, waited = [], 0.0
    for msg in messages:
        for attempt in range(max_attempts):
            try:
                handle(db, msg, failures)
                break
            except Transient as e:
                waited += backoff(attempt)              # real code sleeps here
                error = e
            except ValueError as e:
                error = e
                dead.append((msg["id"], str(error)))
                break
        else:
            dead.append((msg["id"], f"gave up: {error}"))
        # commit the offset only now, after success or dead-lettering
    return dead, waited


if __name__ == "__main__":
    random.seed(1)
    db = sqlite3.connect(":memory:")
    db.executescript("CREATE TABLE seen(id TEXT PRIMARY KEY);"
                     "CREATE TABLE balance(total INT); INSERT INTO balance VALUES (0);")
    msgs = [{"id": "m1", "amount": 10}, {"id": "m2", "amount": 20},
            {"id": "m1", "amount": 10},                 # redelivered duplicate
            {"id": "m3", "amount": None}, {"id": "m4", "amount": 5}]
    dead, waited = consume(db, msgs, failures={"m2": 2, "m4": 99})
    print("balance:", db.execute("SELECT total FROM balance").fetchone()[0])
    print("dead letters:", dead)
    print(f"backoff waited: {waited:.2f}s")
