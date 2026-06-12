import os
import re
import sys
import time
from datetime import datetime

# =========================
# 📌 PATH FIX
# =========================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

# =========================
# 📦 IMPORTS
# =========================
from config import *
from dian_api import DianAPI
from downloader import Downloader
from auth_cookies import CookieAuth

from processor.run_processing import main as process_main
from utils.logger import log, error
from state.runtime_state import state

# =========================
# 📁 CONST
# =========================
DOWNLOAD_DIR = os.path.join(BASE_DIR, "storage", "zip")

# =========================
# 🧠 DEBUG
# =========================
def debug(tag, msg):
    now = datetime.now().strftime("%H:%M:%S.%f")[:-3]
    print(f"[DEBUG {now}] [{tag}] {msg}")

# =========================
# 🚀 PIPELINE
# =========================
def run():

    debug("SYSTEM", "==============================")
    debug("SYSTEM", "🚀 PIPELINE DIAN STARTED")
    debug("SYSTEM", "==============================")

    debug("PATH", f"BASE_DIR: {BASE_DIR}")
    debug("PATH", f"DOWNLOAD_DIR: {DOWNLOAD_DIR}")

    # =========================
    # 🔐 AUTH
    # =========================
    debug("AUTH", "Cargando cookies...")

    auth = CookieAuth()
    session = auth.get_session()

    debug("AUTH", f"Cookies cargadas: {len(session.cookies)}")

    # =========================
    # 🔑 TOKEN
    # =========================
    token = ""

    try:
        debug("BOOT", "Solicitando página DIAN...")

        resp = session.get(
            "https://catalogo-vpfe.dian.gov.co/Document/Sent",
            timeout=30
        )

        if "login" in resp.text.lower():
            error("AUTH", "❌ NO AUTENTICADO")
            return

        match = re.search(
            r'name="__RequestVerificationToken"\s+type="hidden"\s+value="([^"]+)"',
            resp.text
        )

        if not match:
            error("BOOT", "❌ TOKEN NO ENCONTRADO")
            return

        token = match.group(1)
        debug("BOOT", f"Token OK: {token[:25]}...")

    except Exception as e:
        error("BOOT", str(e))
        return

    # =========================
    # 🔧 INIT
    # =========================
    api = DianAPI(session)
    downloader = Downloader(session, DOWNLOAD_DIR)

    os.makedirs(DOWNLOAD_DIR, exist_ok=True)

    state["downloaded"] = 0
    state["processed"] = 0
    state["total_docs"] = 0

    # =========================
    # 📡 PAGINACIÓN REAL
    # =========================
    debug("API", "Iniciando paginación completa...")

    all_docs = []
    start = 0
    length = PAGE_SIZE
    page = 1
    total_expected = None

    try:
        t0 = time.time()

        while True:

            debug("API", f"Página {page} | start={start}")

            data = api.get_documents_page(
                START_DATE,
                END_DATE,
                start=start,
                length=length,
                token=token
            )

            docs = data.get("data", [])

            # 🔥 total real DIAN
            if total_expected is None:
                total_expected = data.get("recordsTotal", 0)
                debug("API", f"TOTAL DIAN: {total_expected}")

            all_docs.extend(docs)

            debug("API", f"Página: {len(docs)} | acumulado: {len(all_docs)}")

            # stop conditions
            if len(docs) == 0:
                debug("API", "⚠ Página vacía → STOP")
                break

            if len(all_docs) >= total_expected:
                debug("API", "✔ TOTAL COMPLETADO")
                break

            start += length
            page += 1

        elapsed = round(time.time() - t0, 2)

        debug("API", f"FINAL: {len(all_docs)} documentos")
        debug("API", f"TIEMPO: {elapsed}s")

        documents = all_docs
        state["total_docs"] = len(documents)

        if not documents:
            error("API", "❌ SIN DOCUMENTOS")
            return

    except Exception as e:
        error("API", str(e))
        return

    # =========================
    # ⬇ DOWNLOAD
    # =========================
    debug("DOWNLOAD", "Iniciando descarga...")

    state["phase"] = "downloading"

    for i, doc in enumerate(documents, start=1):

        track_id = (
            doc.get("trackId")
            or doc.get("TrackId")
            or doc.get("id")
            or doc.get("Id")
            or doc.get("documentKey")
        )

        if not track_id:
            debug("SKIP", f"Doc {i} sin ID")
            continue

        debug("DOWNLOAD", f"[{i}] ID={track_id}")

        try:
            zip_path = downloader.download_zip(track_id)

            if zip_path and os.path.exists(zip_path):
                size = os.path.getsize(zip_path)
                log("DOWNLOAD", f"✔ {zip_path} ({size} bytes)")
            else:
                error("DOWNLOAD", f"❌ ZIP FAIL {track_id}")

            state["downloaded"] = i

        except Exception as e:
            error("DOWNLOAD", f"{track_id} → {str(e)}")

    # =========================
    # 🧠 PROCESS
    # =========================
    debug("PROCESS", "Procesando XML...")

    state["phase"] = "processing"

    try:
        process_main(state)
    except Exception as e:
        error("PROCESS", str(e))

    # =========================
    # ✅ DONE
    # =========================
    state["phase"] = "done"

    log("SYSTEM", "✅ PIPELINE COMPLETO")
    log("SYSTEM", f"📊 Descargados: {state['downloaded']}")
    log("SYSTEM", f"📊 Procesados: {state['processed']}")

# =========================
# ▶️ ENTRYPOINT
# =========================
if __name__ == "__main__":
    run()