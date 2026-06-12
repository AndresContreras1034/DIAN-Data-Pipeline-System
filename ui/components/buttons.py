import tkinter as tk
from ui.styles import COLORS, FONTS


# =========================
# BOTÓN BASE BOOSTED
# =========================
class BaseButton(tk.Button):
    def __init__(
        self,
        master,
        text="",
        command=None,
        bg=COLORS["primary"],
        fg="white",
        hover_bg=None,
        active_bg=None,
        font=FONTS["text"],
        padx=14,
        pady=8,
        **kwargs
    ):
        self.default_bg = bg
        self.hover_bg = hover_bg or bg
        self.active_bg = active_bg or bg

        super().__init__(
            master,
            text=text,
            command=command,
            bg=self.default_bg,
            fg=fg,
            activebackground=self.active_bg,
            activeforeground=fg,
            relief="flat",
            bd=0,
            padx=padx,
            pady=pady,
            font=font,
            cursor="hand2",
            **kwargs
        )

        # Eventos de interacción (hover / press)
        self.bind("<Enter>", self._on_hover)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    # =========================
    # EVENTOS UI
    # =========================
    def _on_hover(self, event):
        if self["state"] != "disabled":
            self.configure(bg=self.hover_bg)

    def _on_leave(self, event):
        if self["state"] != "disabled":
            self.configure(bg=self.default_bg)

    def _on_press(self, event):
        if self["state"] != "disabled":
            self.configure(bg=self.active_bg)

    def _on_release(self, event):
        if self["state"] != "disabled":
            self.configure(bg=self.hover_bg)

    # =========================
    # CONTROL DE ESTADO
    # =========================
    def set_disabled(self):
        self.configure(state="disabled", bg=COLORS["light"], fg=COLORS["medium"], cursor="arrow")

    def set_enabled(self):
        self.configure(state="normal", bg=self.default_bg, fg="white", cursor="hand2")


# =========================
# BOTÓN PRIMARIO (CTA)
# =========================
class PrimaryButton(BaseButton):
    def __init__(self, master, text="", command=None, **kwargs):
        super().__init__(
            master,
            text=text,
            command=command,
            bg=COLORS["primary"],
            fg="white",
            hover_bg=COLORS["primary_hover"],
            active_bg=COLORS["dark"],
            font=FONTS["subtitle"],
            **kwargs
        )


# =========================
# BOTÓN SECUNDARIO
# =========================
class SecondaryButton(BaseButton):
    def __init__(self, master, text="", command=None, **kwargs):
        super().__init__(
            master,
            text=text,
            command=command,
            bg=COLORS["background_alt"],
            fg=COLORS["dark"],
            hover_bg=COLORS["light"],
            active_bg=COLORS["medium"],
            font=FONTS["text"],
            **kwargs
        )


# =========================
# BOTÓN DESHABILITADO (ESTÁTICO)
# =========================
class DisabledButton(tk.Button):
    def __init__(self, master, text="", **kwargs):
        super().__init__(
            master,
            text=text,
            state="disabled",
            bg=COLORS["light"],
            fg=COLORS["medium"],
            relief="flat",
            bd=0,
            padx=14,
            pady=8,
            font=FONTS["text"],
            cursor="arrow",
            **kwargs
        )