from app.config.settings import settings
from app.services.openrouter import client

class ResearchAgent:

    async def draft(self, topic: str, objective: str, feedback: str | None = None) -> str:
        messages = [
            {
                "role":"system",
                "content": (
                    "You are an autonomous research agent. "
                    "write crisp markdown with headings, buillets, and practical insight."
                    "Do not hallucinate sources. "
                    "If something is uncertain, say so."

                ),
            },
            {
                "role":"user",
                "content":(
                    f"Topic: {topic}\n"
                    f"Objective: {objective}\n"
                    f"Previous feedback: {feedback or 'none'}\n\n"
                    "Write a research brief with these sections:\n"
                    "1. Summary\n"
                    "2. Current landscape\n"
                    "3. Key opprtunities\n"
                    "4. Risks / unknown\n"
                    "5. Next actions\n"
                ),
            },
        ]

        response = await client.chat.completions.create(
            model=settings.openrouter_model,
            messages=messages,
            temperature=0.4,
        )

        return response.choices[0].message.content or ""