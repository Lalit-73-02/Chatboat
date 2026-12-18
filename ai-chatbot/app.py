import os
import re
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import APIError

from memory import ConversationMemory

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
MODEL_NAME = "gemini-3.5-flash-lite"


def preprocess_text(text: str) -> str:
    """Basic NLP normalization: clean extra whitespace."""
    return re.sub(r"\s+", " ", text).strip()


def build_genai_history(memory: ConversationMemory) -> list[types.Content]:
    """Convert ConversationMemory messages into google-genai Content objects."""
    history: list[types.Content] = []
    for msg in memory.get_messages():
        role = "user" if msg["role"] == "user" else "model"
        history.append(
            types.Content(
                role=role,
                parts=[types.Part.from_text(text=msg["content"])],
            )
        )
    return history


def ask_gemini(client: genai.Client, user_input: str, memory: ConversationMemory) -> str:
    cleaned = preprocess_text(user_input)
    if not cleaned:
        return "Kuch likho toh sahi!"

    memory.add_user_message(cleaned)

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=build_genai_history(memory),
            config=types.GenerateContentConfig(
                system_instruction=(
                    "You are a helpful AI Chatbot assistant. Answer questions clearly, "
                    "concisely, and maintain full conversation context."
                ),
                temperature=0.7,
            ),
        )
        reply = (response.text or "").strip()
        if not reply:
            reply = "Mujhe clear response nahi mila, dubara puchho."

        memory.add_assistant_message(reply)
        return reply

    except APIError as e:
        return f"Gemini API Error ({e.code}): {e.message}"
    except Exception as e:
        return f"Error: {e}"


def main() -> None:
    if not API_KEY:
        print("Error: `.env` mein GEMINI_API_KEY set nahi hai.")
        return

    client = genai.Client(api_key=API_KEY)
    memory = ConversationMemory(max_turns=10)

    print("Gemini AI Chatbot ready! ('exit' se band, 'clear' se history reset)\n")

    while True:
        user_msg = input("You: ").strip()
        if not user_msg:
            continue

        cmd = user_msg.lower()
        if cmd == "exit":
            print("Bot: Bye! Phir milte hain.")
            break
        if cmd == "clear":
            memory.clear()
            print("Bot: Conversation context clear kar diya gaya hai.\n")
            continue

        reply = ask_gemini(client, user_msg, memory)
        print(f"Bot: {reply}\n")


if __name__ == "__main__":
    main()