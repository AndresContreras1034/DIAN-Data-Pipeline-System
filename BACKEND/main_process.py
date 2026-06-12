import os
import zipfile
import shutil
from datetime import datetime

DOWNLOAD_DIR = "storage/zip"
EXTRACT_DIR = "storage/temp"
PDF_OUTPUT_DIR = "storage/pdf"


def log(module, message):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{now}] [{module}] {message}")


def extract_zip(zip_path):
    folder_name = os.path.basename(zip_path)[:24]
    extract_path = os.path.join(EXTRACT_DIR, folder_name)

    os.makedirs(extract_path, exist_ok=True)

    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        files = zip_ref.namelist()

        log("UNZIP", f"📦 Archivos dentro del ZIP: {len(files)}")
        log("UNZIP", f"📄 Contenido: {files}")

        zip_ref.extractall(extract_path)

    log("UNZIP", f"✅ Extraído correctamente: {folder_name}")
    return extract_path, files


def classify(xml_path, pdf_files):
    """
    Simulación de classifier (ajusta a tu lógica real)
    """
    log("CLASSIFIER", "🧠 Iniciando classifier...")

    pdf = pdf_files[0] if pdf_files else None

    # Aquí deberías parsear XML realmente
    result = {
        "iva": 0.0,
        "total": 0.0,
        "invoice_number": "unknown",
        "issuer_nit": "unknown",
        "receiver_nit": "unknown"
    }

    category = "iva_0"

    log("CLASSIFIER", f"📦 OK {category} | {pdf}")

    return {
        "xml": xml_path,
        "pdf": pdf,
        "category": category,
        "data": result
    }


def process_zip(zip_path, index, total):
    log("ZIP", f"[{index}/{total}] ➡ Archivo: {os.path.basename(zip_path)}")
    log("ZIP", f"📍 Ruta completa: {zip_path}")

    extract_path, files = extract_zip(zip_path)

    xml_files = [f for f in files if f.endswith(".xml")]
    pdf_files = [f for f in files if f.endswith(".pdf")]

    results = []

    for xml in xml_files:
        xml_path = os.path.join(extract_path, xml)

        result = classify(xml_path, pdf_files)
        results.append(result)

        log("RESULT", str(result))

    return results


def main():
    log("SYSTEM", "🚀 INICIANDO PROCESAMIENTO DIAN (ZIP → XML → PDF)")
    log("SYSTEM", f"📂 DOWNLOAD_DIR = {os.path.abspath(DOWNLOAD_DIR)}")
    log("SYSTEM", f"📂 EXTRACT_DIR = {os.path.abspath(EXTRACT_DIR)}")

    if not os.path.exists(EXTRACT_DIR):
        os.makedirs(EXTRACT_DIR)

    zip_files = [f for f in os.listdir(DOWNLOAD_DIR) if f.endswith(".zip")]

    log("SYSTEM", f"📦 ZIPs encontrados: {len(zip_files)}")

    total_results = []

    for i, zip_file in enumerate(zip_files, start=1):
        zip_path = os.path.join(DOWNLOAD_DIR, zip_file)

        results = process_zip(zip_path, i, len(zip_files))
        total_results.extend(results)

    log("SYSTEM", f"📊 Documentos procesados: {len(total_results)}")
    log("SYSTEM", "✅ PROCESAMIENTO FINALIZADO")


if __name__ == "__main__":
    main()