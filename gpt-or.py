import os
from openai import OpenAI
from dotenv import load_dotenv
from termcolor import colored
import readline  # For command history navigation
import signal  # For handling termination signals
import sys  # For program termination

# Load environment variables
load_dotenv()

# ===== Select provider =====
# Set PROVIDER in .env to "openai" or "openrouter"
PROVIDER = os.getenv("PROVIDER", "openai").lower()

if PROVIDER == "openai":
    api_key = os.getenv("OPENAI_API_KEY_ENV")
    base_url = "https://api.openai.com/v1"
elif PROVIDER == "openrouter":
    api_key = os.getenv("OPENROUTER_API_KEY")
    base_url = "https://openrouter.ai/api/v1"
else:
    print(colored(f"Error: Unsupported PROVIDER '{PROVIDER}'", "red"))
    sys.exit(1)

# Initialize client
client = OpenAI(api_key=api_key, base_url=base_url)
if not client.api_key:
    print(colored("Error: API Key is not set.", "red"))
    sys.exit(1)

# ===== Choose model =====
# For OpenAI
# MODEL = "gpt-4o-mini"
# For OpenRouter (example with DeepSeek)
MODEL = os.getenv("MODEL", "deepseek/deepseek-chat")

# Flag to handle termination
terminate_request = False
streaming_active = False


def handle_termination(signum, frame):
    global terminate_request, streaming_active
    if streaming_active:
        terminate_request = True
        print(colored("\nAttempting to terminate request...", "yellow"))
    else:
        print(colored("\nGoodbye!", "magenta"))
        sys.exit()  # Exit the program gracefully


# Register signal handler for SIGINT (Ctrl+C)
signal.signal(signal.SIGINT, handle_termination)


def chat_with_streaming():
    global terminate_request, streaming_active
    print(colored("Welcome to terminalGPT!", "green", attrs=["bold"]))
    print(colored("Type 'exit' to quit.", "yellow"))
    print(colored(f"Provider: {PROVIDER}", "cyan"))
    print(colored(f"Using model: {MODEL}", "cyan"))

    # Initialize conversation history
    conversation = []

    while True:
        try:
            user_input = input(colored("\nYou: ", "blue"))
        except KeyboardInterrupt:
            print(colored("\nGoodbye!", "magenta"))
            sys.exit()  # Exit the program gracefully

        if user_input.lower() == "exit":
            print(colored("Goodbye!", "magenta"))
            sys.exit()

        user_input = user_input.strip()
        if not user_input:
            print(colored("Please enter a message.", "red"))
            continue

        conversation.append({"role": "user", "content": user_input})

        try:
            print(colored("\nAssistant: ", "cyan"), end="", flush=True)
            stream = client.chat.completions.create(
                model=MODEL,
                messages=conversation,
                stream=True,
            )
            response_content = ""
            streaming_active = True

            for chunk in stream:
                if terminate_request:
                    terminate_request = False
                    streaming_active = False
                    print(colored("\nRequest terminated by user.", "yellow"))
                    break
                content = getattr(chunk.choices[0].delta, "content", None)
                if content:
                    print(colored(content, "cyan"), end="", flush=True)
                    response_content += content

            print()
            streaming_active = False

            if not terminate_request:
                conversation.append({"role": "assistant", "content": response_content})

        except Exception as e:
            print(colored(f"Error: {e}", "red"))


if __name__ == "__main__":
    chat_with_streaming()
