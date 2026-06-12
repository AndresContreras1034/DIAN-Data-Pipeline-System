import os
import shutil


class PDFHandler:
    def __init__(self, base_output="storage/pdf"):
        self.base_output = base_output
        os.makedirs(self.base_output, exist_ok=True)

    def move_pdf(self, pdf_path, custom_name=None, folder=None):

        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"No existe el archivo: {pdf_path}")

        if not pdf_path.lower().endswith(".pdf"):
            raise ValueError("El archivo no es PDF")

        target_dir = self.base_output

        if folder:
            target_dir = os.path.join(self.base_output, folder)

        os.makedirs(target_dir, exist_ok=True)

        original_name = os.path.basename(pdf_path)

        if custom_name:
            # 🔥 asegurar extensión
            if not custom_name.lower().endswith(".pdf"):
                custom_name += ".pdf"
            filename = custom_name
        else:
            filename = original_name

        target_path = os.path.join(target_dir, filename)

        # 🔥 evitar sobrescritura silenciosa
        if os.path.exists(target_path):
            base, ext = os.path.splitext(filename)
            counter = 1
            while os.path.exists(target_path):
                filename = f"{base}_{counter}{ext}"
                target_path = os.path.join(target_dir, filename)
                counter += 1

        shutil.move(pdf_path, target_path)

        return target_path

    def list_pdfs(self, directory):

        pdfs = []

        for root, _, files in os.walk(directory):
            for file in files:
                if file.lower().endswith(".pdf"):
                    pdfs.append(os.path.join(root, file))

        return pdfs

    def clean_temp(self, directory):

        if not os.path.exists(directory):
            return

        for root, dirs, files in os.walk(directory, topdown=False):
            for file in files:
                os.remove(os.path.join(root, file))
            for dir in dirs:
                shutil.rmtree(os.path.join(root, dir), ignore_errors=True)