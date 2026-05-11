import os
import sqlite3
import uuid
from flask import current_app, g

def new_uuid():
    return str(uuid.uuid4())

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(current_app.config['DATABASE'])
        g.db.row_factory = sqlite3.Row
        g.db.execute('PRAGMA foreign_keys = ON')

    return g.db

def close_db(error=None):
    db = g.pop('db', None)

    if db is not None:
        db.close()

def init_db(app):
    db_path = app.config['DATABASE']

    if os.path.exists(db_path) and os.path.getsize(db_path) == 0:
        os.remove(db_path)

    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT name FROM sqlite_master WHERE type=\'table\' AND name=\'users\'')

        if not cursor.fetchone():
            cursor.execute(
                '''CREATE TABLE users (
                    id TEXT PRIMARY KEY NOT NULL,
                    username TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    password TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )'''
            )
        else:
            cursor.execute('PRAGMA table_info(users)')
            columns = [row[1] for row in cursor.fetchall()]

            if 'id' not in columns:
                cursor.execute('ALTER TABLE users ADD COLUMN id TEXT')

            if 'username' not in columns:
                cursor.execute('ALTER TABLE users ADD COLUMN username TEXT')

            if 'password' not in columns:
                cursor.execute('ALTER TABLE users ADD COLUMN password TEXT')

            if 'created_at' not in columns:
                cursor.execute('ALTER TABLE users ADD COLUMN created_at TEXT')
                cursor.execute(
                    'UPDATE users SET created_at = CURRENT_TIMESTAMP '
                    'WHERE created_at IS NULL OR created_at = \'\''
                )

            cursor.execute('SELECT rowid FROM users WHERE id IS NULL OR id = \'\'')
            missing_ids = cursor.fetchall()

            for row in missing_ids:
                cursor.execute(
                    'UPDATE users SET id = ? WHERE rowid = ?',
                    (new_uuid(), row[0]),
                )

        conn.commit()