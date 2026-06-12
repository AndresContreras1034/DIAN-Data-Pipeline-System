import os
import xml.etree.ElementTree as ET


class XMLReader:
    def __init__(self):
        pass

    def parse_xml(self, xml_path):

        if not os.path.exists(xml_path):
            raise FileNotFoundError(f"No existe el XML: {xml_path}")

        tree = ET.parse(xml_path)
        root = tree.getroot()

        data = {
            "iva": 0.0,
            "total": 0.0,
            "invoice_number": None,
            "issuer_nit": None,
            "receiver_nit": None
        }

        # namespaces ignorados (DIAN usa muchos)
        for elem in root.iter():

            tag = (elem.tag or "").lower()
            text = (elem.text or "").strip()

            if not text:
                continue

            # 🔥 IVA (solo valores explícitos de impuestos)
            if "taxamount" in tag and "iva" in tag:
                try:
                    data["iva"] += float(text)
                except:
                    pass

            # 🔥 Total factura (más preciso)
            if "payableamount" in tag or "legalmonetarytotal" in tag:
                try:
                    data["total"] = float(text)
                except:
                    pass

            # 🔥 Número de factura (más seguro)
            if "invoicenumber" in tag or "id" in tag and len(text) <= 20:
                if text.isdigit() or any(c.isdigit() for c in text):
                    data["invoice_number"] = text

            # 🔥 NIT
            if "companyid" in tag or "registrationname" in tag:
                if not data["issuer_nit"]:
                    data["issuer_nit"] = text
                else:
                    data["receiver_nit"] = text

        return data

    def detect_iva_rate(self, iva, total):

        if not total or total == 0:
            return "unknown"

        rate = (iva / total) * 100

        # 🔥 tolerancia real DIAN
        if 17 <= rate <= 21:
            return "iva_19"
        elif 4 <= rate <= 7:
            return "iva_5"
        elif rate < 1:
            return "iva_0"
        else:
            return "other"

    def scan_folder(self, folder):

        results = []

        for root_dir, _, files in os.walk(folder):
            for file in files:

                if file.lower().endswith(".xml"):

                    path = os.path.join(root_dir, file)

                    try:
                        data = self.parse_xml(path)

                        data["file"] = path
                        data["iva_category"] = self.detect_iva_rate(
                            data["iva"],
                            data["total"]
                        )

                        results.append(data)

                    except Exception as e:
                        print(f"[XML ERROR] {file}: {e}")

        return results