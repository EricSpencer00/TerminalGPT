# AI-Powered Terminal Tools

This repository contains terminal-based applications that integrate with multiple AI providers including **Ollama** (local), **OpenAI**, and **OpenRouter**:

1. **TerminalGPT (gpt.py / gpt-or.py)** - An interactive chatbot that allows you to converse with an AI in your terminal.
2. **AI Shell Assistant (exe.py)** - A tool that translates natural language requests into shell commands and executes them safely.
3. **GUI Terminal (terminal.py)** - A PyQt6-based GUI interface for the AI shell assistant.

## 🚀 Quick Start

**New to this? Use the automated setup:**

```bash
git clone https://github.com/EricSpencer00/TerminalGPT.git
cd TerminalGPT
./setup.sh
```

The setup script will guide you through choosing a provider and getting everything configured.

See [QUICKSTART.md](QUICKSTART.md) for detailed quick start instructions.

## Table of Contents

- [Features](#features)
- [Installation and Setup](#installation-and-setup)
  - [Prerequisites](#prerequisites)
  - [Cloning the Repository](#cloning-the-repository)
  - [Setting Up the Python Environment](#setting-up-the-python-environment)
  - [Installing Required Packages](#installing-required-packages)
  - [Setting Up Ollama (Recommended)](#setting-up-ollama-recommended)
  - [Configuring API Keys](#configuring-api-keys)
- [Usage](#usage)
  - [TerminalGPT (Chat Interface)](#terminalgpt-chat-interface)
  - [AI Shell Assistant (Command Generator/Executor)](#ai-shell-assistant-command-generatorexecutor)
  - [GUI Terminal](#gui-terminal)
- [Repository Structure](#repository-structure)
- [License](#license)

## Features

### Multi-Provider Support
- **Ollama**: Run AI models locally without API keys (recommended for privacy and cost)
- **OpenAI**: Access GPT-4, GPT-3.5-turbo, and other OpenAI models
- **OpenRouter**: Access a wide variety of models including DeepSeek, Claude, and more

### TerminalGPT (gpt.py / gpt-or.py)
- Chat with an AI in real time from your terminal.
- Maintains conversation history during the session.
- Streaming responses for real-time interaction.
- Works offline with Ollama.

### AI Shell Assistant (exe.py)
- Converts plain-English requests into complete, executable shell commands.
- Sanitizes generated commands and prompts for confirmation before executing.
- Automatically handles errors with a retry mechanism.
- Safety checks for dangerous commands.

### GUI Terminal (terminal.py)
- PyQt6-based graphical interface.
- Provider selection dropdown.
- Visual command output display.

## Installation and Setup

These instructions are aimed at Mac users who are new to using the Terminal.

### Prerequisites
- macOS with **Python 3.8** or higher installed.
- **Homebrew** package manager (if not installed, see below).
- Basic familiarity with the Terminal application.

### 1. Install Homebrew (if not already installed)
1. Open Safari and navigate to [https://brew.sh/](https://brew.sh/).
2. Follow the instructions on the website to install Homebrew.

### 2. Open the Terminal
- Press `Cmd + Space`, type **Terminal**, and press `Enter`.

### 3. Install Python 3
In the Terminal, run:
```bash
brew install python
```
This installs the latest version of Python 3 along with pip, Python's package installer.

### 4. Clone the Repository
Choose a directory (for example, your Desktop) and run:
```bash
cd ~/Desktop
git clone https://github.com/EricSpencer00/TerminalGPT.git
cd TerminalGPT
```

### 5. Set Up a Python Virtual Environment
It is recommended to use a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate
```
Your Terminal prompt should now start with `(venv)`.

### 6. Install the Required Packages
Install the dependencies using:
```bash
pip install -r requirements.txt
```

### 7. Set Up Ollama (Recommended)

Ollama allows you to run AI models locally without needing API keys. This is the recommended setup for privacy and cost savings.

#### Install Ollama:
```bash
brew install ollama
```

#### Start Ollama service:
```bash
ollama serve
```

Keep this terminal window open, or run it in the background.

#### Pull a model (in a new terminal window):
```bash
ollama pull llama3.2
```

You can also try other models:
- `ollama pull mistral` - Fast and capable
- `ollama pull codellama` - Optimized for coding
- `ollama pull llama3.1` - Larger, more capable model

For a full list of available models, visit [https://ollama.ai/library](https://ollama.ai/library)

### 8. Configure Your AI Provider

Copy the example environment file:
```bash
cp .env.example .env
```

Edit the `.env` file with your preferred settings:

#### Option A: Using Ollama (Local, No API Key Needed)
```bash
PROVIDER=ollama
MODEL=llama3.2
OLLAMA_HOST=http://localhost:11434
```

#### Option B: Using OpenAI
```bash
PROVIDER=openai
MODEL=gpt-4
OPENAI_API_KEY_ENV=your_openai_api_key_here
```

#### Option C: Using OpenRouter
```bash
PROVIDER=openrouter
MODEL=deepseek/deepseek-chat
OPENROUTER_API_KEY=your_openrouter_api_key_here
```

## Usage

### TerminalGPT (Chat Interface)
To start the chat interface, run:
```bash
python gpt.py
# or
python gpt-or.py
```
- You will see a welcome message showing your selected provider and model.
- Type your messages and press Enter to chat with the AI.
- Responses stream in real-time.
- To exit, type `exit` or press `Ctrl+C`.

**Example:**
```
Welcome to terminalGPT!
Type 'exit' to quit.
Provider: ollama
Using model: llama3.2

You: What is the capital of France?
Assistant: The capital of France is Paris.
```

### AI Shell Assistant (Command Generator/Executor)
To run the shell command assistant, execute:
```bash
python exe.py
```
- Enter your request in plain English (e.g., "Create a folder called myproject and navigate into it").
- The assistant will generate complete shell commands, display them, and ask for your confirmation before executing.
- Review the output and follow the prompts.
- The tool includes safety checks and will warn you about potentially dangerous commands.

**Example:**
```
Welcome to your AI-powered CLI companion!
Type 'quit' or 'exit' to stop.
Provider: ollama
Using model: llama3.2
Automatic Error Handling: Enabled

Enter your request: List all Python files in the current directory
Command(s):
ls *.py
Do you want to run these commands? (y/n): y
```

### GUI Terminal
To launch the graphical interface:
```bash
python terminal.py
```
- Select your AI provider from the dropdown.
- Enter your API key (not needed for Ollama).
- Type your command request and click "Run Command".
- View the output in the text area.

## Switching Between Providers

You can easily switch between providers by editing your `.env` file:

**For local Ollama (free, private, offline):**
```bash
PROVIDER=ollama
MODEL=llama3.2
```

**For OpenAI:**
```bash
PROVIDER=openai
MODEL=gpt-4
OPENAI_API_KEY_ENV=sk-...
```

**For OpenRouter (access to multiple models):**
```bash
PROVIDER=openrouter
MODEL=deepseek/deepseek-chat
OPENROUTER_API_KEY=sk-or-...
```

## Available Models

### Ollama (Local)
- `llama3.2` - Latest Llama model (recommended)
- `llama3.1` - Larger, more capable
- `mistral` - Fast and efficient
- `codellama` - Optimized for code
- `phi3` - Smaller, faster model
- Many more at [ollama.ai/library](https://ollama.ai/library)

### OpenAI
- `gpt-4` - Most capable
- `gpt-4-turbo` - Faster, cheaper GPT-4
- `gpt-3.5-turbo` - Fast and economical

### OpenRouter
- `deepseek/deepseek-chat` - Excellent coding model
- `anthropic/claude-3-opus` - Very capable
- `meta-llama/llama-3-70b` - Open source powerhouse
- Many more at [openrouter.ai/docs](https://openrouter.ai/docs)

## Repository Structure

```
TerminalGPT/
├── gpt.py               # TerminalGPT chatbot (original)
├── gpt-or.py            # TerminalGPT chatbot (with multi-provider support)
├── exe.py               # AI Shell Assistant application
├── terminal.py          # GUI version of shell assistant
├── requirements.txt     # Python dependencies
├── .env.example         # Example environment configuration
├── .env                 # Your environment configuration (not committed)
└── README.md            # This documentation file
```

## Packaging and Publishing to PyPI

This project can be packaged and published to PyPI. We use a modern `pyproject.toml` (PEP 517/621) and setuptools.

Build and test locally:

```bash
# create and activate a venv
python3 -m venv venv
source venv/bin/activate

# install build tools
pip install --upgrade build twine

# build sdist and wheel
python -m build

# run basic install locally to test
pip install dist/terminalgpt-0.1.0-py3-none-any.whl

# test installed commands
terminalgpt --help
terminalgpt-exe --help
terminalgpt-gui --help
```

Publish to Test PyPI (recommended first):

```bash
twine upload --repository testpypi dist/*
```

Publish to PyPI:

```bash
twine upload dist/*
```

Notes:
- The GUI dependency (`PyQt6`) is optional and grouped under `terminalgpt[gui]`.
- Make sure to update `pyproject.toml` version before publishing.

## License

This project is open-source and available for modification and distribution. See the [LICENSE](LICENSE) file for details.
