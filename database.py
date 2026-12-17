import sqlite3

DB_NAME = "football_academy.db"


def connect_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        password_salt TEXT NOT NULL
    )""")

    cur.execute("""CREATE TABLE IF NOT EXISTS players (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER NOT NULL
    )""")

    cur.execute("""CREATE TABLE IF NOT EXISTS subscriptions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        player_id INTEGER NOT NULL,
        month TEXT NOT NULL,
        amount REAL NOT NULL,
        status TEXT NOT NULL,
        FOREIGN KEY (player_id) REFERENCES players(id) ON DELETE CASCADE
    )""")

    cur.execute("""CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        player_id INTEGER NOT NULL,
        attendance_date TEXT NOT NULL,
        status TEXT NOT NULL,
        FOREIGN KEY (player_id) REFERENCES players(id) ON DELETE CASCADE
    )""")

    conn.commit()
    conn.close()
    return True, None


def get_user_by_username(username):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cur.fetchone()
    conn.close()
    return user, None


def insert_user(username, password_hash, password_salt):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO users (username, password_hash, password_salt) VALUES (?, ?, ?)",
        (username, password_hash, password_salt)
    )
    conn.commit()
    conn.close()
    return True, None


def insert_player(name, age):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("INSERT INTO players (name, age) VALUES (?, ?)", (name, age))
    player_id = cur.lastrowid
    conn.commit()
    conn.close()
    return player_id, None


def select_all_players():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT id, name, age FROM players ORDER BY id")
    players = cur.fetchall()
    conn.close()
    return players, None


def update_player(player_id, name, age):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        "UPDATE players SET name = ?, age = ? WHERE id = ?",
        (name, age, player_id)
    )
    rows = cur.rowcount
    conn.commit()
    conn.close()
    return rows, None


def delete_player(player_id):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM players WHERE id = ?", (player_id,))
    rows = cur.rowcount
    conn.commit()
    conn.close()
    return rows, None


def insert_subscription(player_id, month, amount, status):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO subscriptions (player_id, month, amount, status) VALUES (?, ?, ?, ?)",
        (player_id, month, amount, status)
    )
    conn.commit()
    conn.close()
    return True, None


def select_subscriptions_by_player(player_id):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, player_id, month, amount, status FROM subscriptions WHERE player_id = ? ORDER BY id DESC",
        (player_id,)
    )
    records = cur.fetchall()
    conn.close()
    return records, None


def select_all_subscriptions():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT id, player_id, month, amount, status FROM subscriptions ORDER BY id DESC")
    records = cur.fetchall()
    conn.close()
    return records, None


def select_paid_players():
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("""SELECT players.id, players.name, players.age,
                  subscriptions.month, subscriptions.amount
                  FROM players
                  JOIN subscriptions ON players.id = subscriptions.player_id
                  WHERE subscriptions.status = 'Paid'
                  ORDER BY players.name""")
    records = cur.fetchall()
    conn.close()
    return records, None


def update_subscription_status(player_id, status, month=None):
    conn = connect_db()
    cur = conn.cursor()

    if month is None:
        cur.execute(
            "UPDATE subscriptions SET status = ? WHERE id = (SELECT id FROM subscriptions WHERE player_id = ? ORDER BY id DESC LIMIT 1)",
            (status, player_id)
        )
    else:
        cur.execute(
            "UPDATE subscriptions SET status = ? WHERE id = (SELECT id FROM subscriptions WHERE player_id = ? AND month = ? ORDER BY id DESC LIMIT 1)",
            (status, player_id, month)
        )

    rows = cur.rowcount
    conn.commit()
    conn.close()
    return rows, None


def get_attendance_by_player_and_date(player_id, attendance_date):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, player_id, attendance_date, status FROM attendance WHERE player_id = ? AND attendance_date = ? ORDER BY id DESC LIMIT 1",
        (player_id, attendance_date)
    )
    record = cur.fetchone()
    conn.close()
    return record, None


def select_attendance_by_player(player_id):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, player_id, attendance_date, status FROM attendance WHERE player_id = ? ORDER BY attendance_date DESC, id DESC",
        (player_id,)
    )
    records = cur.fetchall()
    conn.close()
    return records, None


def insert_attendance(player_id, attendance_date, status):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO attendance (player_id, attendance_date, status) VALUES (?, ?, ?)",
        (player_id, attendance_date, status)
    )
    conn.commit()
    conn.close()
    return True, None


def update_attendance_status(attendance_id, status):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("UPDATE attendance SET status = ? WHERE id = ?", (status, attendance_id))
    rows = cur.rowcount
    conn.commit()
    conn.close()
    return rows, None
