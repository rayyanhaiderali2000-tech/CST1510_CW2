from pathlib import Path
import bcrypt


USERS_FILE = Path(__file__).parent / "DATA" / "users.txt"


def generate_hash(password):
    byte_password = password.encode("utf-8")
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(byte_password, salt)
    return hashed.decode("utf-8")


def is_valid_hash(password, hashed):
    return bcrypt.checkpw(
        password.encode("utf-8"),
        hashed.encode("utf-8")
    )


def user_exists(username):
    if not USERS_FILE.exists():
        return False

    with USERS_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            saved_username = line.strip().split(",", 1)[0]
            if saved_username.lower() == username.lower():
                return True

    return False


def register_user(username, password):
    username = username.strip()

    if not username or "," in username:
        return False, "Invalid username."

    if len(password) < 8:
        return False, "Password must be at least 8 characters."

    if user_exists(username):
        return False, "Username already exists."

    USERS_FILE.parent.mkdir(parents=True, exist_ok=True)
    password_hash = generate_hash(password)

    with USERS_FILE.open("a", encoding="utf-8") as file:
        file.write(f"{username},{password_hash}\n")

    return True, "Registration successful."


def login_user(username, password):
    if not USERS_FILE.exists():
        return False, "Invalid username or password."

    with USERS_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            parts = line.strip().split(",", 1)

            if len(parts) != 2:
                continue

            saved_username, saved_hash = parts

            if saved_username.lower() == username.strip().lower():
                if is_valid_hash(password, saved_hash):
                    return True, "Login successful."
                return False, "Invalid username or password."

    return False, "Invalid username or password."


def main():
    print("1. Register")
    print("2. Login")

    choice = input("Choose an option: ").strip()

    if choice == "1":
        username = input("Enter username: ").strip()
        password = input("Enter password: ")
        success, message = register_user(username, password)

    elif choice == "2":
        username = input("Enter username: ").strip()
        password = input("Enter password: ")
        success, message = login_user(username, password)

    else:
        print("Invalid choice.")
        return

    print(message)


if __name__ == "__main__":
    main()
