#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import json
from datetime import datetime
from github import Github, GithubException

CONFIG_FILE = ".github_config.json"

def ensure_gitignore():
    gitignore_path = ".gitignore"
    ignore_items = [CONFIG_FILE, "*.pyc", "__pycache__/", ".DS_Store"]
    
    existing_content = ""
    if os.path.exists(gitignore_path):
        with open(gitignore_path, 'r', encoding='utf-8') as f:
            existing_content = f.read()
    
    needs_update = False
    for item in ignore_items:
        if item not in existing_content:
            existing_content += f"\n{item}"
            needs_update = True
    
    if needs_update:
        with open(gitignore_path, 'w', encoding='utf-8') as f:
            f.write(existing_content.strip() + "\n")

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_config(config):
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2)
    ensure_gitignore()

def setup_token():
    print("=" * 60)
    print("GitHub Token Setup")
    print("=" * 60)
    print("\nGet token from: https://github.com/settings/tokens")
    print("Use 'Tokens (classic)' and select scope: repo")
    print("-" * 60)
    
    token = input("\nPaste token: ").strip()
    
    if not token:
        print("Error: Token is empty")
        sys.exit(1)
    
    config = load_config()
    config['github_token'] = token
    save_config(config)
    
    print("Token saved successfully")
    return token

def get_github_client():
    config = load_config()
    
    if 'github_token' not in config:
        token = setup_token()
    else:
        token = config['github_token']
    
    try:
        g = Github(token)
        user = g.get_user()
        return g, user
    except GithubException:
        print("Token error - please re-enter")
        if os.path.exists(CONFIG_FILE):
            os.remove(CONFIG_FILE)
        return get_github_client()

def create_repository():
    print("\n" + "=" * 60)
    print("Create New Repository")
    print("=" * 60)
    
    g, user = get_github_client()
    
    repo_name = input("\nRepository name: ").strip()
    if not repo_name:
        print("Error: Name cannot be empty")
        return
    
    description = input("Description (optional): ").strip() or f"Flutter project: {repo_name}"
    private = input("Private? (y/n): ").strip().lower() == 'y'
    
    try:
        repo = user.create_repo(
            name=repo_name,
            description=description,
            private=private,
            auto_init=False
        )
        
        config = load_config()
        config['current_repo'] = {
            'name': repo_name,
            'full_name': repo.full_name,
            'url': repo.html_url
        }
        save_config(config)
        
        print(f"\nRepository created: {repo.html_url}")
        
        setup_local_git(repo)
        
    except GithubException as e:
        print(f"Error: {e}")

def setup_local_git(repo):
    print("\nSetting up Git...")
    
    ensure_gitignore()
    
    if os.path.exists(".git"):
        os.system("git remote remove origin 2>nul")
    else:
        os.system("git init")
    
    os.system(f"git remote add origin {repo.clone_url}")
    os.system("git branch -M main")
    
    print("Git configured successfully")

def clean_git_history():
    print("\nCleaning Git history...")
    
    if os.name == 'nt':
        os.system("rd /s /q .git 2>nul")
    else:
        os.system("rm -rf .git 2>/dev/null")
    
    os.system("git init")
    
    if os.path.exists(CONFIG_FILE):
        os.remove(CONFIG_FILE)
    
    if os.path.exists("GITHUB-AHMED_HUSSEIN"):
        if os.name == 'nt':
            os.system("rd /s /q GITHUB-AHMED_HUSSEIN")
        else:
            os.system("rm -rf GITHUB-AHMED_HUSSEIN")
    
    ensure_gitignore()

def commit_and_push():
    print("\n" + "=" * 60)
    print("Commit & Push")
    print("=" * 60)
    
    config = load_config()
    
    if 'current_repo' not in config:
        print("Error: No repository linked")
        print("Use option [1] to create or [2] to link repository")
        return
    
    ensure_gitignore()
    
    commit_message = input("\nCommit message: ").strip()
    if not commit_message:
        commit_message = f"Update {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    
    print("\nProcessing...")
    os.system("git add . 2>nul")
    
    result = os.system(f'git commit -m "{commit_message}" 2>nul')
    
    if result != 0:
        print("No changes to commit")
        return
    
    push_result = os.system("git push -u origin main 2>nul")
    
    if push_result == 0:
        print(f"\nSuccess! {config['current_repo']['url']}")
    else:
        print("\nPush blocked - likely token in history")
        print("Cleaning and retrying...")
        
        clean_git_history()
        
        config = load_config()
        if 'current_repo' in config:
            repo_url = config['current_repo']['url'] + '.git'
            os.system(f"git remote add origin {repo_url}")
            os.system("git branch -M main")
            os.system("git add .")
            os.system(f'git commit -m "{commit_message}"')
            
            force_result = os.system("git push -u origin main --force")
            
            if force_result == 0:
                print(f"\nSuccess after cleanup! {config['current_repo']['url']}")
            else:
                print("Error: Push failed - check connection")

def quick_commit():
    config = load_config()
    
    if 'current_repo' not in config:
        print("Error: No repository linked")
        return
    
    ensure_gitignore()
    
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
    commit_message = f"Update {timestamp}"
    
    print(f"\nQuick commit: {commit_message}")
    
    os.system("git add . 2>nul")
    result = os.system(f'git commit -m "{commit_message}" 2>nul')
    
    if result != 0:
        print("No changes to commit")
        return
    
    push_result = os.system("git push 2>nul")
    
    if push_result == 0:
        print(f"Success! {config['current_repo']['url']}")
    else:
        print("Push failed - use option [3] for detailed handling")

def link_existing_repo():
    print("\n" + "=" * 60)
    print("Link Existing Repository")
    print("=" * 60)
    
    g, user = get_github_client()
    
    print("\nYour repositories:")
    repos = list(user.get_repos())
    
    for i, repo in enumerate(repos[:20], 1):
        privacy = "Private" if repo.private else "Public"
        print(f"[{i}] {repo.name} ({privacy})")
    
    choice = input("\nChoose number or enter name: ").strip()
    
    try:
        if choice.isdigit() and 1 <= int(choice) <= len(repos):
            selected_repo = repos[int(choice) - 1]
        else:
            selected_repo = user.get_repo(choice)
        
        config = load_config()
        config['current_repo'] = {
            'name': selected_repo.name,
            'full_name': selected_repo.full_name,
            'url': selected_repo.html_url
        }
        save_config(config)
        
        ensure_gitignore()
        
        if not os.path.exists(".git"):
            os.system("git init")
        
        os.system("git remote remove origin 2>nul")
        os.system(f"git remote add origin {selected_repo.clone_url}")
        os.system("git branch -M main")
        
        print(f"\nLinked successfully: {selected_repo.html_url}")
        
    except Exception as e:
        print(f"Error: {e}")

def view_repo_info():
    config = load_config()
    
    if 'current_repo' not in config:
        print("Error: No repository linked")
        return
    
    g, user = get_github_client()
    
    try:
        repo = g.get_repo(config['current_repo']['full_name'])
        
        print("\n" + "=" * 60)
        print(f"Repository: {repo.name}")
        print("=" * 60)
        print(f"URL: {repo.html_url}")
        print(f"Description: {repo.description}")
        print(f"Private: {'Yes' if repo.private else 'No'}")
        print(f"Stars: {repo.stargazers_count}")
        print(f"Size: {repo.size} KB")
        print(f"Created: {repo.created_at.strftime('%Y-%m-%d')}")
        print(f"Updated: {repo.updated_at.strftime('%Y-%m-%d %H:%M')}")
        
    except Exception as e:
        print(f"Error: {e}")

def main_menu():
    ensure_gitignore()
    
    while True:
        print("\n" + "=" * 60)
        print("GitHub Manager")
        print("=" * 60)
        
        config = load_config()
        if 'current_repo' in config:
            print(f"Current: {config['current_repo']['name']}")
        else:
            print("No repository linked")
        
        print("\n" + "-" * 60)
        print("[1] Create new repository")
        print("[2] Link existing repository")
        print("[3] Commit & Push")
        print("[4] Quick commit")
        print("[5] Repository info")
        print("[6] Change token")
        print("[0] Exit")
        print("-" * 60)
        
        choice = input("\nChoice: ").strip()
        
        if choice == '1':
            create_repository()
        elif choice == '2':
            link_existing_repo()
        elif choice == '3':
            commit_and_push()
        elif choice == '4':
            quick_commit()
        elif choice == '5':
            view_repo_info()
        elif choice == '6':
            setup_token()
        elif choice == '0':
            print("\nGoodbye")
            break
        else:
            print("Invalid choice")

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("GitHub Manager for Flutter")
    print("=" * 60)
    
    try:
        import github
    except ImportError:
        print("\nInstalling PyGithub...")
        os.system(f"{sys.executable} -m pip install PyGithub -q")
        print("Installed")
    
    main_menu()
