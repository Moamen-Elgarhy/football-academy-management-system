import hashlib
import secrets
import database


def init_app():
    return database.create_tables()


def hash_password(password, salt):
    text = salt + password
    return hashlib.sha256(text.encode()).hexdigest()


def clean_text(value):
    return str(value).strip()


def check_age(age):
    age = clean_text(age)
    if not age.isdigit():
        return None
    age = int(age)
    if age < 4 or age > 60:
        return None
    return age


def check_fee(fee):
    fee = clean_text(fee)
    if fee.count(".") > 1 or not fee.replace(".", "").isdigit():
        return None
    return round(float(fee), 2)


def check_date(date_text):
    date_text = clean_text(date_text)
    parts = date_text.split("-")
    if len(parts) != 3:
        return False
    if len(parts[0]) != 4 or len(parts[1]) != 2 or len(parts[2]) != 2:
        return False
    return all(part.isdigit() for part in parts)


def register_user(username, password, confirm_password=None):
    username = clean_text(username)
    if username == "":
        return False, "Username is required"
    if len(username) < 3:
        return False, "Username must be at least 3 characters"
    if len(password) < 4:
        return False, "Password must contain at least 4 characters"
    if confirm_password is not None and password != confirm_password:
        return False, "Passwords do not match"
    user, _ = database.get_user_by_username(username)
    if user is not None:
        return False, "Username already exists"
    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)
    database.insert_user(username, password_hash, salt)
    return True, "Account created successfully"


def login_user(username, password):
    username = clean_text(username)
    if username == "" or password == "":
        return False
    user, _ = database.get_user_by_username(username)
    if user is None:
        return False
    return hash_password(password, user[3]) == user[2]


def add_player(name, age, month, fee, attendance_date):
    name = clean_text(name)
    month = clean_text(month)
    age = check_age(age)
    fee = check_fee(fee)
    if name == "":
        return False, "Player Name is required"
    if month == "":
        return False, "Subscription Month is required"
    if age is None:
        return False, "Age must be a number between 4 and 60"
    if fee is None:
        return False, "Monthly Fee must be a valid number"
    if not check_date(attendance_date):
        return False, "Date must follow YYYY-MM-DD format"
    player_id, _ = database.insert_player(name, age)
    database.insert_subscription(player_id, month, fee, "Unpaid")
    return True, "Player added successfully"


def get_all_players():
    players, _ = database.select_all_players()
    return players


def search_players(query):
    query = clean_text(query).lower()
    players, _ = database.select_all_players()
    if query == "":
        return players
    return [p for p in players if query in p[1].lower() or query == str(p[0])]


def update_player_info(player_id, new_name, new_age):
    new_name = clean_text(new_name)
    new_age = check_age(new_age)
    if new_name == "":
        return False, "Player Name is required"
    if new_age is None:
        return False, "Age must be a number between 4 and 60"
    rows, _ = database.update_player(player_id, new_name, new_age)
    return (True, "Player updated") if rows > 0 else (False, "Player not found")


def delete_player_profile(player_id):
    rows, _ = database.delete_player(player_id)
    return (True, "Player deleted") if rows > 0 else (False, "Player not found")
