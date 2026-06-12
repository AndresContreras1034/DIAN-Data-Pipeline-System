import os
import re
from pathlib import Path
from extractor.xml_reader import XMLReader
from extractor.pdf_handler import PDFHandler
from utils.logger import log, error


class Classifier:
    def __init__(self,
                 pdf_base="storage/pdf",
                 temp_dir="storage/temp"):

        self.xml_reader = XMLReader()
        self.pdf_handler = PDFHandler(base_output=pdf_base)
        self.temp_dir = Path(temp_dir)

    def _normalize(self, text):
        if not text:
            return ""
        return str(text).strip().lower()

    def classify_from_xml(self, xml_path):
        data = self.xml_reader.parse_xml(xml_path)

        if not data:
            raise ValueError(f"XML inválido o vacío: {xml_path}")

        iva = data.get("iva")
        total = data.get("total")

        if iva is None or total is None:
            raise ValueError(f"Datos incompletos en XML: {xml_path}")

        category = self.xml_reader.detect_iva_rate(iva, total)

        return category, data

    # 🚀 INDEXACIÓN GLOBAL
    def build_pdf_index(self, base_folder):
        pdf_index = {}

        for root, _, files in os.walk(base_folder):
            for file in files:
                if not file.lower().endswith(".pdf"):
                    continue

                full_path = os.path.join(root, file)
                key = file.lower()

                pdf_index[key] = full_path

        log("CLASSIFIER", f"📚 PDFs indexados: {len(pdf_index)}")
        return pdf_index

    # 🔥 MATCH CORREGIDO (POR NOMBRE DEL XML)
    def find_pdf_by_xml(self, xml_path, pdf_index):

        xml_name = os.path.basename(xml_path)
        base_name = os.path.splitext(xml_name)[0].lower()

        expected_pdf = f"{base_name}.pdf"

        return pdf_index.get(expected_pdf)

    def process_folder(self, xml_folder):

        xml_folder = Path(xml_folder)

        if not xml_folder.exists():
            error("CLASSIFIER", f"Carpeta no existe: {xml_folder}")
            return []

        results = []

        # 🚀 indexar PDFs UNA sola vez
        pdf_index = self.build_pdf_index(xml_folder)

        total_xml = 0

        for root, _, files in os.walk(xml_folder):

            for file in files:

                if not file.lower().endswith(".xml"):
                    continue

                total_xml += 1
                xml_path = os.path.join(root, file)

                try:
                    log("CLASSIFIER", f"📄 XML: {file}")

                    category, data = self.classify_from_xml(xml_path)

                    # 🔥 MATCH CORRECTO
                    pdf_path = self.find_pdf_by_xml(xml_path, pdf_index)

                    # ⚠️ SIN PDF (raro ahora)
                    if not pdf_path:
                        log("CLASSIFIER", f"⚠ Sin PDF asociado: {file}")

                        results.append({
                            "xml": xml_path,
                            "pdf": None,
                            "category": category,
                            "data": data
                        })
                        continue

                    final_path = self.pdf_handler.move_pdf(
                        pdf_path,
                        folder=category
                    )

                    log(
                        "CLASSIFIER",
                        f"📦 OK {category} | {os.path.basename(final_path)}"
                    )

                    results.append({
                        "xml": xml_path,
                        "pdf": final_path,
                        "category": category,
                        "data": data
                    })

                except Exception as e:
                    error("CLASSIFIER", f"Error en {file}: {str(e)}")

        log("CLASSIFIER", f"📊 XML procesados: {total_xml}")
        log("CLASSIFIER", f"📊 Resultados: {len(results)}")

        return results