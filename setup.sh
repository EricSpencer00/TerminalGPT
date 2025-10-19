#!/bin/bash

# TerminalGPT Setup Script
# This script helps you set up TerminalGPT with Ollama or other AI providers

echo "================================"
echo "  TerminalGPT Setup Assistant"
echo "================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    echo "   On macOS: brew install python"
    exit 1
fi

echo "✅ Python 3 found: $(python3 --version)"
echo ""

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo "📥 Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies installed successfully"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo ""
echo "================================"
echo "  Choose Your AI Provider"
echo "================================"
echo ""
echo "1. Ollama (Local, Free, Private) - Recommended"
echo "2. OpenAI (Requires API Key)"
echo "3. OpenRouter (Requires API Key)"
echo ""
read -p "Select provider (1-3): " provider_choice

# Copy .env.example to .env if it doesn't exist
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✅ Created .env file from template"
fi

case $provider_choice in
    1)
        echo ""
        echo "🦙 Setting up Ollama..."
        echo ""
        
        # Check if Ollama is installed
        if ! command -v ollama &> /dev/null; then
            echo "Ollama is not installed."
            read -p "Do you want to install Ollama now? (y/n): " install_ollama
            
            if [ "$install_ollama" = "y" ]; then
                if command -v brew &> /dev/null; then
                    echo "Installing Ollama via Homebrew..."
                    brew install ollama
                else
                    echo "Homebrew not found. Please install Ollama manually from https://ollama.ai"
                    exit 1
                fi
            else
                echo "Please install Ollama manually from https://ollama.ai"
                exit 1
            fi
        fi
        
        echo "✅ Ollama is installed"
        echo ""
        
        # Start Ollama service (background) if not running
        echo "Starting Ollama service (if not already running)..."
        if ! pgrep -f "ollama serve" > /dev/null 2>&1; then
            ollama serve > /dev/null 2>&1 &
            sleep 2
        fi

        # Discover locally available Ollama models
        echo "Detecting local Ollama models..."
        tmpf="$(mktemp)"
        # Try a few possible CLI commands and capture both stdout and stderr to a temp file
        if ollama list > "$tmpf" 2>&1; then :; elif ollama ls > "$tmpf" 2>&1; then :; elif ollama models > "$tmpf" 2>&1; then :; fi

        # Filter out noisy lines (like 'grep: invalid character range') and parse model tokens
        models=()
        while IFS= read -r line; do
            # strip CRs
            line="${line%$'\r'}"
            # ignore empty lines and grep errors
            if [ -z "$line" ] || [[ "$line" =~ ^grep: ]] || [[ "$line" =~ invalid[[:space:]]character[[:space:]]range ]]; then
                continue
            fi
            token="$(echo "$line" | awk '{print $1}')"
            # Skip header-like tokens (e.g. NAME, MODEL, ID)
            token_upper="$(echo "$token" | tr '[:lower:]' '[:upper:]')"
            if [[ "$token_upper" =~ ^(NAME|MODEL|ID|DESCRIPTION|IMAGE|VERSION)$ ]]; then
                continue
            fi
            if [[ "$token" =~ ^[A-Za-z0-9._/:-]+$ ]]; then
                models+=("$token")
            fi
        done < "$tmpf"
        rm -f "$tmpf"

        if [ ${#models[@]} -eq 0 ]; then
            echo "No local Ollama models found."
            read -p "Would you like to pull the recommended model 'llama3.2'? (y/n): " pull_default
            if [ "$pull_default" = "y" ]; then
                MODEL="llama3.2"
                echo "Pulling $MODEL (may take several minutes)..."
                ollama pull "$MODEL"
                if [ $? -ne 0 ]; then
                    echo "Failed to pull $MODEL. Please try manually."
                else
                    echo "Model pulled: $MODEL"
                    models+=("$MODEL")
                fi
            else
                echo "You can pull a model later with: ollama pull <model>"
                MODEL="llama3.2"
            fi
        else
            echo "Found the following local models:"
            i=1
            for m in "${models[@]}"; do
                echo "$i) $m"
                i=$((i+1))
            done
            read -p "Select model by number (default 1): " sel
            sel=${sel:-1}
            idx=$((sel-1))
            if [ $idx -ge 0 ] && [ $idx -lt ${#models[@]} ]; then
                MODEL="${models[$idx]}"
            else
                MODEL="${models[0]}"
            fi
        fi

        # Update .env file (portable sed for macOS and Linux)
        if sed --version >/dev/null 2>&1; then
            sed -i "s/PROVIDER=.*/PROVIDER=ollama/" .env
            sed -i "s/MODEL=.*/MODEL=$MODEL/" .env
        else
            # macOS sed fallback
            sed -i '' "s/PROVIDER=.*/PROVIDER=ollama/" .env
            sed -i '' "s/MODEL=.*/MODEL=$MODEL/" .env
        fi
        
        echo ""
        echo "✅ Ollama setup complete!"
        echo "   Provider: ollama"
        echo "   Model: $MODEL"
        ;;
        
    2)
        echo ""
        echo "🔑 Setting up OpenAI..."
        echo ""
        read -p "Enter your OpenAI API key: " openai_key
        read -p "Enter model name (default: gpt-4): " openai_model
        openai_model=${openai_model:-gpt-4}
        
        # Update .env file
        sed -i '' "s/PROVIDER=.*/PROVIDER=openai/" .env
        sed -i '' "s/MODEL=.*/MODEL=$openai_model/" .env
        sed -i '' "s/OPENAI_API_KEY_ENV=.*/OPENAI_API_KEY_ENV=$openai_key/" .env
        
        echo "✅ OpenAI setup complete!"
        echo "   Provider: openai"
        echo "   Model: $openai_model"
        ;;
        
    3)
        echo ""
        echo "🔑 Setting up OpenRouter..."
        echo ""
        read -p "Enter your OpenRouter API key: " openrouter_key
        read -p "Enter model name (default: deepseek/deepseek-chat): " openrouter_model
        openrouter_model=${openrouter_model:-deepseek/deepseek-chat}
        
        # Update .env file
        sed -i '' "s/PROVIDER=.*/PROVIDER=openrouter/" .env
        sed -i '' "s/MODEL=.*/MODEL=$openrouter_model/" .env
        sed -i '' "s/OPENROUTER_API_KEY=.*/OPENROUTER_API_KEY=$openrouter_key/" .env
        
        echo "✅ OpenRouter setup complete!"
        echo "   Provider: openrouter"
        echo "   Model: $openrouter_model"
        ;;
        
    *)
        echo "Invalid choice. Please run the script again."
        exit 1
        ;;
esac

echo ""
echo "================================"
echo "  Setup Complete! 🎉"
echo "================================"
echo ""
echo "You can now run:"
echo "  python gpt.py         - Start the chat interface"
echo "  python exe.py         - Start the shell assistant"
echo "  python terminal.py    - Start the GUI interface"
echo ""
echo "To change providers later, edit the .env file"
echo ""
