import requests


def load_cookies_from_json(session: requests.Session, cookies_json):
    """
    Convierte cookies estilo navegador → requests.Session
    """
    for cookie in cookies_json:
        session.cookies.set(
            name=cookie.get("name"),
            value=cookie.get("value"),
            domain=cookie.get("domain"),
            path=cookie.get("path")
        )
    return session