import shutil
import requests
import json
import os
import subprocess
from pathlib import Path
from ConfigData import ConfigData

GITHUB_API_URL = "https://api.github.com"

def create_header(token):
    """Create a header for the GitHub API"""
    return {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2026-03-10"
    }


def create_repo(headers: dict, repo_data) -> None:
    response = requests.post(f"{GITHUB_API_URL}/user/repos", headers=headers, json=
    {
        "name": repo_data.name,
        "description": repo_data.description,
        "private": repo_data.private,
        "auto_init": True
    })
    response.raise_for_status()
    repo_data.github_response = response.json()


def invite_collaborators(headers: dict, collaborators, repo_data):
    """Invite collaborators to a GitHub repository using a given header and config"""
    for collaborator in collaborators:
        response = requests.put(
            f"{GITHUB_API_URL}/repos/{repo_data.github_response['owner']['login']}/{repo_data.name}/collaborators/{collaborator.username}",
            headers=headers,
            json=
            {
                "permission": collaborator.permission
            })
        response.raise_for_status()


def create_unity_project(unity_path, local_path):
    unity_exe = os.path.join(unity_path, "Unity.exe")
    # noinspection SpellCheckingInspection
    subprocess.run([unity_exe, "-batchmode", "-quit", "-createProject", local_path], check=True)
    templates = Path(__file__).parent / "Git Config"
    shutil.copytree(templates, local_path, dirs_exist_ok=True)


def push_to_github(repo_data):
    """Push the Unity project to GitHub using the given config and repo"""
    project_path = repo_data.local_path
    remote_url = repo_data.github_response["html_url"]
    subprocess.run(["git", "init"], cwd=project_path, check=True)
    subprocess.run(["git", "lfs", "install"], cwd=project_path, check=True)
    subprocess.run(["git", "checkout", "-b", "main"], cwd=project_path, check=True)
    subprocess.run(["git", "remote", "add", "origin", remote_url], cwd=project_path, check=True)
    subprocess.run(["git", "pull", "origin", "main", "--allow-unrelated-histories"], cwd=project_path, check=True)
    subprocess.run(["git", "add", "."], cwd=project_path, check=True)
    subprocess.run(["git", "commit", "-m", "Created Initial Unity Project"], cwd=project_path, check=True)
    subprocess.run(["git", "push", "-u", "origin", "main"], cwd=project_path, check=True)


def execute_creation():
    """Execute the creation process"""
    token = os.environ.get("GITHUB_TOKEN")
    if not token: raise ValueError("GITHUB_TOKEN is not set")
    auth_headers = create_header(token)
    with open("config.json") as f: config = ConfigData.create_from_config(json.load(f))
    create_repo(auth_headers, config.working_repo)
    create_unity_project(config.unity_path, config.working_repo.local_path)
    push_to_github(config.working_repo)
    invite_collaborators(auth_headers, config.collaborators, config.working_repo)


if __name__ == "__main__":
    execute_creation()
