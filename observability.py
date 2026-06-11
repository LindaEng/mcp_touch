import os
from langfuse import Langfuse
from dotenv import load_dotenv

load_dotenv()


def init_langfuse() -> Langfuse | None:
    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")
    host = os.getenv("LANGFUSE_HOST")

    if not public_key or not secret_key:
        return None

    return Langfuse(
        public_key=public_key,
        secret_key=secret_key,
        host=host or "https://cloud.langfuse.com",
    )


def log_turn(
    client: Langfuse | None,
    session_id: str,
    turn_number: int,
    question: str,
    response: str,
    model: str,
    input_tokens: int,
    output_tokens: int,
) -> None:
    if client is None:
        return

    try:
        trace = client.trace(
            name="td-companion-session",
            session_id=session_id,
            input=question,
            output=response,
            metadata={"turn": turn_number},
        )

        trace.generation(
            name=f"turn-{turn_number}",
            model=model,
            input=question,
            output=response,
            usage={"input": input_tokens, "output": output_tokens},
        )
    except Exception as e:
        print(f"Langfuse logging skipped: {e}")

def flush_langfuse(client: Langfuse | None) -> None:
    if client is not None:
        client.flush()
