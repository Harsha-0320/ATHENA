"""One-time local setup. The admin password is never written to disk."""
import getpass
import json
import secrets
from accounts import CONFIG, mysql


def setup(admin, password, port=3306, target=CONFIG):
    if target.exists():
        raise RuntimeError("Account configuration already exists.")
    config = dict(host="127.0.0.1", port=port, user="athena_app", database="athena",
                  password=secrets.token_urlsafe(30)+"aA1!")
    with mysql.connect(host=config["host"], port=port, user=admin, password=password) as db:
        with db.cursor() as cur:
            cur.execute("CREATE DATABASE athena CHARACTER SET utf8mb4")
            cur.execute("CREATE TABLE athena.users (id BIGINT PRIMARY KEY AUTO_INCREMENT, "
                        "username VARCHAR(32) UNIQUE NOT NULL,password_hash VARCHAR(255) NOT NULL,"
                        "preferences JSON,memory TEXT) ENGINE=InnoDB")
            cur.execute("CREATE TABLE athena.sessions (token CHAR(64) PRIMARY KEY,owner BIGINT NOT NULL,"
                        "expires DATETIME NOT NULL, FOREIGN KEY(owner) REFERENCES athena.users(id) ON DELETE CASCADE) ENGINE=InnoDB")
            cur.execute("CREATE USER 'athena_app'@'127.0.0.1' IDENTIFIED BY %s", (config["password"],))
            cur.execute("GRANT SELECT, INSERT, UPDATE ON athena.users TO 'athena_app'@'127.0.0.1'")
            cur.execute("GRANT SELECT, INSERT, DELETE ON athena.sessions TO 'athena_app'@'127.0.0.1'")
    with target.open("x") as out:
        json.dump(config, out)


if __name__ == "__main__":
    setup(input("MySQL administrator [root]: ").strip() or "root", getpass.getpass("MySQL password: "))
    print("ATHENA accounts ready.")
