import httpx
import re
from typing import List, Dict, Any

from app.core.config import settings
from app.core.logger import logger
from .exceptions import GitHubFetcherError
from .constants import IGNORE_DIRS, IGNORE_EXTS, PRIORITY_FILES

BASE_URL = "https://api.github.com/repos"

class GithubFetcher:
    def __init__(self):
        self.logger = logger.bind(service="GithubFetcher")
        
    def _parse_github_url(self, url: str) -> tuple[str, str]:
        """Parse owner and repo from a GitHub URL."""
        match = re.search(r"github\.com/([^/]+)/([^/]+)", url)
        if not match:
            raise GitHubFetcherError("Invalid GitHub URL format.")
        
        owner = match.group(1)
        repo = match.group(2)
        repo = re.sub(r"\.git$", "", repo).rstrip("/")
        return owner, repo

    async def _fetch_repo_tree(self, owner: str, repo: str) -> List[Dict[str, Any]]:
        """Fetch the default branch tree recursively."""
        url = f"{BASE_URL}/{owner}/{repo}/git/trees/HEAD?recursive=1"
        self.logger.info("fetching_repo_tree", owner=owner, repo=repo, url=url)
        headers = {"Accept": "application/vnd.github.v3+json"}
        if settings.github_token:
            headers["Authorization"] = f"token {settings.github_token}"
            
        async with httpx.AsyncClient(timeout=10.0) as client:
            try:
                response = await client.get(url, headers=headers)
                if response.status_code == 404:
                    raise GitHubFetcherError(f"Repository '{owner}/{repo}' not found.")
                elif response.status_code in (401, 403):
                    raise GitHubFetcherError(f"Access denied to '{owner}/{repo}'. Check your GITHUB_TOKEN if this is a private repo.")
                elif response.status_code != 200:
                    raise GitHubFetcherError(f"GitHub API error: {response.status_code}")
                    
                data = response.json()
                return data.get("tree", [])
            except httpx.TimeoutException:
                raise GitHubFetcherError("GitHub API request timed out.")
            except httpx.RequestError as e:
                raise GitHubFetcherError(f"Network error while connecting to GitHub: {str(e)}")

    def _filter_and_prioritize_files(self, tree: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Filter out ignored files and prioritize important files."""
        valid_files = []
        
        for item in tree:
            if item["type"] != "blob":
                continue
                
            path = item["path"]
            parts = path.split("/")
            
            if any(part in IGNORE_DIRS for part in parts[:-1]):
                continue
                
            filename = parts[-1]
            ext = filename[filename.rfind("."):] if "." in filename else ""
            
            if ext in IGNORE_EXTS:
                continue
                
            priority = 0
            if filename in PRIORITY_FILES:
                priority = PRIORITY_FILES[filename]
            priority -= len(parts) 
            
            valid_files.append({"path": path, "priority": priority, "url": item["url"], "sha": item["sha"]})
            
        valid_files.sort(key=lambda x: x["priority"], reverse=True)
        return valid_files

    async def _fetch_file_contents(self, owner: str, repo: str, files: List[Dict[str, Any]], max_chars: int) -> str:
        """Fetch file contents until max_chars is reached."""
        headers = {"Accept": "application/vnd.github.v3.raw"}
        if settings.github_token:
            headers["Authorization"] = f"token {settings.github_token}"
            
        accumulated_content = []
        current_chars = 0
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            for f in files:
                file_url = f"{BASE_URL}/{owner}/{repo}/contents/{f['path']}"
                try:
                    response = await client.get(file_url, headers=headers)
                    if response.status_code == 200:
                        content = response.text
                        header = f"\n\n--- File: {f['path']} ---\n"
                        
                        if current_chars + len(header) + len(content) > max_chars:
                            remaining = max_chars - current_chars - len(header)
                            if remaining > 100:
                                content = content[:remaining] + "\n... (truncated)"
                                accumulated_content.append(header + content)
                            break
                            
                        accumulated_content.append(header + content)
                        current_chars += len(header) + len(content)
                    else:
                        self.logger.warning("failed_to_fetch_file", file=f['path'], status=response.status_code)
                except Exception as e:
                    self.logger.error("exception_fetching_file", file=f['path'], error=str(e))
                    continue
                    
        self.logger.info("finished_fetching_files", total_chars=current_chars, total_files=len(accumulated_content))
        return "".join(accumulated_content)

    async def get_repository_context(self, github_url: str) -> str:
        """Main entrypoint to get the repository context string for the LLM."""
        owner, repo = self._parse_github_url(github_url)
        tree = await self._fetch_repo_tree(owner, repo)
        if not tree:
            raise GitHubFetcherError(f"Repository '{owner}/{repo}' is empty or has no accessible files.")
        
        dirs = [item["path"] for item in tree if item["type"] == "tree"]
        top_level = [item["path"] for item in tree if "/" not in item["path"]]
        
        files = self._filter_and_prioritize_files(tree)
        contents = await self._fetch_file_contents(owner, repo, files, settings.max_repo_chars)
        
        context = (
            f"Repository: {owner}/{repo}\n\n"
            f"Top-level structure:\n" + "\n".join(f"- {p}" for p in top_level) + "\n\n"
            f"Selected File Contents:\n{contents}"
        )
        return context