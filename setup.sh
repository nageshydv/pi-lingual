#!/bin/bash

set -e

echo ""
echo "========================================"
echo "  Pi-lingual -- Setup Script"
echo "========================================"
echo ""

# Check for Homebrew
if ! command -v brew &>/dev/null; then
  echo "Homebrew not found. Install it first: https://brew.sh"
  exit 1
fi

# System dependencies
echo "Installing system dependencies..."
brew install portaudio ffmpeg ollama

# Python venv
echo ""
echo "Setting up Python environment..."
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Ollama model
echo ""
echo "Starting Ollama and pulling translation model (qwen2.5:7b)..."
echo "This is a ~4GB download -- it only happens once."
ollama serve &>/dev/null &
sleep 3
ollama pull qwen2.5:7b

# Voice models
echo ""
echo "Downloading voice models..."
mkdir -p voices
cd voices

echo "  English voice..."
curl -# -LO https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx
curl -# -LO https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json

echo "  Slovak voice..."
curl -# -LO https://huggingface.co/rhasspy/piper-voices/resolve/main/sk/sk_SK/lili/medium/sk_SK-lili-medium.onnx
curl -# -LO https://huggingface.co/rhasspy/piper-voices/resolve/main/sk/sk_SK/lili/medium/sk_SK-lili-medium.onnx.json

cd ..

echo ""
echo "========================================"
echo "  Setup complete!"
echo "  Run:  source venv/bin/activate"
echo "        python3 translator.py"
echo "========================================"
