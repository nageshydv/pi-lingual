# π-Lingual

> Offline voice translation between English, Hindi and Slovak, running on Apple Silicon.

Speak into your mic in any of the three languages. π-Lingual detects what language you used, translates to the other two, and reads both translations aloud. Whisper handles transcription locally, Ollama runs the LLM translation on-device, and Piper does text-to-speech for English and Slovak. Hindi TTS uses gTTS and needs a network connection for that language only.

---

## How it works

```
Microphone -> Whisper (local) -> Ollama LLM (local) -> Piper / gTTS -> Speakers
```

No cloud. No API keys. No subscriptions. Just open source models running on your machine.

---

## Requirements

- MacBook with Apple Silicon (M1/M2/M3)
- macOS 13 or later
- Python 3.10 or later
- Homebrew

Internet is needed for first-time model downloads and for Hindi TTS (gTTS).

---

## Quick setup

The easiest way is the setup script. It handles everything in one go.

```bash
git clone https://github.com/nageshydv/pilingual
cd pilingual
chmod +x setup.sh
./setup.sh
```

Once it finishes:

```bash
source venv/bin/activate
python3 translator.py
```

---

## Manual setup

If you prefer to do it step by step:

Install system dependencies:

```bash
brew install portaudio ffmpeg
brew install ollama
```

Pull the translation model:

```bash
ollama serve &
ollama pull qwen2.5:7b
```

Set up the Python environment:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Download voice models:

```bash
mkdir -p voices && cd voices

# English
curl -LO https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx
curl -LO https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json

# Slovak
curl -LO https://huggingface.co/rhasspy/piper-voices/resolve/main/sk/sk_SK/lili/medium/sk_SK-lili-medium.onnx
curl -LO https://huggingface.co/rhasspy/piper-voices/resolve/main/sk/sk_SK/lili/medium/sk_SK-lili-medium.onnx.json
```

> Note: Hindi TTS uses gTTS instead of Piper because the Piper Hindi voice files on HuggingFace are currently unavailable. gTTS works well but requires a network connection for Hindi only.

---

## Running it

```bash
source venv/bin/activate
python3 translator.py
```

Press `Enter` to start recording. Speak in English, Hindi or Slovak. π-Lingual detects the language automatically and reads out translations in the other two. Press `Ctrl+C` to quit.

---

## Performance on M2

| Step | Model | Approx time |
|---|---|---|
| Transcription | Whisper base | 1-2s |
| Translation x2 | qwen2.5:7b | 3-5s |
| Speech synthesis x2 | Piper / gTTS | 1-3s |
| Total per utterance | | 5-10s |

---

## Project layout

```
pilingual/
  translator.py        main script
  requirements.txt     python dependencies
  setup.sh             automated setup script
  .gitignore
  voices/
    .gitkeep           voice files go here (downloaded by setup.sh)
```

---

## Config

At the top of `translator.py` you can adjust:

| Variable | Default | Description |
|---|---|---|
| `RECORD_SECONDS` | 6 | How long to record each time |
| `SILENCE_THRESHOLD` | 0.001 | Lower this if speech is not being detected |
| `OLLAMA_MODEL` | qwen2.5:7b | Swap to qwen2.5:3b for faster but slightly weaker translation |
| `MIC_DEVICE` | None | Set to a device index if the wrong mic is being used |

To find your mic device index:

```bash
python3 -c "import sounddevice as sd; print(sd.query_devices())"
```

---

## Troubleshooting

| Error | Fix |
|---|---|
| SSL certificate verify failed | Already handled in the script via ssl override at the top |
| Too quiet, no speech detected | Lower `SILENCE_THRESHOLD` to `0.0005` and check mic permissions in System Settings |
| Invalid number of channels | Set `MIC_DEVICE` to your mic index from `sd.query_devices()` |
| Ollama not responding | Run `ollama serve` in a separate terminal first |
| ModuleNotFoundError: pathvalidate | Run `pip install pathvalidate` |
| AudioFileOpen failed | Make sure ffmpeg is installed via `brew install ffmpeg` |

---

## Notes

- Whisper sometimes maps Slovak to Czech (`cs`) since they are closely related. π-Lingual remaps `cs` to `sk` automatically.
- The FP16 warning from Whisper on CPU is harmless and can be ignored.
- Voice model files are excluded from git because of their size. Run `setup.sh` or the manual curl commands to download them.

---

## License

MIT