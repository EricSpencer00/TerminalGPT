import os
from openai import OpenAI
import ollama
from dotenv import load_dotenv
from termcolor import colored
import readline  # For command history navigation
import signal  # For handling termination signals
import sys  # For program termination

# Load environment variables
load_dotenv()

# ===== Select provider =====
# Set PROVIDER in .env to "openai", "openrouter", or "ollama"
PROVIDER = os.getenv("PROVIDER", "ollama").lower()

if PROVIDER == "openai":
    api_key = os.getenv("OPENAI_API_KEY_ENV")
    base_url = "https://api.openai.com/v1"
    client = OpenAI(api_key=api_key, base_url=base_url)
    if not client.api_key:
        print(colored("Error: OpenAI API Key is not set.", "red"))
        sys.exit(1)
    MODEL = os.getenv("MODEL", "gpt-4")
elif PROVIDER == "openrouter":
    api_key = os.getenv("OPENROUTER_API_KEY")
    base_url = "https://openrouter.ai/api/v1"
    client = OpenAI(api_key=api_key, base_url=base_url)
    if not client.api_key:
        print(colored("Error: OpenRouter API Key is not set.", "red"))
        sys.exit(1)
    MODEL = os.getenv("MODEL", "deepseek/deepseek-chat")
elif PROVIDER == "ollama":
    # Ollama runs locally, no API key needed
    OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    MODEL = os.getenv("MODEL", "llama3.2")
    client = None  # We'll use the ollama library directly
    # Try to validate MODEL against local Ollama models and pick a fallback if necessary
    try:
        available = []
        if hasattr(ollama, "list_models"):
            available = [m.get("name") if isinstance(m, dict) else str(m) for m in ollama.list_models()]
        elif hasattr(ollama, "models"):
            available = [m.get("name") if isinstance(m, dict) else str(m) for m in ollama.models()]
        else:
            out = os.popen('ollama list 2>/dev/null || ollama ls 2>/dev/null || ollama models 2>/dev/null').read()
            for line in out.splitlines():
                token = line.strip().split()[0] if line.strip() else ""
                if token and token.upper() not in ("NAME","MODEL","ID","DESCRIPTION"):
                    available.append(token)
    except Exception:
        available = []

    SELECTED_MODEL = MODEL
    if available and MODEL not in available:
        SELECTED_MODEL = available[0]
        print(colored(f"Warning: model '{MODEL}' not found locally; switching to '{SELECTED_MODEL}'", "yellow"))
else:
    print(colored(f"Error: Unsupported PROVIDER '{PROVIDER}'", "red"))
    sys.exit(1)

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
    # Prefer SELECTED_MODEL when present (validated), otherwise MODEL
    display_model = globals().get("SELECTED_MODEL", MODEL)
    print(colored(f"Using model: {display_model}", "cyan"))

    # Initialize conversation history
    conversation = []

    while True:
        try:
            user_input = input(colored("\nYou: ", "blue"))
        except KeyboardInterrupt:
            print(colored("\nGoodbye!", "magenta"))
            sys.exit()  # Exit the program gracefully

        # Exit condition
        if user_input.lower() == "exit":
            print(colored("Goodbye!", "magenta"))
            sys.exit()  # Exit the program gracefully

        # Sanitize user input
        user_input = user_input.strip()

        if not user_input:
            print(colored("Please enter a message.", "red"))
            continue

        # Add user input to conversation history
        conversation.append({"role": "user", "content": user_input})

        try:
            # Stream AI response
            print(colored("\nAssistant: ", "cyan"), end="", flush=True)
            response_content = ""
            streaming_active = True
            
            if PROVIDER == "ollama":
                # Ensure MODEL is a valid local model; if not, attempt to discover available models
                try:
                    # Try to get models from ollama lib or CLI
                    available = []
                    if hasattr(ollama, "list_models"):
                        available = [m.get("name") if isinstance(m, dict) else str(m) for m in ollama.list_models()]
                    elif hasattr(ollama, "models"):
                        available = [m.get("name") if isinstance(m, dict) else str(m) for m in ollama.models()]
                    else:
                        # fallback to CLI
                        out = os.popen('ollama list 2>/dev/null || ollama ls 2>/dev/null || ollama models 2>/dev/null').read()
                        for line in out.splitlines():
                            token = line.strip().split()[0] if line.strip() else ""
                            if token and token.upper() not in ("NAME","MODEL","ID","DESCRIPTION"):
                                available.append(token)
                except Exception:
                    available = []

                # Use a local variable so we don't shadow the module-level MODEL
                selected_model = MODEL
                if selected_model not in available and available:
                    # pick first available model and warn the user
                    old_model = selected_model
                    selected_model = available[0]
                    print(colored(f"Warning: model '{old_model}' not found locally; switching to '{selected_model}'", "yellow"))
                # Use Ollama library for local models (use validated SELECTED_MODEL)
                model_to_use = globals().get("SELECTED_MODEL", MODEL)
                stream = ollama.chat(
                    model=model_to_use,
                    messages=conversation,
                    stream=True,
                )
                for chunk in stream:
                    if terminate_request:
                        terminate_request = False
                        streaming_active = False
                        print(colored("\nRequest terminated by user.", "yellow"))
                        break
                    content = chunk.get('message', {}).get('content', '')
                    if content:
                        print(colored(content, "cyan"), end="", flush=True)
                        response_content += content
            else:
                # Use OpenAI-compatible API for OpenAI and OpenRouter
                stream = client.chat.completions.create(
                    model=MODEL,
                    messages=conversation,
                    stream=True,
                )
                for chunk in stream:
                    if terminate_request:
                        terminate_request = False
                        streaming_active = False
                        print(colored("\nRequest terminated by user.", "yellow"))
                        break
                    # Safely access content attribute
                    content = getattr(chunk.choices[0].delta, "content", None)
                    if content:
                        print(colored(content, "cyan"), end="", flush=True)
                        response_content += content

            print()  # New line after the response
            streaming_active = False

            # Add Assistant's response to conversation history
            if not terminate_request:
                conversation.append({"role": "assistant", "content": response_content})

        except Exception as e:
            print(colored(f"Error: {e}", "red"))
            streaming_active = False

if __name__ == "__main__":
    chat_with_streaming()
