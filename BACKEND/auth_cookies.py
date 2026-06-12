import json
import requests
from pathlib import Path
from utils.logger import log, error


class CookieAuth:
    def __init__(self):
        # ruta real del archivo
        self.cookie_file = Path(__file__).resolve().parent / "state" / "cookies.json"

        # base DIAN
        self.base_url = "https://catalogo-vpfe.dian.gov.co"

    def get_session(self):
        session = requests.Session()

        log("AUTH", f"📁 Cookie file: {self.cookie_file}")

        # =========================
        # 1. CONEXIÓN BASE DIAN
        # =========================
        try:
            r = session.get(
                self.base_url,
                timeout=30,
                allow_redirects=True
            )

            log("AUTH", f"🌐 Status inicial: {r.status_code}")
            log("AUTH", f"🔁 Redirect final URL: {r.url}")

        except Exception as e:
            error("AUTH", f"Error creando sesión base: {str(e)}")
            return session

        # =========================
        # 2. CARGA COOKIES ARCHIVO
        # =========================
        if not self.cookie_file.exists():
            error("AUTH", "❌ cookies.json no existe")
            return session

        try:
            with open(self.cookie_file, "r", encoding="utf-8") as f:
                cookies = json.load(f)

            log("AUTH", f"🍪 Cookies en archivo: {len(cookies)}")

            for c in cookies:
                name = c.get("name")
                value = c.get("value")
                domain = c.get("domain")
                path = c.get("path", "/")

                if not name or value is None:
                    continue

                session.cookies.set(
                    name,
                    value,
                    domain=domain,
                    path=path
                )

                # log resumido (sin saturar)
                if name in [
                    "ARRAffinity",
                    "ARRAffinitySameSite",
                    "_ga",
                    "_gid",
                    "__RequestVerificationToken",
                    ".AspNet.ApplicationCookie",
                    "ASP.NET_SessionId"
                ]:
                    log("AUTH", f"→ {name} = {str(value)[:25]}...")

            log("AUTH", f"📦 Cookies en sesión FINAL: {len(session.cookies)}")

        except Exception as e:
            error("AUTH", f"Error leyendo cookies.json: {str(e)}")

        # =========================
        # 3. VALIDACIÓN SIMPLE
        # =========================
        if "login" in r.text.lower():
            error("AUTH", "❌ SESIÓN INVALIDA (DIAN login detectado)")
        else:
            log("AUTH", "✔ Sesión base activa")

        return session