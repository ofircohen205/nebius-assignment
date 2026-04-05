from fastapi import Request, FastAPI
from fastapi.responses import JSONResponse
from app.api.schemas import ErrorResponse
from app.services.github.exceptions import GitHubFetcherError
from app.services.llm.exceptions import LLMClientError

async def github_fetcher_exception_handler(request: Request, exc: GitHubFetcherError):
    response = ErrorResponse(
        status="error",
        message=str(exc)
    )
    return JSONResponse(status_code=400, content=response.model_dump())

async def llm_client_exception_handler(request: Request, exc: LLMClientError):
    response = ErrorResponse(
        status="error",
        message=str(exc)
    )
    return JSONResponse(status_code=502, content=response.model_dump())

async def global_exception_handler(request: Request, exc: Exception):
    response = ErrorResponse(
        status="error",
        message=str(exc)
    )
    return JSONResponse(status_code=500, content=response.model_dump())

def setup_exception_handlers(app: FastAPI):
    app.add_exception_handler(GitHubFetcherError, github_fetcher_exception_handler)
    app.add_exception_handler(LLMClientError, llm_client_exception_handler)
    app.add_exception_handler(Exception, global_exception_handler)
