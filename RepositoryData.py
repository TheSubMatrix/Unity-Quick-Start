class RepositoryData:
    def __init__(self):
        self.name = ""
        self.description = ""
        self.private = False
        self.github_response = None
        self.local_path = ""

    @staticmethod
    def create_from_config(data):
        repo = RepositoryData()
        repo.name = data["name"]
        repo.description = data["description"]
        repo.private = data["private"]
        repo.local_path = data["local_path"]
        return repo