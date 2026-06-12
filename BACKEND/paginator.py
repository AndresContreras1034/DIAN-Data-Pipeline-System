class Paginator:
    def __init__(self, page_size=10):
        self.page_size = page_size
        self.start = 0
        self.page = 1
        self.has_more = True

        self.total_received = 0
        self.records_total = None

    def update_from_response(self, data, last_count):
        """
        data = respuesta DIAN
        last_count = len(data["data"])
        """

        if not isinstance(data, dict):
            self.has_more = False
            return

        # =========================
        # 🔥 CAPTURAR TOTAL REAL
        # =========================
        if self.records_total is None:
            self.records_total = data.get("recordsTotal", 0)

        # =========================
        # ❌ SI NO HAY DATA → STOP
        # =========================
        if last_count == 0:
            self.has_more = False
            return

        self.total_received += last_count

        # =========================
        # 🔥 CONDICIÓN REAL DIAN
        # =========================
        if (
            self.records_total is not None and
            self.total_received >= self.records_total
        ):
            self.has_more = False
            return

        # =========================
        # ➡️ SIGUIENTE PÁGINA
        # =========================
        self.start += self.page_size
        self.page += 1

    def reset(self):
        self.start = 0
        self.page = 1
        self.has_more = True
        self.total_received = 0
        self.records_total = None

    def stop(self):
        self.has_more = False