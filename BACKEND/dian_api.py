import json
import time
import requests
from utils.logger import log, error


class DianAPI:
    def __init__(self, session: requests.Session):
        """
        Session ya autenticada con cookies DIAN
        """
        self.session = session
        self.base_url = "https://catalogo-vpfe.dian.gov.co"

        # Headers tipo navegador real
        self.headers = {
            "User-Agent": "Mozilla/5.0",
            "X-Requested-With": "XMLHttpRequest",
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "Origin": self.base_url,
            "Referer": f"{self.base_url}/Document/Sent"
        }

    def get_documents_page(
        self,
        start_date,
        end_date,
        start=0,
        length=10,
        token=None
    ):
        """
        Obtiene UNA página de documentos DIAN
        """

        url = f"{self.base_url}/Document/GetDocumentsPageToken"

        payload = {
            "draw": 1,
            "start": start,
            "length": length,
            "DocumentKey": "",
            "SerieAndNumber": "",
            "SenderCode": "",
            "ReceiverCode": "",
            "StartDate": start_date,
            "EndDate": end_date,
            "DocumentTypeId": "00",
            "Status": "0",
            "IsNextPage": "false",
            "FilterType": "2",
            "blockIndex": 0,
            "RadianStatus": "0",
        }

        # token antiforgery
        if token:
            payload["__RequestVerificationToken"] = token

        try:
            log("API", f"🌐 POST → {url}")
            log("API", f"📦 start={start} length={length}")

            t0 = time.time()

            response = self.session.post(
                url,
                data=payload,
                headers=self.headers,
                timeout=30
            )

            elapsed = round(time.time() - t0, 2)

            log("API", f"Status Code: {response.status_code}")
            log("API", f"⏱ Tiempo respuesta: {elapsed}s")

            # cookies activas
            try:
                cookies = list(self.session.cookies.get_dict().keys())
                log("DEBUG", f"Cookies activas: {cookies}")
            except:
                pass

            text = response.text

            # ❌ error HTTP
            if response.status_code != 200:
                error("API", f"HTTP {response.status_code}")
                return {"data": []}

            # ❌ sesión inválida (HTML login)
            if "<html" in text.lower():
                error("API", "❌ Respuesta HTML (sesión inválida o bloqueo DIAN)")
                log("DEBUG", f"HTML preview: {text[:300]}")
                return {"data": []}

            # ✅ parse JSON
            try:
                data = json.loads(text)

                log(
                    "DEBUG",
                    f"Response type: {type(data).__name__} | keys: {list(data.keys())}"
                )

                # 🔥 logs importantes DIAN
                if isinstance(data, dict):
                    log("API", f"recordsTotal: {data.get('recordsTotal')}")
                    log("API", f"recordsFiltered: {data.get('recordsFiltered')}")
                    log("API", f"Documentos página: {len(data.get('data', []))}")

                return data

            except Exception as e:
                error("API", f"JSON parse error: {str(e)}")
                log("DEBUG", f"RAW response: {text[:300]}")
                return {"data": []}

        except Exception as e:
            error("API", f"Request failed: {str(e)}")
            return {"data": []}