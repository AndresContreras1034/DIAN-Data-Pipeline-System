# config.py

import os

# =========================
# FECHAS DIAN
# =========================
START_DATE = "2026-03-01"
END_DATE = "2026-03-31"

# =========================
# PAGINACIÓN
# =========================
PAGE_SIZE = 10

# =========================
# RUTAS COMO ANTES (MISMO PROYECTO)
# =========================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DOWNLOAD_DIR = os.path.join(BASE_DIR, "storage", "zip")
EXTRACT_DIR = os.path.join(BASE_DIR, "storage", "temp")
OUTPUT_DIR = os.path.join(BASE_DIR, "storage", "pdf")

# =========================
# CREAR CARPETAS
# =========================
os.makedirs(DOWNLOAD_DIR, exist_ok=True)
os.makedirs(EXTRACT_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)