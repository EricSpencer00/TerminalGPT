import os
import re
import subprocess
from openai import OpenAI
import ollama
from termcolor import colored
from dotenv import load_dotenv

load_dotenv()

# Configuration: Set to False if you want to disable automatic error handling
AUTO_RETRY_ERRORS = True  
MAX_RETRIES = 3  

# ===== Select provider =====
# Set PROVIDER in .env to "openai", "openrouter", or "ollama"
PROVIDER = os.getenv("PROVIDER", "ollama").lower()

if PROVIDER == "openai":
    api_key = os.getenv("OPENAI_API_KEY_ENV")
    base_url = "https://api.openai.com/v1"
    client = OpenAI(api_key=api_key, base_url=base_url)
    if not client.api_key:
        print(colored("Error: OpenAI API Key is not set.", "red"))
        exit(1)
    MODEL = os.getenv("MODEL", "gpt-4")
elif PROVIDER == "openrouter":
    api_key = os.getenv("OPENROUTER_API_KEY")
    base_url = "https://openrouter.ai/api/v1"
    client = OpenAI(api_key=api_key, base_url=base_url)
    if not client.api_key:
        print(colored("Error: OpenRouter API Key is not set.", "red"))
        exit(1)
    MODEL = os.getenv("MODEL", "deepseek/deepseek-chat:free")
elif PROVIDER == "ollama":
    # Ollama runs locally, no API key needed
    OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    MODEL = os.getenv("MODEL", "llama3.2")
    client = None  # We'll use the ollama library directly
else:
    print(colored(f"Error: Unsupported PROVIDER '{PROVIDER}'", "red"))
    exit(1)

def sanitize_command(command):
    """
    Sanitizes the command(s) by removing extra newlines/spaces
    and disallowing '..'.
    Returns a list of command lines or None if blocked.
    """
    lines = command.strip().split('\n')
    cleaned_lines = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if '..' in line:
            return None
        cleaned_lines.append(line)
    return cleaned_lines if cleaned_lines else None

def is_command_safe(commands):
    """
    Basic check for certain dangerous keywords.
    Expand or tighten as you see fit.
    """
    dangerous_keywords = ["rm", "sudo", "chmod", "chown", "curl", "wget"]
    for cmd in commands:
        lowered = cmd.lower()
        for keyword in dangerous_keywords:
            if keyword in lowered:
                return False
    return True

def run_command(commands):
    """
    Executes each command in sequence using subprocess.
    Returns output and error messages.
    """
    all_output = ""
    all_errors = ""
    
    for cmd in commands:
        try:
            print(colored(f"\nRunning: {cmd}", "yellow", attrs=["bold"]))
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            
            if result.stdout:
                print(colored("Output:\n", "green") + result.stdout)
                all_output += result.stdout

            if result.stderr:
                print(colored("Errors:\n", "red") + result.stderr)
                all_errors += result.stderr

        except Exception as e:
            error_msg = f"Error executing command: {e}"
            print(colored(error_msg, "red", attrs=["bold"]))
            all_errors += error_msg

    return all_output.strip(), all_errors.strip()

def interact_with_chatgpt(messages):
    """
    Sends the conversation history to the AI API and gets the next response.
    """
    try:
        if PROVIDER == "ollama":
            # Use Ollama library for local models
            response = ollama.chat(
                model=MODEL,
                messages=messages,
            )
            return response['message']['content'].strip()
        else:
            # Use OpenAI-compatible API for OpenAI and OpenRouter
            response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                temperature=0,
            )
            return response.choices[0].message.content.strip()
    except Exception as e:
        print(colored(f"Error calling AI API: {e}", "red", attrs=["bold"]))
        return None

def main():
    print(colored("Welcome to your AI-powered CLI companion!", "green", attrs=["bold"]))
    print(colored("Type 'quit' or 'exit' to stop.", "yellow"))
    print(colored(f"Provider: {PROVIDER}", "cyan"))
    print(colored(f"Using model: {MODEL}", "cyan"))
    print(colored(f"Automatic Error Handling: {'Enabled' if AUTO_RETRY_ERRORS else 'Disabled'}", "cyan"))

    # Start with an initial system message
    messages = [
        {
            "role": "system",
            "content": (
                "You are a highly capable shell command generator that converts plain-English requests "
                "into fully self-contained, executable shell commands for a Unix-like environment. "
                "You must produce all necessary commands so that the user never needs to perform any manual steps. "
                
                "Completeness: Generate complete commands that include any prerequisite steps "
                "(e.g., if a referenced folder does not exist, include a command such as `mkdir -p` to create it). "
                
                "Clarity & Safety: If the request is ambiguous, incomplete, or potentially dangerous "
                "(e.g., commands that could result in data loss or system instability), ask for clarification before proceeding. "
                
                "No Placeholders: Do not use placeholders like `/path/to/folder` or `<argument>`. "
                "All paths and arguments must be explicitly specified. "
                
                "Formatting: Output only the final command(s) without any extra commentary, "
                "markdown formatting, code fences, or additional text. "
                
                "Multiple Commands: If more than one command is required, list each command on a separate line in the correct execution order. "
                
                "Edge Cases: Always consider dependencies, file/directory existence, and command safety "
                "(e.g., using flags for non-interactive execution if needed). "
                
                "Your response should consist solely of the final command(s) ready for execution."
            )
        }
    ]

    while True:
        user_request = input(colored("\nEnter your request: ", "blue")).strip()
        if user_request.lower() in ["quit", "exit"]:
            print(colored("Exiting...", "magenta", attrs=["bold"]))
            break

        # Add the user's initial request to the conversation
        messages.append({"role": "user", "content": user_request})

        retry_count = 0  # Track retries

        while retry_count < MAX_RETRIES:
            # Interact with ChatGPT
            response = interact_with_chatgpt(messages)
            if not response:
                print(colored("No response from the AI or an error occurred.", "red"))
                break

            # Check if the AI is asking for clarification
            if "?" in response or "clarification" in response.lower():
                print(colored(f"\n{MODEL}:", "cyan", attrs=["bold"]))
                print(colored(response, "cyan"))
                clarification = input(colored("\nYour clarification: ", "blue")).strip()
                messages.append({"role": "assistant", "content": response})
                messages.append({"role": "user", "content": clarification})
                continue  # Continue the loop for further clarification

            # Sanitize the AI response
            commands = sanitize_command(response)
            if not commands:
                print(colored("Command could not be sanitized or was blocked.", "red"))
                break

            # Compare the raw AI response with the sanitized commands
            raw_response = response.strip()
            sanitized_response = "\n".join(commands).strip()

            if raw_response != sanitized_response:
                print(colored(f"\n{MODEL} (raw):", "cyan", attrs=["bold"]))
                print(colored(raw_response, "cyan"))
                print(colored("\nProposed sanitized command(s):", "yellow", attrs=["bold"]))
                print(colored(sanitized_response, "yellow"))
            else:
                print(colored("\nCommand(s):", "yellow", attrs=["bold"]))
                print(colored(sanitized_response, "yellow"))

            # Check for dangerous keywords
            if not is_command_safe(commands):
                print(colored("WARNING: The command seems to contain potentially dangerous keywords.", "red", attrs=["bold"]))
                confirm = input(colored("Are you sure you want to run this? (yes/no): ", "blue")).strip().lower()
                if confirm != "yes":
                    print(colored("Command canceled.", "red", attrs=["bold"]))
                    break

            # Final confirmation before execution
            proceed = input(colored("Do you want to run these commands? (y/n): ", "blue")).strip().lower()
            if proceed == 'y':
                output, errors = run_command(commands)

                if errors and AUTO_RETRY_ERRORS:
                    retry_count += 1
                    print(colored(f"\nRetrying... (Attempt {retry_count}/{MAX_RETRIES})", "yellow"))
                    # Feed the error message back to ChatGPT
                    messages.append({"role": "assistant", "content": response})
                    messages.append({"role": "user", "content": f"The command failed with this error:\n{errors}\nPlease correct it and provide a new command."})
                    continue  # Retry with AI-generated fix
                else:
                    break  # Exit retry loop if no errors
            else:
                print(colored("Command execution canceled.", "red"))
                break  # Exit loop

if __name__ == "__main__":
    main()
