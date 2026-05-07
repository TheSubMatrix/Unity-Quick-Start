import shutil
import requests
import json
import os
import subprocess
from base64 import b64encode
from nacl import encoding, public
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
    """Create a GitHub repository using a given header and repo data"""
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
    """Invite collaborators to a GitHub repository using a given header, repo data, and collaborator data"""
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
    """Create a Unity project at a given path using a Unity executable at a given path"""
    unity_exe = os.path.join(unity_path, "Unity.exe")
    # noinspection SpellCheckingInspection
    subprocess.run([unity_exe, "-batchmode", "-quit", "-createProject", local_path], check=True)
    templates = Path(__file__).parent / "Git Config"
    shutil.copytree(templates, local_path, dirs_exist_ok=True)


def configure_files(repo_data, files_to_configure, config):
    """Configure files in a repository using given repo data, file config data, and config data"""
    for file_config in files_to_configure:
        file_path = os.path.join(repo_data.local_path, file_config.path)
        replacements = {r.key: r.resolver.resolve(r.value, config) for r in file_config.replacements}
        with open(file_path, 'r') as f: content = f.read()
        with open(file_path, 'w') as f: f.write(file_config.configurator.configure(content, replacements))


def encrypt_secret(public_key_value: str, secret_value: str) -> str:
    """Encrypt a secret using a given public key and secret value"""
    public_key = public.PublicKey(public_key_value.encode("utf-8"), encoding.Base64Encoder)
    sealed_box = public.SealedBox(public_key)
    encrypted = sealed_box.encrypt(secret_value.encode("utf-8"))
    return b64encode(encrypted).decode("utf-8")

def create_repo_secret(headers: dict, repo_data, secret_name: str, secret_value: str):
    """Create a secret in a GitHub repository using a given header, repo data, secret name, and secret value"""
    owner = repo_data.github_response["owner"]["login"]
    repo = repo_data.name
    response = requests.get(f"{GITHUB_API_URL}/repos/{owner}/{repo}/actions/secrets/public-key", headers=headers)
    response.raise_for_status()
    key_data = response.json()
    encrypted = encrypt_secret(key_data["key"], secret_value)
    response = requests.put(
    f"{GITHUB_API_URL}/repos/{owner}/{repo}/actions/secrets/{secret_name}",
        headers=headers,
        json=
        {
            "encrypted_value": encrypted,
            "key_id": key_data["key_id"]
        })
    response.raise_for_status()


def enable_github_pages(headers: dict, repo_data) -> None:
    """Enable GitHub Pages on a repository"""
    owner = repo_data.github_response["owner"]["login"]
    response = requests.post(
        f"{GITHUB_API_URL}/repos/{owner}/{repo_data.name}/pages",
        headers=headers,
        json={
            "build_type": "legacy",
            "source": {
                "branch": "main",
                "path": "/"
            }
        })
    response.raise_for_status()


def push_to_github(repo_data, commit_message):
    """Push the repo at the given path to GitHub using the repo data and a commit message"""
    project_path = repo_data.local_path
    remote_url = repo_data.github_response["html_url"]
    subprocess.run(["git", "init"], cwd=project_path, check=True)
    subprocess.run(["git", "lfs", "install"], cwd=project_path, check=True)
    subprocess.run(["git", "checkout", "-b", "main"], cwd=project_path, check=True)
    subprocess.run(["git", "remote", "add", "origin", remote_url], cwd=project_path, check=True)
    subprocess.run(["git", "pull", "origin", "main", "--allow-unrelated-histories"], cwd=project_path, check=True)
    subprocess.run(["git", "add", "."], cwd=project_path, check=True)
    subprocess.run(["git", "commit", "-m", commit_message], cwd=project_path, check=True)
    subprocess.run(["git", "push", "-u", "origin", "main"], cwd=project_path, check=True)


def execute_creation():
    """Execute the creation process"""
    token = os.environ.get("GITHUB_TOKEN")
    if not token: raise ValueError("GITHUB_TOKEN is not set")
    auth_headers = create_header(token)
    with open("config.json") as f: config = ConfigData.create_from_config(json.load(f))
    create_repo(auth_headers, config.working_repo)
    create_repo_secret(auth_headers, config.working_repo, "DOCS_DEPLOY_TOKEN", token)
    create_repo(auth_headers, config.documentation_repo)
    enable_github_pages(auth_headers, config.documentation_repo)
    create_unity_project(config.unity_path, config.working_repo.local_path)
    configure_files(config.working_repo, config.files_to_configure, config)
    push_to_github(config.working_repo, "Created Unity project")
    invite_collaborators(auth_headers, config.collaborators, config.working_repo)


if __name__ == "__main__":
    execute_creation()
