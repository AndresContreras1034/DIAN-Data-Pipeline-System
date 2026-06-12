import os
import zipfile
from utils.logger import log, error
from extractor.xml_reader import XMLReader

# 📁 rutas según tu proyecto
ZIP_DIR = "storage/zip"
EXTRACT_DIR = "storage/temp"

xml_reader = XMLReader()


def unzip_file(zip_path, extract_to):
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)

        log("UNZIP", f"📦 Extraído: {os.path.basename(zip_path)}")

    except Exception as e:
        error("UNZIP", f"{zip_path} → {str(e)}")


def process_xml(xml_path):
    try:
        data = xml_reader.read(xml_path)
        log("XML", f"📄 Leído: {os.path.basename(xml_path)}")
        return data

    except Exception as e:
        error("XML", f"{xml_path} → {str(e)}")
        return None


def run():
    log("SYSTEM", "🚀 Iniciando procesamiento de archivos (ZIP → XML)")

    if not os.path.exists(ZIP_DIR):
        error("SYSTEM", f"No existe carpeta: {ZIP_DIR}")
        return

    os.makedirs(EXTRACT_DIR, exist_ok=True)

    zip_files = [f for f in os.listdir(ZIP_DIR) if f.endswith(".zip")]

    if not zip_files:
        log("SYSTEM", "⚠️ No hay ZIPs para procesar")
        return

    log("SYSTEM", f"📦 ZIPs encontrados: {len(zip_files)}")

    for zip_name in zip_files:
        zip_path = os.path.join(ZIP_DIR, zip_name)

        log("ZIP", f"➡️ Procesando {zip_name}")

        # 1. descomprimir
        unzip_file(zip_path, EXTRACT_DIR)

        # 2. recorrer XMLs extraídos
        for root, _, files in os.walk(EXTRACT_DIR):
            for file in files:
                if not file.endswith(".xml"):
                    continue

                xml_path = os.path.join(root, file)

                data = process_xml(xml_path)

                if data:
                    log("DATA", f"✔ XML válido: {file}")

    log("SYSTEM", "✅ Procesamiento finalizado")


if __name__ == "__main__":
    run()