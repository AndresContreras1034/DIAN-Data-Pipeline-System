import requests
import json

SESSION_FILE = "state/session.json"


class Auth:
    def __init__(self):
        self.session = requests.Session()

    def load_cookies(self):
        try:
            with open(SESSION_FILE, "r", encoding="utf-8") as f:
                cookies = json.load(f)

            for c in cookies:
                self.session.cookies.set(c["name"], c["value"])

            return True

        except:
            return False

    def get_session(self):
        return self.session