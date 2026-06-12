import os
import zipfile
import shutil
import time
from pathlib import Path

# =========================
# 🔥 IMPORTS CORREGIDOS (MODO PAQUETE)
# =========================
from BACKEND.utils.logger import log, error
from BACKEND.extractor.xml_reader import XMLReader


# =========================
# 📁 RUTAS
# =========================

SOURCE_ZIP_DIR = Path("storage/zip")
BASE_STORAGE = Path("C:/dian")

ZIP_DIR = BASE_STORAGE / "zip"
EXTRACT_DIR = BASE_STORAGE / "temp"

# 🔥 carpetas destino clasificación
PDF_STORAGE = Path("storage/pdf")

IVA_0_DIR = PDF_STORAGE / "iva_0"
IVA_5_DIR = PDF_STORAGE / "iva_5"
IVA_19_DIR = PDF_STORAGE / "iva_19"
SIN_IVA_DIR = PDF_STORAGE / "sin_iva"

# =========================
# 📦 CREAR CARPETAS
# =========================
for d in [ZIP_DIR, EXTRACT_DIR, IVA_0_DIR, IVA_5_DIR, IVA_19_DIR, SIN_IVA_DIR]:
    d.mkdir(parents=True, exist_ok=True)

xml_reader = XMLReader()


# =========================
# 🔄 SYNC AUTOMÁTICO
# =========================
def sync_zip_files():
    log("SYNC", f"Origen: {SOURCE_ZIP_DIR}")
    log("SYNC", f"Destino: {ZIP_DIR}")

    if not SOURCE_ZIP_DIR.exists():
        error("SYNC", f"No existe origen: {SOURCE_ZIP_DIR}")
        return

    files = [f for f in SOURCE_ZIP_DIR.iterdir() if f.suffix.lower() == ".zip"]

    log("SYNC", f"🔄 ZIPs en origen: {len(files)}")

    for file in files:
        dst = ZIP_DIR / file.name

        try:
            if not dst.exists():
                log("SYNC", f"📥 Copiando nuevo: {file.name}")
                shutil.copy2(file, dst)

            elif file.stat().st_size != dst.stat().st_size:
                log("SYNC", f"🔁 Actualizando: {file.name}")
                shutil.copy2(file, dst)

            else:
                log("SYNC", f"⏭ Ya existe: {file.name}")

        except Exception as e:
            error("SYNC", f"{file.name} → {str(e)}")


# =========================
# 📦 UNZIP
# =========================
def unzip_file(zip_path, extract_to):
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:

            bad = zip_ref.testzip()
            if bad:
                error("UNZIP", f"ZIP corrupto: {bad}")
                return False

            members = zip_ref.infolist()
            log("UNZIP", f"📦 Archivos en ZIP: {len(members)}")

            for member in members:

                if member.is_dir():
                    continue

                if ".." in member.filename or member.filename.startswith("/"):
                    error("UNZIP", f"Ruta insegura: {member.filename}")
                    continue

                zip_ref.extract(member, extract_to)

        log("UNZIP", f"✔ Extraído: {os.path.basename(zip_path)}")
        return True

    except Exception as e:
        error("UNZIP", f"{zip_path} → {str(e)}")
        return False


# =========================
# 📄 XML
# =========================
def process_xml(xml_path):
    try:
        data = xml_reader.parse_xml(xml_path)
        log("XML", f"📄 OK: {os.path.basename(xml_path)}")
        return data

    except Exception as e:
        error("XML", f"{xml_path} → {str(e)}")
        return None


# =========================
# 🧠 CLASIFICADOR IVA
# =========================
def classify_and_save(xml_path, data):
    try:
        iva = str(data.get("iva", "sin")).lower()

        if "19" in iva:
            dest_dir = IVA_19_DIR
        elif "5" in iva:
            dest_dir = IVA_5_DIR
        elif "0" in iva:
            dest_dir = IVA_0_DIR
        else:
            dest_dir = SIN_IVA_DIR

        dest_file = dest_dir / Path(xml_path).name
        shutil.copy2(xml_path, dest_file)

        log("SAVE", f"📁 Guardado en {dest_dir.name}: {dest_file.name}")

    except Exception as e:
        error("SAVE", f"{xml_path} → {str(e)}")


# =========================
# 🚀 CORE PROCESS
# =========================
def run_processing(state=None):

    log("SYSTEM", "🚀 Iniciando procesamiento ZIP → XML")

    t_global = time.time()

    if state:
        state["running"] = True
        state["processed"] = 0

    sync_zip_files()

    zip_files = [f for f in ZIP_DIR.iterdir() if f.suffix.lower() == ".zip"]
    total = len(zip_files)

    log("SYSTEM", f"📦 ZIPs encontrados en destino: {total}")

    if not zip_files:
        log("SYSTEM", "⚠️ No hay ZIPs para procesar")
        return

    for i, zip_file in enumerate(zip_files, start=1):

        t0 = time.time()

        log("ZIP", f"[{i}/{total}] ➡️ {zip_file.name}")

        short_name = zip_file.stem[:25]
        zip_extract_folder = EXTRACT_DIR / short_name

        if zip_extract_folder.exists():
            shutil.rmtree(zip_extract_folder)

        zip_extract_folder.mkdir(parents=True, exist_ok=True)

        ok = unzip_file(zip_file, zip_extract_folder)

        if not ok:
            continue

        xml_count = 0

        for root, _, files in os.walk(zip_extract_folder):
            for file in files:

                if not file.lower().endswith(".xml"):
                    continue

                xml_path = os.path.join(root, file)

                data = process_xml(xml_path)

                if data:
                    xml_count += 1
                    classify_and_save(xml_path, data)

        log("ZIP", f"📄 XML procesados: {xml_count}")

        shutil.rmtree(zip_extract_folder)

        elapsed = round(time.time() - t0, 2)
        log("ZIP", f"⏱ Tiempo ZIP: {elapsed}s")

        if state:
            state["processed"] = i

    total_time = round(time.time() - t_global, 2)

    if state:
        state["running"] = False

    log("SYSTEM", f"✅ Procesamiento finalizado en {total_time}s")


# =========================
# ENTRYPOINT
# =========================
def main(state=None):
    return run_processing(state)


if __name__ == "__main__":
    main()