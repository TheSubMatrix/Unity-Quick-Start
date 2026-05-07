from CollaboratorData import CollaboratorData
from RepositoryData import RepositoryData
from FileConfigData import FileConfigData
class ConfigData:
    def __init__(self):
        self.working_repo = None
        self.documentation_repo = None
        self.collaborators = []
        self.unity_path = ""
        self.files_to_configure = []

    @staticmethod
    def create_from_config(data):
        config = ConfigData()
        config.working_repo = RepositoryData.create_from_config(data["working_repo"])
        config.documentation_repo = RepositoryData.create_from_config(data["documentation_repo"])
        config.collaborators = [CollaboratorData.create_from_config(c) for c in data["collaborators"]]
        config.unity_path = data["unity_path"]
        config.files_to_configure = [FileConfigData.create_from_config(r) for r in data["files_to_configure"]]
        return config