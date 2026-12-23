from .processor import SecProcessor

class SecMain:
    def __init__(self, database, wrapping_key):
        self._processor = SecProcessor(database, wrapping_key)

    def encrypt(self, context: str, data: bytes):
        return self._processor.execute("encrypt", context=context, data=data)

    def decrypt(self, context: str, data: bytes):
        return self._processor.execute("decrypt", context=context, data=data)

    def check(self):
        self._processor.execute("check")
