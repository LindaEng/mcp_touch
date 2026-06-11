import os
import base64
import anthropic
from dotenv import load_dotenv
from mcp_server.tools import TOOL_DEFINITIONS, TOOL_IMPLEMENTATIONS

load_dotenv()

API_KEY = os.getenv("ANTHROPIC_API_KEY")
MODEL = "claude-sonnet-4-20250514"
MAX_TOOL_ROUNDS = 5
MAX_TOKENS = 2048

SYSTEM_PROMPT = (
    "You are a TouchDesigner expert assistant. "
    "The user will share screenshots of their node network and ask questions. "
    "Be specific, practical, and reference what you actually see in the screenshot. "
    "Keep answers concise and actionable."
)

if not API_KEY:
    raise ValueError(
        "ANTHROPIC_API_KEY not found in .env file. "
        "Copy .env.example to .env and add your key."
    )

client = anthropic.Anthropic(api_key=API_KEY)


def ask_agent(
    screenshot_bytes: bytes, question: str, history: list[dict[str, str]]
) -> tuple[str, int, int]:
    image_data = base64.standard_b64encode(screenshot_bytes).decode("utf-8")

    messages = list(history)
    messages.append(
        {
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/png",
                        "data": image_data,
                    },
                },
                {"type": "text", "text": question},
            ],
        }
    )

    total_input_tokens = 0
    total_output_tokens = 0

    for _ in range(MAX_TOOL_ROUNDS + 1):
        response = client.messages.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            system=SYSTEM_PROMPT,
            messages=messages,
            tools=TOOL_DEFINITIONS,
        )

        total_input_tokens += response.usage.input_tokens
        total_output_tokens += response.usage.output_tokens

        if response.stop_reason == "end_turn":
            text_parts = [
                block.text for block in response.content if block.type == "text"
            ]
            text = "\n".join(text_parts) if text_parts else ""
            return text, total_input_tokens, total_output_tokens

        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": list(response.content)})

            for block in response.content:
                if block.type != "tool_use":
                    continue
                tool_fn = TOOL_IMPLEMENTATIONS.get(block.name)
                if tool_fn:
                    try:
                        result = tool_fn(**block.input)
                    except Exception as e:
                        result = f"Error executing {block.name}: {e}"
                else:
                    result = f"Unknown tool: {block.name}"
                messages.append(
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "tool_result",
                                "tool_use_id": block.id,
                                "content": result,
                            }
                        ],
                    }
                )

    return (
        "Agent reached maximum number of tool calls without a final answer.",
        total_input_tokens,
        total_output_tokens,
    )
