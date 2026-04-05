from app.services.github.service import GithubFetcher
from app.services.llm.service import LlmService
from fastapi import Depends

def get_github_fetcher() -> GithubFetcher:
    return GithubFetcher()

def get_llm_service() -> LlmService:
    return LlmService()


GithubFetcherDep = Depends(get_github_fetcher)
LlmServiceDep = Depends(get_llm_service)