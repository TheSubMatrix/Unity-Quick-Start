class CollaboratorData:
    name = ""
    username = ""
    email = ""
    permission = ""
    @staticmethod
    def create_from_config(data):
        collaborator = CollaboratorData()
        collaborator.name = data["name"]
        collaborator.username = data["username"]
        collaborator.email = data["email"]
        collaborator.permission = data["permission"]
        return collaborator