class Company:

    def __init__(self, data):
        self.id = self._validate_id(data.get("id"))
        self.name = data.get("name") or ""

    @staticmethod
    def _validate_id(data):
        """Проверка ID"""
        try:
            if data is None:
                return 0
            else:
                return int(data)
        except ValueError:
            return 0

    def __str__(self):
        return f"Имя: {self.name}\n" f"ID:  {self.id}\n"

    def company_return(self):
        return self.id, self.name
