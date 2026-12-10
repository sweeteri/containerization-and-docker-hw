import os
from contextlib import contextmanager

import psycopg
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

DATABASE_URL = os.environ["DATABASE_URL"]
app = FastAPI(title="Docker containerization demo")


class NoteInput(BaseModel):
    text: str = Field(min_length=1, max_length=1000)


@contextmanager
def database_connection():
    try:
        with psycopg.connect(DATABASE_URL) as connection:
            yield connection
    except psycopg.Error as error:
        raise HTTPException(status_code=503, detail="Database is unavailable") from error


@app.get("/health")
def health():
    with database_connection() as connection:
        connection.execute("SELECT 1")
    return {"status": "ok"}


@app.get("/notes")
def list_notes():
    with database_connection() as connection:
        rows = connection.execute(
            "SELECT id, text, created_at FROM notes ORDER BY id"
        ).fetchall()
    return [
        {"id": row[0], "text": row[1], "created_at": row[2].isoformat()}
        for row in rows
    ]


@app.post("/notes", status_code=201)
def create_note(note: NoteInput):
    with database_connection() as connection:
        row = connection.execute(
            "INSERT INTO notes (text) VALUES (%s) RETURNING id, text, created_at",
            (note.text,),
        ).fetchone()
    return {"id": row[0], "text": row[1], "created_at": row[2].isoformat()}
