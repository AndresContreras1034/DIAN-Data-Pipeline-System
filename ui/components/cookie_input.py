import tkinter as tk
import json
from pathlib import Path
from ui.styles import COLORS, FONTS


# =========================
# COOKIE INPUT (PRO)
# =========================
class CookieInput(tk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            bg=COLORS["background"],
            **kwargs
        )

        self.placeholder = "Pega aquí las cookies en formato JSON..."
        self.has_error = False

        # =========================
        # LABEL
        # =========================
        self.label = tk.Label(
            self,
            text="Autenticación (Cookies JSON)",
            bg=COLORS["background"],
            fg=COLORS["dark"],
            font=FONTS["subtitle"]
        )
        self.label.pack(anchor="w", pady=(0, 6))

        # =========================
        # BORDER
        # =========================
        self.container = tk.Frame(
            self,
            bg=COLORS["border"],
            padx=1,
            pady=1
        )
        self.container.pack(fill="x")

        inner = tk.Frame(self.container, bg="white")
        inner.pack(fill="both", expand=True)

        # =========================
        # TEXT AREA
        # =========================
        self.text = tk.Text(
            inner,
            height=8,
            bg="white",
            fg=COLORS["dark"],
            relief="flat",
            wrap="word",
            font=FONTS["text"]
        )
        self.text.pack(fill="both", expand=True)

        self.text.insert("1.0", self.placeholder)
        self.text.config(fg=COLORS["medium"])

        # =========================
        # BOTÓN GUARDAR
        # =========================
        tk.Button(
            self,
            text="Guardar cookies",
            command=self.save_to_backend
        ).pack(pady=6)

        # =========================
        # EVENTS
        # =========================
        self.text.bind("<FocusIn>", self._on_focus_in)
        self.text.bind("<FocusOut>", self._on_focus_out)
        self.text.bind("<Key>", self._on_typing)

    # =========================
    # PLACEHOLDER
    # =========================
    def _on_focus_in(self, event):
        if self._get_raw() == self.placeholder:
            self.text.delete("1.0", tk.END)
            self.text.config(fg=COLORS["dark"])

    def _on_focus_out(self, event):
        if not self._get_raw():
            self.text.insert("1.0", self.placeholder)
            self.text.config(fg=COLORS["medium"])

    def _on_typing(self, event):
        if self.has_error:
            self.clear_error()

    # =========================
    # UTILS
    # =========================
    def _get_raw(self):
        return self.text.get("1.0", tk.END).strip()

    # =========================
    # PUBLIC
    # =========================
    def get_value(self):
        value = self._get_raw()
        if value == self.placeholder or not value:
            return None
        return value

    # =========================
    # SAVE TO BACKEND 🔥
    # =========================
    def save_to_backend(self):
        try:
            raw = self.get_value()

            if not raw:
                self.set_error()
                print("[UI] Cookies vacías")
                return

            cookies = json.loads(raw)

            path = Path("BACKEND/state/cookies.json")
            path.parent.mkdir(parents=True, exist_ok=True)

            with open(path, "w", encoding="utf-8") as f:
                json.dump(cookies, f, indent=2)

            self.clear_error()
            print("[UI] Cookies guardadas en backend ✔")

        except json.JSONDecodeError:
            self.set_error()
            print("[UI] JSON inválido en cookies")

        except Exception as e:
            self.set_error()
            print(f"[UI] Error guardando cookies: {e}")

    # =========================
    # ERROR UI
    # =========================
    def set_error(self):
        self.has_error = True
        self.label.config(fg=COLORS["primary"])

    def clear_error(self):
        self.has_error = False
        self.label.config(fg=COLORS["dark"])