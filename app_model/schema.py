"""
schema.py - Week 10: create the tables.
"""


def create_user_table(conn):
    """Create the users table if it is not there yet."""
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT NOT NULL UNIQUE COLLATE NOCASE,
            password_hash TEXT NOT NULL,
            role          TEXT DEFAULT 'user', 
            totp_secret   TEXT,
            first_name    TEXT,
            last_name     TEXT,
            email         TEXT,
            phone         TEXT
        )
    """)
    #PRAGMA asks "what columns exist now?"
    cur.execute("PRAGMA table_info(users)") #table_info(users) -> describe the table called users

    #columns is a variable that has been created. This builds a plain list of the table's columns name.
    columns = [row[1] for row in cur.fetchall()] #this returns the pragma rows. 

    #now we need to add the columns into the new table, we can just use a for loop for this, because there are 5 new columns added.
    new_columns = ["totp_secret", "first_name", "last_name", "email", "phone"]
    for name in new_columns:
        if name not in columns: #if name of these new columns are not in the original columns, then alter the table and add them.
            cur.execute(f"ALTER TABLE users ADD COLUMN {name} TEXT")
    
    conn.commit() 
    