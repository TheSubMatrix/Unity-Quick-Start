import importlib


class ReplacementData:
    def __init__(self):
        self.key = ""
        self.value = ""
        self.resolver = None

    @staticmethod
    def create_from_config(data):
        replacement = ReplacementData()
        replacement.key = data["key"]
        replacement.value = data["value"]
        if "resolver" not in data: return None
        module = importlib.import_module(data["resolver"])
        replacement.resolver = getattr(module, data["resolver"])()
        return replacement