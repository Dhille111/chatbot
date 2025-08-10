import os
import cohere

KEY_FILE = "cohere_key.txt"

def get_api_key():
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, "r") as f:
            return f.read().strip()
    api_key = input("🔑 Enter your Cohere API key: ").strip()
    with open(KEY_FILE, "w") as f:
        f.write(api_key)
    return api_key

COHERE_API_KEY = get_api_key()
co = cohere.Client(COHERE_API_KEY)

def chat_with_cohere(prompt):
    try:
        response = co.chat(
            model="command-r-plus",  # Chat-optimized model
            message=prompt
        )
        return response.text.strip()
    except Exception as e:
        return f"⚠ Error: {e}"

def main():
    print("🤖 Cohere Chatbot — type 'quit' to exit\n")
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in {"quit", "exit", "bye"}:
            print("Bot: Goodbye! 👋")
            break
        reply = chat_with_cohere(user_input)
        print("Bot:", reply, "\n")

if __name__ == "__main__":
    main()
