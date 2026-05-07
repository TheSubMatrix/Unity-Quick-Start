import importlib
from ReplacementData import ReplacementData
class FileConfigData:
    def __init__(self):
        self.path = ""
        self.replacements = {}
        self.configurator = None

    @staticmethod
    def create_from_config(data):
        file_config = FileConfigData()
        file_config.path = data["path"]
        file_config.replacements = [ReplacementData.create_from_config(r) for r in data["replacements"]]
        module = importlib.import_module(data["configurator"])
        file_config.configurator = getattr(module, data["configurator"])()
        return file_config