import sqlite3

DB_PATH = "worldcup.db"


def get_open_matches(limit=6):

    conn = sqlite3.connect(DB_PATH)

    cur = conn.cursor()

    cur.execute("""
        SELECT
            match_id,
            home_team,
            away_team,
            match_datetime
        FROM matches
        WHERE status='scheduled'
        ORDER BY match_datetime
        LIMIT ?
    """, (limit,))

    matches = cur.fetchall()

    conn.close()

    return matches

def get_match(match_id):

    conn = sqlite3.connect(DB_PATH)

    cur = conn.cursor()

    cur.execute("""
        SELECT
            match_id,
            home_team,
            away_team,
            match_datetime
        FROM matches
        WHERE match_id = ?
    """, (match_id,))

    match = cur.fetchone()

    conn.close()

    return match

def register_user(
    telegram_id,
    username,
    full_name
):

    conn = sqlite3.connect(DB_PATH)

    cur = conn.cursor()

    cur.execute(
        """
        SELECT user_id
        FROM users
        WHERE telegram_id = ?
        """,
        (telegram_id,)
    )

    user = cur.fetchone()

    if user:

        conn.close()
        return

    cur.execute(
        """
        INSERT INTO users
        (
            telegram_id,
            username,
            full_name,
            joined_at
        )
        VALUES (?, ?, ?, datetime('now'))
        """,
        (
            telegram_id,
            username,
            full_name
        )
    )

    conn.commit()
    conn.close()

def user_exists(telegram_id):
    
    conn = sqlite3.connect(DB_PATH)

    cur = conn.cursor()

    cur.execute(
        """
        SELECT user_id
        FROM users
        WHERE telegram_id = ?
        """,
        (telegram_id,)
    )

    user = cur.fetchone()

    conn.close()

    return user is not None