import asyncio
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_core.models import UserMessage

async def main():
    client = OpenAIChatCompletionClient(
        model="llama3.2:1b",
        base_url="http://localhost:11434/v1",
        api_key="ollama",
        model_info={
            "vision": False,
            "function_calling": True,
            "json_output": False,
            "family": "unknown",
            "structured_output": False,
        },
    )

    try:
        result = await client.create(
            [UserMessage(content="Reply only READY", source="user")]
        )
        print("AUTOGEN LLM TEST SUCCESS:", result.content)
    finally:
        await client.close()

asyncio.run(main())