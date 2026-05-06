from CollaboratorData import CollaboratorData
class ConfigData:
    def __init__(self):
        self.repo_name = ""
        self.repo_description = ""
        self.private = False
        self.collaborators = []
        self.unity_path = ""
        self.unity_project_path = ""

    @staticmethod
    def create_from_config(data):
        config = ConfigData()
        config.repo_name = data["repo_name"].replace(" ", "-")
        config.repo_description = data["repo_description"]
        config.private = data["private"]
        config.collaborators = [CollaboratorData.create_from_config(c) for c in data["collaborators"]]
        config.unity_path = data["unity_path"]
        config.unity_project_path = data["unity_project_path"]
        return config