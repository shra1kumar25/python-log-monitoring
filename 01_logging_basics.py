import logging

logging.basicConfig(
    filename="app.log",
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def login(username):
    logging.info(f"Login attempt for user: {username}")

    if username == "admin":
        logging.info("Admin login successful")
    else:
        logging.warning(f"Invalid login attempt: {username}")

login("admin")
login("john")
login("sravan")