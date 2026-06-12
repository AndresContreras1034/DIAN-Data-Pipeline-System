import os
import csv
from utils.logger import log, error
from extractor.xml_reader import XMLReader

XML_DIR = "storage/temp"
OUTPUT_FILE = "storage/csv/facturas.csv"

xml_reader = XMLReader()


def extract_fields(xml_data):
    """
    Convierte el XML parseado en un diccionario plano (CSV row)
    Ajusta aquí según tu XML real DIAN.
    """

    try:
        return {
            "id": xml_data.get("id"),
            "numero": xml_data.get("numero"),
            "serie": xml_data.get("serie"),
            "emisor": xml_data.get("emisor"),
            "receptor": xml_data.get("receptor"),
            "fecha": xml_data.get("fecha"),
            "total": xml_data.get("total"),
            "iva": xml_data.get("iva"),
        }

    except Exception as e:
        error("CSV", f"Error extrayendo campos: {str(e)}")
        return None


def parse_xml_file(xml_path):
    try:
        data = xml_reader.read(xml_path)
        return extract_fields(data)

    except Exception as e:
        error("XML", f"{xml_path} → {str(e)}")
        return None


def ensure_output():
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

    if not os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f,
                fieldnames=["id", "numero", "serie", "emisor", "receptor", "fecha", "total", "iva"]
            )
            writer.writeheader()


def save_row(row):
    with open(OUTPUT_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["id", "numero", "serie", "emisor", "receptor", "fecha", "total", "iva"]
        )
        writer.writerow(row)


def run():
    log("SYSTEM", "🚀 Iniciando XML → CSV")

    if not os.path.exists(XML_DIR):
        error("SYSTEM", f"No existe carpeta: {XML_DIR}")
        return

    ensure_output()

    xml_files = []
    for root, _, files in os.walk(XML_DIR):
        for f in files:
            if f.endswith(".xml"):
                xml_files.append(os.path.join(root, f))

    if not xml_files:
        log("SYSTEM", "⚠️ No hay XMLs para procesar")
        return

    log("SYSTEM", f"📄 XML encontrados: {len(xml_files)}")

    for xml_file in xml_files:
        log("XML", f"➡️ Procesando {os.path.basename(xml_file)}")

        row = parse_xml_file(xml_file)

        if row:
            save_row(row)
            log("CSV", f"✔ Guardado: {row.get('numero')}")

    log("SYSTEM", "✅ XML → CSV finalizado")


if __name__ == "__main__":
    run()