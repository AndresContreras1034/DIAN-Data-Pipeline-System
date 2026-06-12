import tkinter as tk
import threading

from ui.styles import COLORS, FONTS
from ui.components.cookie_input import CookieInput
from ui.components.buttons import PrimaryButton, SecondaryButton
from ui.components.log_panel import LogPanel
from ui.components.progress_bar import ProgressBar

# 🔥 BACKEND REAL (PIPELINE COMPLETO)
from BACKEND.run_pipeline import run as run_pipeline


class MainView(tk.Frame):
    def __init__(self, master, **kwargs):
        super().__init__(master, bg=COLORS["background"], **kwargs)

        # =========================
        # ESTADO COMPARTIDO
        # =========================
        self.state = {
            "running": False,
            "processed": 0,
            "total": 0,
            "message": ""
        }

        # =========================
        # HEADER
        # =========================
        header = tk.Frame(self, bg=COLORS["background"])
        header.pack(fill="x", pady=(10, 5))

        tk.Label(
            header,
            text="Automatizador DIAN",
            bg=COLORS["background"],
            fg=COLORS["dark"],
            font=FONTS["title"]
        ).pack()

        tk.Label(
            header,
            text="Descarga y procesamiento automático de facturas",
            bg=COLORS["background"],
            fg=COLORS["medium"],
            font=FONTS["small"]
        ).pack()

        # =========================
        # COOKIES (solo visual)
        # =========================
        self.cookie_input = CookieInput(self)
        self.cookie_input.pack(fill="x", padx=24, pady=12)

        # =========================
        # BOTONES
        # =========================
        actions = tk.Frame(self, bg=COLORS["background"])
        actions.pack(pady=8)

        self.btn_iniciar = SecondaryButton(
            actions,
            text="Iniciar",
            command=self.iniciar
        )
        self.btn_iniciar.grid(row=0, column=0, padx=6)

        self.btn_descargar = PrimaryButton(
            actions,
            text="Descargar",
            command=self.descargar
        )
        self.btn_descargar.grid(row=0, column=1, padx=6)

        self.btn_procesar = SecondaryButton(
            actions,
            text="Procesar",
            command=self.procesar
        )
        self.btn_procesar.grid(row=0, column=2, padx=6)

        self._set_processing_state(False)

        # =========================
        # PROGRESS
        # =========================
        self.progress = ProgressBar(self)
        self.progress.pack(fill="x", padx=24, pady=12)

        # =========================
        # LOGS
        # =========================
        self.logs = LogPanel(self)
        self.logs.pack(fill="both", expand=True, padx=24, pady=(0, 16))

    # =========================
    # UI STATE
    # =========================
    def _set_processing_state(self, processing: bool):
        state = "disabled" if processing else "normal"
        self.btn_descargar.config(state=state)
        self.btn_procesar.config(state=state)
        self.btn_iniciar.config(state=state)

    # =========================
    # INICIO
    # =========================
    def iniciar(self):
        self.logs.system("Sistema listo")
        self.progress.reset()

    # =========================
    # 🔥 DESCARGA REAL (PIPELINE)
    # =========================
    def descargar(self):
        self.logs.system("🚀 Ejecutando pipeline DIAN (modo real)")

        self._set_processing_state(True)

        self.progress.start_indeterminate("Ejecutando pipeline...")

        thread = threading.Thread(target=self._run_download, daemon=True)
        thread.start()

    def _run_download(self):
        try:
            run_pipeline()  # 🔥 AQUÍ se ejecuta TODO (API + DOWNLOAD + PROCESS)

            self.logs.success("Pipeline completado correctamente")

        except Exception as e:
            self.logs.error(str(e))

        finally:
            self.after(0, lambda: self._set_processing_state(False))
            self.after(0, self.progress.stop_indeterminate)

    # =========================
    # PROCESAMIENTO (SI QUIERES SOLO ESTA PARTE)
    # =========================
    def procesar(self):
        self.logs.system("Procesamiento separado iniciado")

        self.progress.set_progress(0)
        self.progress.set_status("Procesando...")

        self._set_processing_state(True)

        self.state["running"] = True

        thread = threading.Thread(target=self._run_processing, daemon=True)
        thread.start()

        self._update_progress()

    def _run_processing(self):
        try:
            from BACKEND.processor.run_processing import main as process_main
            process_main(self.state)

            self.logs.success("Procesamiento completado")

        except Exception as e:
            self.logs.error(str(e))

        finally:
            self.state["running"] = False

    # =========================
    # PROGRESO UI
    # =========================
    def _update_progress(self):
        if not self.state["running"]:
            self.progress.set_progress(100)
            self.progress.set_status("Finalizado")
            self._set_processing_state(False)
            return

        processed = self.state.get("processed", 0)
        total = self.state.get("total", 1)

        percent = int((processed / total) * 100) if total else 0

        self.progress.set_progress(percent)
        self.progress.set_status(f"Procesados {processed}/{total}")

        self.after(300, self._update_progress)