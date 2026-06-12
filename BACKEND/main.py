from config import *
from dian_api import DianAPI
from downloader import Downloader
from extractor.unzipper import Unzipper
from extractor.xml_reader import XMLReader
from utils.logger import log, error
from paginator import Paginator
from auth_cookies import CookieAuth

import re
import json


def run():
    log("SYSTEM", "🚀 Iniciando sistema DIAN")

    # 🔐 1. Cargar sesión desde cookies
    auth = CookieAuth("state/cookies.json")
    session = auth.get_session()

    log("AUTH", "Sesión cargada manualmente ✔")

    # 🔥 2. Activar sesión + obtener token
    token = ""

    try:
        log("BOOT", "Activando sesión en portal DIAN...")

        resp = session.get(
            "https://catalogo-vpfe.dian.gov.co/Document/Sent",
            timeout=30
        )

        match = re.search(
            r'name="__RequestVerificationToken"\s+type="hidden"\s+value="([^"]+)"',
            resp.text
        )

        if match:
            token = match.group(1)
            log("BOOT", "Token antiforgery capturado ✔")
        else:
            log("BOOT", "⚠ No se encontró token (puede fallar)")

        log("BOOT", "Sesión activada ✔")

    except Exception as e:
        error("BOOT", f"Error activando sesión: {str(e)}")

    # 🟢 3. API + herramientas
    api = DianAPI(session)

    downloader = Downloader(session, DOWNLOAD_DIR)
    unzipper = Unzipper(EXTRACT_DIR)
    xml_reader = XMLReader()

    paginator = Paginator(PAGE_SIZE)

    # 🔥 TEST 1 PÁGINA
    log("PAGE", f"📄 Página {paginator.page} | start={paginator.start}")

    try:
        data = api.get_documents_page(
            START_DATE,
            END_DATE,
            start=paginator.start,
            length=PAGE_SIZE,
            token=token
        )

        documents = data.get("data", [])

        log("API", f"Documentos recibidos: {len(documents)}")

        if not documents:
            log("SYSTEM", "🏁 No hay datos en esta página")
            return

        # 🔍 DEBUG importante (solo el primero)
        try:
            log("DEBUG", "Primer documento:")
            log("DEBUG", json.dumps(documents[0], indent=2))
        except:
            pass

        for i, doc in enumerate(documents, 1):
            try:
                # 💥 FIX IMPORTANTE: múltiples posibles campos
                track_id = (
                    doc.get("trackId")
                    or doc.get("TrackId")
                    or doc.get("id")
                    or doc.get("Id")
                    or doc.get("documentKey")
                    or doc.get("DocumentKey")
                )

                if not track_id:
                    log("SKIP", f"Documento sin ID válido ({i})")
                    continue

                log("DOWNLOAD", f"⬇️ Descargando ID={track_id}")

                zip_path = downloader.download_zip(track_id)

                log("ZIP", f"📦 Guardado en: {zip_path}")

            except Exception as e:
                error("DOWNLOAD", f"Error ID={track_id}: {str(e)}")

    except Exception as e:
        error("API", f"Error en request: {str(e)}")

    log("SYSTEM", "✅ TEST DE 1 PÁGINA FINALIZADO")


if __name__ == "__main__":
    run()