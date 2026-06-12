import time

def retry(func, retries=3, delay=2):
    """
    Reintenta funciones que fallen (red / DIAN / etc.)
    """
    for i in range(retries):
        try:
            return func()
        except Exception as e:
            print(f"⚠️ Intento {i+1} falló: {e}")
            time.sleep(delay)

    raise Exception("❌ Falló después de varios intentos")