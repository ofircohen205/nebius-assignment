import json
import os
from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings
from app.core.logger import logger
from .exceptions import LLMClientError

class LlmService:
    def __init__(self):
        self.logger = logger.bind(service="LlmService")
        prompt_path = os.path.join(os.path.dirname(__file__), "prompt.md")
        with open(prompt_path, "r", encoding="utf-8") as f:
            self.system_prompt = f.read()
        
        self.client = self._get_client()

    def _get_client(self) -> AsyncOpenAI:
        if not settings.nebius_api_key:
            self.logger.error("missing_api_key")
            raise LLMClientError("Nebius API key is not configured.")

        return AsyncOpenAI(
            base_url=settings.nebius_base_url,
            api_key=settings.nebius_api_key,
            timeout=60.0
        )

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def generate_summary(self, repo_context: str) -> dict:
        """
        Calls the Nebius LLM to generate a structured summary of the repository.
        Retries up to 3 times with exponential backoff on failure.
        """
        self.logger.info("starting_llm_generation", model=settings.model_name, context_length=len(repo_context))

        try:
            response = await self.client.chat.completions.create(
                model=settings.model_name,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": f"Analyze this repository:\n\n{repo_context}"}
                ],
                response_format={"type": "json_object"},
                temperature=0.2,
            )
            
            content = response.choices[0].message.content
            if not content:
                self.logger.error("empty_llm_response")
                raise LLMClientError("LLM returned empty response")
                
            self.logger.info("successful_llm_generation", finish_reason=response.choices[0].finish_reason)
            return json.loads(content)
            
        except Exception as e:
            self.logger.exception("llm_generation_failed", error=str(e))
            raise LLMClientError(f"Failed to generate summary: {str(e)}")