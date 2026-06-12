import os
import requests

class Downloader:
    def __init__(self, session, download_dir="storage/zip"):
        self.session = session
        self.download_dir = download_dir
        os.makedirs(self.download_dir, exist_ok=True)

    def download_zip(self, track_id):
        url = f"https://catalogo-vpfe.dian.gov.co/Document/DownloadZipFiles?trackId={track_id}"

        r = self.session.get(url, stream=True)

        filename = f"{track_id}.zip"
        path = os.path.join(self.download_dir, filename)

        with open(path, "wb") as f:
            for chunk in r.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        return path