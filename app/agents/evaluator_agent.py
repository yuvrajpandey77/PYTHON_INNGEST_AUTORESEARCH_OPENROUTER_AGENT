import json
from typing import Any

from app.config.settings import settings
from app.services.openrouter import client


class EvaluatorAgent:

    async def evaluate(self, topic: str, report: str) -> dict[str, Any]:
        messages = [
            {
                "role": "system",
                "content": (
                    "You are a strict research evaluator. "
                    "Score the report from 1 to 10 based on clarity, depth, structure, and usefulness. "
                    "Return only valid JSON."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Topic: {topic}\n\n"
                    f"Report:\n{report}\n\n"
                    "Return JSON with exactly these keys:\n"
                    '{ "score": 1, "strengths": ["..."], "weaknesses": ["..."], "next_direction": "..."}'

                ),
            },
        ]

        response = await client.chat.completions.create(
            model=settings.openrouter_model,
            messages=messages,
            temperature=0.4
        )

        raw = (response.choices[0].message.content or "").strip()

        try:
            parsed = json.loads(raw)
            if not isinstance(parsed, dict):
                raise ValueError("Evalutor response was not a JSON object")
            return parsed
        except Exception:
            return {
                "score": 4,
                "strengths": [],
                "weaknesses": ["Evaluator did not return valid JSON"],
                "next_direction": "Improve structure, and concrete findings, and be more specific.",
            }