import os
import sqlite3

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state.db")


def init():
    conn = sqlite3.connect(DB)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS state (
            course_id INTEGER PRIMARY KEY,
            cod TEXT,
            materia TEXT,
            paralelo TEXT,
            horario TEXT,
            cupos INTEGER
        )"""
    )
    conn.commit()
    conn.close()


def load_state():
    init()
    conn = sqlite3.connect(DB)
    rows = conn.execute("SELECT course_id, cupos FROM state").fetchall()
    conn.close()
    return {r[0]: r[1] for r in rows}


def save_state(courses):
    init()
    conn = sqlite3.connect(DB)
    for c in courses:
        conn.execute(
            """INSERT OR REPLACE INTO state
               (course_id, cod, materia, paralelo, horario, cupos)
               VALUES (?,?,?,?,?,?)""",
            (c["id"], c["cod"], c["materia"], c["paralelo"], c["horario"], c["cupos"]),
        )
    conn.commit()
    conn.close()
