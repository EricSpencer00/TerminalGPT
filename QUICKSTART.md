# TerminalGPT - Quick Start Guide

## The Fastest Way to Get Started

### Option 1: Automated Setup (Recommended)

Run the setup script:
```bash
./setup.sh
```

This will:
1. Create a virtual environment
2. Install all dependencies
3. Help you choose and configure your AI provider
4. Download the necessary models (for Ollama)

### Option 2: Manual Setup with Ollama (Local AI)

```bash
# 1. Install Ollama
brew install ollama

# 2. Start Ollama service
ollama serve &

# 3. Download a model
ollama pull llama3.2

# 4. Install Python dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 5. Create .env file
cp .env.example .env

# 6. Edit .env to use Ollama
# PROVIDER=ollama
# MODEL=llama3.2

# 7. Run TerminalGPT
python gpt.py
```

### Option 3: Manual Setup with OpenAI

```bash
# 1. Install Python dependencies
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Create .env file
cp .env.example .env

# 3. Edit .env with your OpenAI key
# PROVIDER=openai
# MODEL=gpt-4
# OPENAI_API_KEY_ENV=sk-your-key-here

# 4. Run TerminalGPT
python gpt.py
```

## Testing Your Setup

After setup, test each application:

### Test the Chat Interface
```bash
python gpt.py
```

Type a simple question like "What is Python?" to verify it works.

### Test the Shell Assistant
```bash
python exe.py
```

Try a command like "list all files in the current directory"

### Test the GUI (if using PyQt6)
```bash
python terminal.py
```

## Troubleshooting

### "Ollama connection refused"
Make sure Ollama is running:
```bash
ollama serve
```

### "Module not found" errors
Activate the virtual environment:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### "API key not set"
Check your `.env` file has the correct API key for your provider.

### Ollama model not found
Pull the model first:
```bash
ollama pull llama3.2
```

## Switching Providers

Just edit your `.env` file and change the `PROVIDER` and `MODEL` values:

```bash
# For Ollama
PROVIDER=ollama
MODEL=llama3.2

# For OpenAI
PROVIDER=openai
MODEL=gpt-4

# For OpenRouter
PROVIDER=openrouter
MODEL=deepseek/deepseek-chat
```

No code changes needed!

## Getting Help

- Check the full README.md for detailed documentation
- Visit [Ollama Documentation](https://ollama.ai) for Ollama-specific help
- Visit [OpenAI Documentation](https://platform.openai.com/docs) for OpenAI help
- Visit [OpenRouter Documentation](https://openrouter.ai/docs) for OpenRouter help
