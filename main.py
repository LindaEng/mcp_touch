import uuid
import threading
import sys
from pynput import keyboard

from screenshot import capture_screen
from session import init_db, save_message, load_history
from agent import ask_agent, MODEL
from observability import init_langfuse, log_turn, flush_langfuse

trigger = threading.Event()
turn_number = 0


def on_hotkey() -> None:
    trigger.set()


def main() -> None:
    global turn_number

    session_id = str(uuid.uuid4())[:8]
    init_db()
    history = load_history(session_id)
    langfuse = init_langfuse()

    print(f"TD Companion — session {session_id}")
    print("Press Ctrl+Shift+T to capture and ask a question.")
    print("Press Ctrl+C to exit.\n")

    def listen():
        with keyboard.GlobalHotKeys(
            {"<ctrl>+<shift>+t": on_hotkey}
        ) as listener:
            listener.join()

    listener_thread = threading.Thread(target=listen, daemon=True)
    listener_thread.start()

    try:
        while True:
            trigger.wait()
            trigger.clear()

            turn_number += 1
            print(f"\n── Turn {turn_number} ──")

            try:
                screenshot_bytes = capture_screen()
                print(f"Screenshot: {len(screenshot_bytes)} bytes")
            except Exception as e:
                print(f"Screenshot failed: {e}")
                continue

            try:
                question = input("Question: ")
            except (EOFError, KeyboardInterrupt):
                break

            if not question.strip():
                continue

            print("Thinking...")
            try:
                response, input_tokens, output_tokens = ask_agent(
                    screenshot_bytes, question, history
                )
            except Exception as e:
                print(f"Agent error: {e}")
                continue

            print(f"\n{response}\n")

            save_message(session_id, "user", question)
            save_message(session_id, "assistant", response)
            history.append({"role": "user", "content": question})
            history.append({"role": "assistant", "content": response})

            log_turn(
                langfuse,
                session_id,
                turn_number,
                question,
                response,
                MODEL,
                input_tokens,
                output_tokens,
            )

    except KeyboardInterrupt:
        pass
    finally:
        flush_langfuse(langfuse)
        print("\nExited.")


if __name__ == "__main__":
    main()
