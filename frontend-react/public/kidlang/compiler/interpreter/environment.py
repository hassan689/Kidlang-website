class KidlangRuntimeError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)
class Environment:
    def __init__(self, parent=None):
        self.values = {}
        self.parent = parent

    def define(self, name, value):
        # 'make' always creates the variable in the current scope
        # and may shadow an outer one of the same name
        self.values[name] = value

    def get(self, name):
        if name in self.values:
            return self.values[name]
        if self.parent is not None:
            return self.parent.get(name)
        raise KidlangRuntimeError(
            f"I don't know anything called '{name}'. Did you 'make {name}' first?"
        )
# checking if the variable actually exist ?
    def assign(self, name, value):
        if name in self.values:
            self.values[name] = value
            return
        if self.parent is not None:
            self.parent.assign(name, value)
            return
        raise KidlangRuntimeError(
            f"Can't change '{name}' because it was never made. "
            f"Use 'make {name} ...' first."
        )
