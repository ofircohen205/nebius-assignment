from .schemas import SummarizeRequest, SummarizeResponse, ErrorResponse
from fastapi import APIRouter
from app.services.github.service import GithubFetcher
from app.services.llm.service import LlmService
from app.core.deps import GithubFetcherDep, LlmServiceDep
from app.core.logger import logger

router = APIRouter()

@router.post(
    "/summarize",
    summary="Generate Repository Summary",
    description=(
        "Accepts a GitHub repository URL, fetches prioritized files, "
        "and generates a comprehensive summary using the Nebius LLM.\n\n"
        "- **200 OK**: Successfully fetched and summarized the repository.\n"
        "- **400 Bad Request**: The GitHub URL is invalid, or the repository was inaccessible (e.g., private or missing).\n"
        "- **500 Internal Server Error**: Communication with the LLM failed, or an unexpected server error occurred."
    ),
    response_model=SummarizeResponse,
    responses={
        200: {
            "description": "Successfully summarized the repository.",
            "model": SummarizeResponse,
        },
        400: {
            "description": "Client error preventing GitHub fetch (invalid URL, not found, or no access).",
            "model": ErrorResponse,
        },
        500: {
            "description": "Server error during LLM generation or an unexpected failure.",
            "model": ErrorResponse,
        },
    },
)
async def summarize_repo(
    request: SummarizeRequest,
    github_fetcher: GithubFetcher = GithubFetcherDep,
    llm_service: LlmService = LlmServiceDep
) -> SummarizeResponse:
    request_logger = logger.bind(endpoint="/summarize", target_repository=request.github_url)
    request_logger.info("received_summarization_request")
    
    # 1. Fetch relevant files from GitHub
    repo_context = await github_fetcher.get_repository_context(request.github_url)
    
    # 2. Ask Nebius LLM to summarize
    summary_result = await llm_service.generate_summary(repo_context)
    
    request_logger.info("successfully_completed_summarization")
    # 3. Return the exact JSON structure
    return SummarizeResponse(**summary_result)