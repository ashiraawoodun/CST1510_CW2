"""
users.py - Week 10: everything about users, now stored in the database.

generate_hash and is_valid_hash are the Week 9 functions, unchanged.
register_user and login_user keep the same shape: they return (True or False, message).
"""
import pyotp
import sqlite3
import re
import bcrypt

class User:
    """One user's details, so we can write user.email instead of user[7]."""

    def __init__(self, username, role, first_name, last_name, email, phone):
        self.username = username
        self.role = role
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self.phone = phone

    @staticmethod #means this function lives inside the class but can be called without making an object first.
    def from_row(row):
        """Turn a database row into a User object."""
        return User(
            username=row[1],
            role=row[3],
            first_name=row[5],
            last_name=row[6],
            email=row[7],
            phone=row[8],
        )

    def full_name(self):
        """First and last name together."""
        return f"{self.first_name or ''} {self.last_name or ''}".strip()

    def contact(self):
        """The email or phone, whichever the user gave."""
        return self.email or self.phone or "-"

# ---- passwords (Week 9) -----------------------------------------------------

def generate_hash(password):
    """Turn a password into a bcrypt hash (returned as text)."""
    byte_password = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)
    return hashed.decode("utf-8")


def is_valid_hash(password, hashed):
    """True if the password matches the stored hash."""
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


# ---- SQL: create, read, update, delete -------------------------------------

#This function adds one NEW USER to the USERS table in database
def add_user(conn, username, password_hash, role="user", totp_secret=None, first_name=None, last_name=None, email=None, phone=None): #role and secret have defaults.If not given, role = user, secret= EMPTY 
    """INSERT one user. Raises sqlite3.IntegrityError if the username is taken."""
    cur = conn.cursor() #remember a cursor is a tool that sends SQL commands to the database
    #insert a new row using the 4 values
    cur.execute( 
        "INSERT INTO users (username, password_hash, role, totp_secret, first_name, last_name, email, phone) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", #? are placeholders filled in order by the tuple below
        (username, password_hash, role, totp_secret, first_name, last_name, email, phone),
    )
    conn.commit()

def get_user(conn, username): #this is done so that no 2 users have the same username
    """SELECT one user: (id, username, password_hash, role), or None."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    return cur.fetchone()
#this is added so that 2 users don't have the same email.
def get_user_by_email(conn, email):
    """SELECT one user by email or None."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE LOWER(email) = ?", (email.lower(),)) #email is stored in lowercase in the database, hence why we use.lower()
    return cur.fetchone()


def get_all_users(conn):
    """SELECT every user."""
    cur = conn.cursor()
    cur.execute("SELECT * FROM users")
    return cur.fetchall()


def update_role(conn, username, new_role):
    """UPDATE one user's role."""
    cur = conn.cursor()
    cur.execute("UPDATE users SET role = ? WHERE username = ?", (new_role, username))
    conn.commit()


def delete_user(conn, username):
    """DELETE one user. (Without the WHERE it would delete everybody!)"""
    cur = conn.cursor()
    cur.execute("DELETE FROM users WHERE username = ?", (username,))
    conn.commit()

    #MAKING A FUNCTION TO CHECK PASSWORD WHEN FORGOTTEN
def check_password(password):
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    
    #ADDING MORE PASSWORD REQUIREMENTS
    if not re.search(r"[A-Z]", password): 
        return False, "Add at least one capital letter"
    if not re.search(r"[a-z]", password):
        return False, "Add at least one lowercase letter"
    if not re.search(r"[0-9]", password):
        return False, "Add at least one number"
    if not re.search(r"[^A-Za-z0-9]", password):
        return False, "Add at least one symbol like ! or @"

    return True, ""  #this means ALL RULES HAVE BEEN PASSED

#RESETTING THE PASSWORD; FORGOT PASSWORD
def reset_password(conn, username, code, new_password):
    user = get_user(conn, username) #get_user is looking up the username
    if user is None or not user[4]: #no such user or user has no secret [4]
        return False, "Wrong username or code."
    #user[4] is the totp_secret (5th column). PYOTP takes that secret and builds the code maker.
    if not pyotp.TOTP(user[4]).verify(code, valid_window=1): #verify.. matches the code he typed to the phone. valid_window= 1 allows previous and next code to work too incase user types slow.
        return False, "Wrong username or code."

    ok, problem = check_password(new_password)
    if not ok:
        return False, problem

    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET password_hash = ? WHERE username = ?", #changes the hash for that specific user
    (generate_hash(new_password), username) #turns the new password into a bcrypt
    )
    conn.commit()
    return True, "Password changed. You can log in now."

    
# ---- register and log in (Week 9, now using the database) --------------------

def register_user(conn, username, password, first_name="", last_name="", email="", phone=""):
    """Add a new user. Returns (True or False, a message)."""
    username = username.strip()
    if username == "":
        return False, "Username cannot be empty."
    #now register_user just checks password and returns two values, same as login_user
    ok, problem = check_password(password)
    if not ok: #if password failed a rule, we stop and return its message
        return False, problem

    #if email is true; user selected email
    if email: #phone users leave email empty (""), so without this check, the 2nd phone user would match the 1st one's empty email and be refused. 
        user_email = get_user_by_email(conn, email)
        if user_email is not None:
            return False, "That email is already registered"


    
    secret = pyotp.random_base32() #makes a random string of 32 characters
    try:
        add_user(conn, username, generate_hash(password), totp_secret=secret, first_name=first_name, last_name= last_name, email = email.lower(), phone= phone )
    except sqlite3.IntegrityError:          # the UNIQUE rule on username
        return False, "That username is already taken."
    return True, "Registered. You can log in now."


def login_user(conn, username, password):
    """Check a username and password. Returns (True or False, a message)."""
    user = get_user(conn, username.strip())
    if user is not None and is_valid_hash(password, user[2]):
        return True, "Welcome back!"
    return False, "Wrong username or password."      # same message for both problems


def migrate_users_file(conn, path):
    """Copy the users from the Week 9 users.txt into the database. Returns how many were added."""
    if not path.exists():
        return 0
    added = 0
    with open(path, "r") as file:
        for line in file:
            name, password_hash = line.strip().split(",", 1)
            if get_user(conn, name) is None:
                add_user(conn, name, password_hash)
                added += 1
    return added