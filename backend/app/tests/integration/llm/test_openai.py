import os

import pytest


@pytest.mark.skipif(
    os.getenv("RUN_OPENAI_INTEGRATION") != "1",
    reason="Set RUN_OPENAI_INTEGRATION=1 to make a paid OpenAI API request",
)
@pytest.mark.asyncio(loop_scope="session")
async def test_openai_response_and_token_usage():
    from src.llm.factory import get_llm

    response = await get_llm().ainvoke("Responda com uma saudação curta.")

    assert response.content
    usage = response.usage_metadata
    assert usage is not None, "The response did not include token usage metadata"
    assert usage["input_tokens"] > 0
    assert usage["output_tokens"] > 0
    assert usage["total_tokens"] > 0
    print(f"Consumo de tokens: {usage}")
