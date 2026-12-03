import os

from groq import AsyncGroq

DEFAULT_MODEL = "openai/gpt-oss-20b"


async def search(query: str) -> str:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY is not set in .env")

    async with AsyncGroq(api_key=api_key, timeout=60) as client:
        response = await client.chat.completions.create(
            model=os.getenv("GROQ_SEARCH_MODEL") or DEFAULT_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "Search the web. Give a short list of relevant "
                    "results, each with a title, summary and source URL.",
                },
                {"role": "user", "content": query},
            ],
            tools=[{"type": "browser_search"}],
            tool_choice="required",
            reasoning_effort="low",
            max_completion_tokens=2048,
        )

    answer = response.choices[0].message.content
    if not answer:
        raise ValueError("Search returned an empty answer")
    return answer