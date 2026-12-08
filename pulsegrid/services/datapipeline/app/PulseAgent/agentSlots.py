"""
This module is used to generate the slots for the llm clients that we will be having for the summarization agent
"""
from dataclasses import dataclass, field
from google import genai
from typing import Any, TypeVar
import asyncio
from pydantic import BaseModel, Field

from google.genai import types

ResponseModel = TypeVar("ResponseModel", bound=BaseModel)
MAX_TRANSIENT_RETRY_DELAY_S = 120

class QuotaExceededError(Exception):
    """Raised when Gemini quota/rate-limit is hit so caller can fall back to LexRank."""


@dataclass
class GeminiSummarizerSlots:
    """
        Is used to generate the slots of gemini llm clients for our summarizer to workk
    """

    slot_id: int
    client: genai.Client
    model: str
    min_interval: float
    max_retries: int
    max_transient_retry_delay_s: float = MAX_TRANSIENT_RETRY_DELAY_S
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    next_allowed_at: float = 0.0
    quota_exhausted: bool = False

    async def pace(self, extra_wait: float = 0.0) -> None:
        # Used to handle the time delay between calls so rate limits aren't hit
        async with self.lock:
            loop = asyncio.get_running_loop()
            now = loop.time()
            if extra_wait > 0:
                self.next_allowed_at = max(self.next_allowed_at, now + extra_wait)
            if now < self.next_allowed_at:
                await asyncio.sleep(self.next_allowed_at - now)
                now = asyncio.get_running_loop().time()
            self.next_allowed_at = now + self.min_interval

    def _generate_structured_response(
            self,
            system_instruction: str,
            user_prompt: str,
            response_schema: type[ResponseModel], #says that it will be a type of responce model , we can use any responce model based on the baseModel of the pydantic
        ) -> ResponseModel:
            response = self.client.models.generate_content(
                model=self.model,
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.2,
                    response_mime_type="application/json",
                    response_schema=response_schema,
                ),
            )
            if response.parsed is None:
                raise ValueError("Gemini returned no structured result.")
            return response_schema.model_validate(response.parsed)


    async def start_with_guardrails(
        self,
        system_instruction: str,
        user_prompt: str,
        response_schema: type[ResponseModel],
        collection_id: Any,
        batch_id: str,
    ) -> ResponseModel | None:
         if self.quota_exhausted:
              raise QuotaExceededError(f"Slot {self.slot_id} quota already exhausted.")

         for i in range(self.max_retries + 1):
              if self.quota_exhausted:
                    raise QuotaExceededError(f"Slot {self.slot_id} quota already exhausted.")
              await self.pace()
              
              


