import os
import zipfile
import shutil
from pathlib import Path
from utils.logger import log, error


class Unzipper:
    def __init__(self, extract_dir="storage/temp"):
        self.extract_dir = Path(extract_dir)
        self.extract_dir.mkdir(parents=True, exist_ok=True)

    def unzip(self, zip_path, clean_after=False):

        zip_path = Path(zip_path)

        if not zip_path.exists():
            error("UNZIP", f"No existe el ZIP: {zip_path}")
            return None

        # 🔥 FIX: acortar nombre para evitar MAX_PATH en Windows
        zip_name = zip_path.stem[:25]

        target_folder = self.extract_dir / zip_name

        # 🔄 limpiar carpeta destino si existe
        if target_folder.exists():
            shutil.rmtree(target_folder)

        target_folder.mkdir(parents=True, exist_ok=True)

        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:

                # 🔍 validar integridad
                bad_file = zip_ref.testzip()
                if bad_file:
                    error("UNZIP", f"ZIP corrupto: {bad_file}")
                    return None

                members = zip_ref.infolist()

                log("UNZIP", f"📦 Archivos dentro del ZIP: {len(members)}")
                log("UNZIP", f"📄 Contenido: {[m.filename for m in members]}")

                for i, member in enumerate(members):

                    log("UNZIP", f"➡ [{i}] {member.filename}")

                    if member.is_dir():
                        continue

                    member_path = Path(member.filename)

                    # 🔒 PROTECCIÓN REAL contra Zip Slip
                    if member_path.is_absolute() or ".." in member_path.parts:
                        error("UNZIP", f"Ruta insegura detectada: {member.filename}")
                        continue

                    try:
                        # 🚀 extracción segura
                        zip_ref.extract(member, target_folder)

                    except Exception as e:
                        error("UNZIP", f"Error extrayendo archivo {member.filename}: {str(e)}")
                        continue

        except Exception as e:
            error("UNZIP", f"Error extrayendo {zip_path}: {str(e)}")
            return None

        # 🧹 borrar ZIP si se pide
        if clean_after:
            try:
                zip_path.unlink()
            except Exception as e:
                error("UNZIP", f"No se pudo borrar ZIP: {str(e)}")

        log("UNZIP", f"✅ Extraído correctamente: {zip_name}")

        return str(target_folder)

    def extract_all(self, zip_folder, clean_after=False):

        extracted = []
        zip_folder = Path(zip_folder)

        if not zip_folder.exists():
            error("UNZIP", f"Carpeta no existe: {zip_folder}")
            return []

        for file in zip_folder.iterdir():

            if file.suffix.lower() != ".zip":
                continue

            folder = self.unzip(file, clean_after=clean_after)

            if folder:
                extracted.append(folder)

        return extracted

    def clean_extracted(self):

        if self.extract_dir.exists():
            shutil.rmtree(self.extract_dir)

        self.extract_dir.mkdir(parents=True, exist_ok=True)
        log("UNZIP", "🧹 Temp limpiado")