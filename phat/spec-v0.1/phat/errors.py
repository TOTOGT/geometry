class PhatError(Exception):
    """Rejection with a stable machine-readable code."""
    def __init__(self, code, msg, line=None):
        self.code, self.msg, self.line = code, msg, line
        super().__init__(msg)
    def __str__(self): return f"{self.code}: {self.msg}" + (f" (line {self.line})" if self.line else "")
