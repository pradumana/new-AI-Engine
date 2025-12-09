from openai import OpenAI
from fastapi import HTTPException
from app.config import settings

client = OpenAI(api_key=settings.OPENAI_API_KEY)

class LLMService:
    @staticmethod
    def call_llm(prompt: str, max_tokens: int = 2000) -> str:
        """
        Call OpenAI's LLM with the given prompt.
        Returns the raw text response.
        """
        try:
            response = client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert technical interviewer and evaluator. Always respond with valid JSON only, no additional text."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=max_tokens
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"LLM API error: {str(e)}")
