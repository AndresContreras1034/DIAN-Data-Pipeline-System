import tkinter as tk
from tkinter import ttk
from ui.styles import COLORS, FONTS



# =========================
# PROGRESS BAR (BOOSTED)
# =========================
class ProgressBar(tk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            bg=COLORS["background"],
            **kwargs
        )

        self._create_style()

        # =========================
        # LABEL
        # =========================
        self.label = tk.Label(
            self,
            text="Progreso",
            bg=COLORS["background"],
            fg=COLORS["dark"],
            font=FONTS["subtitle"]
        )
        self.label.pack(anchor="w", pady=(0, 6))

        # =========================
        # PROGRESS BAR
        # =========================
        self.progress = ttk.Progressbar(
            self,
            orient="horizontal",
            mode="determinate",
            style="SAC.Horizontal.TProgressbar",
            maximum=100  # 🔥 importante
        )
        self.progress.pack(fill="x", pady=(0, 6))

        # =========================
        # STATUS TEXT
        # =========================
        self.status = tk.Label(
            self,
            text="Esperando...",
            bg=COLORS["background"],
            fg=COLORS["medium"],
            font=FONTS["text"]
        )
        self.status.pack(anchor="w")

        self.reset()

    # =========================
    # STYLE CONFIG
    # =========================
    def _create_style(self):
        style = ttk.Style()

        # ⚠️ evita reconfigurar muchas veces el theme
        try:
            style.theme_use("default")
        except:
            pass

        style.configure(
            "SAC.Horizontal.TProgressbar",
            troughcolor=COLORS["background_alt"],
            background=COLORS["primary"],
            thickness=8
        )

    # =========================
    # PUBLIC API
    # =========================
    def set_progress(self, value):
        """
        value: 0 - 100
        """
        self.progress.stop()  # 🔥 evita conflicto con indeterminate
        self.progress.config(mode="determinate")

        value = max(0, min(100, value))
        self.progress["value"] = value

        # 🔥 feedback visual automático
        if value >= 100:
            self.set_status("Finalizado")

        self.update_idletasks()

    def set_status(self, text):
        self.status.config(text=text)
        self.update_idletasks()

    def reset(self):
        self.progress.stop()
        self.progress.config(mode="determinate")
        self.progress["value"] = 0
        self.set_status("Esperando...")

    # =========================
    # INDETERMINATE MODE
    # =========================
    def start_indeterminate(self, status_text="Procesando..."):
        self.progress.config(mode="indeterminate")
        self.progress.start(10)
        self.set_status(status_text)

    def stop_indeterminate(self):
        self.progress.stop()
        self.progress.config(mode="determinate")