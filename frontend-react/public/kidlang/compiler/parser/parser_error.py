class ParseError(Exception):
    def __init__(self, token, message: str):
        self.token = token
        self.message = message
        super().__init__(message)
