import tkinter as tk
from tkinter import ttk
import sys
from pathlib import Path


# 🔥 conectar BACKEND (CRÍTICO)
sys.path.append(str(Path(__file__).resolve().parents[1] / "BACKEND"))

from ui.styles import COLORS
from ui.views import MainView


def run_app():
    root = tk.Tk()

    # =========================
    # CONFIGURACIÓN VENTANA
    # =========================
    root.title("Automatizador DIAN - SAC")
    root.geometry("700x600")
    root.configure(bg=COLORS["background"])

    center_window(root, 700, 600)

    # =========================
    # ESTILO (TTK)
    # =========================
    style = ttk.Style()

    try:
        style.theme_use("default")
    except:
        pass

    style.configure(
        "TProgressbar",
        thickness=10
    )

    # =========================
    # CARGAR VISTA PRINCIPAL
    # =========================
    app = MainView(root)
    app.pack(fill="both", expand=True)

    root.mainloop()


# =========================
# UTILIDAD: CENTRAR VENTANA
# =========================
def center_window(root, width, height):
    root.update_idletasks()  # 🔥 importante para evitar bugs

    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()

    x = int((screen_width / 2) - (width / 2))
    y = int((screen_height / 2) - (height / 2))

    root.geometry(f"{width}x{height}+{x}+{y}")


# =========================
# ENTRYPOINT
# =========================
if __name__ == "__main__":
    run_app()