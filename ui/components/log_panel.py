import tkinter as tk
from ui.styles import COLORS, FONTS
from BACKEND.utils.logger import subscribe
import threading


class LogPanel(tk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            bg=COLORS["background"],
            **kwargs
        )

        # =========================
        # LABEL
        # =========================
        self.label = tk.Label(
            self,
            text="Logs",
            bg=COLORS["background"],
            fg=COLORS["dark"],
            font=FONTS["subtitle"]
        )
        self.label.pack(anchor="w", pady=(0, 6))

        # =========================
        # CONTAINER
        # =========================
        self.container = tk.Frame(
            self,
            bg=COLORS["border"],
            padx=1,
            pady=1
        )
        self.container.pack(fill="both", expand=True)

        inner = tk.Frame(self.container, bg="#0F0F11")
        inner.pack(fill="both", expand=True)

        scrollbar = tk.Scrollbar(inner)
        scrollbar.pack(side="right", fill="y")

        self.text = tk.Text(
            inner,
            height=10,
            bg="#0F0F11",
            fg="#E5E7EB",
            insertbackground="white",
            yscrollcommand=scrollbar.set,
            state="disabled",
            wrap="word",
            relief="flat",
            font=FONTS["small"]
        )
        self.text.pack(side="left", fill="both", expand=True)

        scrollbar.config(command=self.text.yview)

        # =========================
        # TAGS
        # =========================
        self.text.tag_config("info", foreground="#E5E7EB")
        self.text.tag_config("success", foreground="#22C55E")
        self.text.tag_config("warning", foreground="#FACC15")
        self.text.tag_config("error", foreground="#EF4444")
        self.text.tag_config("system", foreground="#60A5FA")
        self.text.tag_config("debug", foreground="#A78BFA")

        # =========================
        # 🔥 SUBSCRIPCIÓN AL BACKEND LOGGER
        # =========================
        subscribe(self._from_backend)

    # =========================
    # THREAD SAFE INSERT
    # =========================
    def _append(self, message, tag="info"):
        def _inner():
            self.text.config(state="normal")
            self.text.insert("end", message + "\n", tag)
            self.text.config(state="disabled")
            self.text.see("end")

        self.after(0, _inner)

    # =========================
    # BACKEND ENTRYPOINT
    # =========================
    def _from_backend(self, line, level, tag, msg):
        """
        Recibe logs desde utils.logger
        """

        if "[ERROR]" in line:
            self._append(line, "error")
        elif "[SYSTEM]" in line:
            self._append(line, "system")
        elif "[WARN]" in line:
            self._append(line, "warning")
        elif "[DEBUG]" in line:
            self._append(line, "debug")
        elif "✔" in line or "OK" in line:
            self._append(line, "success")
        else:
            self._append(line, "info")

    # =========================
    # UI HELPERS
    # =========================
    def info(self, message):
        self._append(f"[INFO] {message}", "info")

    def success(self, message):
        self._append(f"[OK] {message}", "success")

    def warning(self, message):
        self._append(f"[WARN] {message}", "warning")

    def error(self, message):
        self._append(f"[ERROR] {message}", "error")

    def system(self, message):
        self._append(f"[SYSTEM] {message}", "system")

    def clear(self):
        self.text.config(state="normal")
        self.text.delete("1.0", tk.END)
        self.text.config(state="disabled")