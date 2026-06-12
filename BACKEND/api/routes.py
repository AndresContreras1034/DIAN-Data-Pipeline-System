from fastapi import APIRouter
import threading

from processor.run_processing import main as run_pipeline
from state.runtime_state import state

router = APIRouter()


# =========================
# ▶️ INICIAR PROCESO
# =========================
@router.post("/start")
def start_process():

    if state["running"]:
        return {"status": "already_running"}

    def task():
        state["running"] = True
        state["processed"] = 0
        state["message"] = "Procesando..."

        try:
            run_pipeline(state)
            state["message"] = "Finalizado"
        except Exception as e:
            state["message"] = str(e)
        finally:
            state["running"] = False

    threading.Thread(target=task).start()

    return {"status": "started"}


# =========================
# 📊 ESTADO
# =========================
@router.get("/status")
def get_status():
    return state