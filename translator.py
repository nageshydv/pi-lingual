import ssl
ssl._create_default_https_context = ssl._create_unverified_context

import sounddevice as sd
import numpy as np
import whisper
import subprocess
import requests
import tempfile
import os
import wave
from pathlib import Path

# ── CONFIG ──────────────────────────────────────────────
SAMPLE_RATE = 16000
RECORD_SECONDS = 6
SILENCE_THRESHOLD = 0.001
OLLAMA_MODEL = "qwen2.5:7b"

VOICES_DIR = Path(__file__).parent / "voices"
VOICES = {
    "en": VOICES_DIR / "en_US-lessac-medium.onnx",
    "hi": None,  # Hindi uses gTTS
    "sk": VOICES_DIR / "sk_SK-lili-medium.onnx",
}
LANG_NAMES = {"en": "English", "hi": "Hindi", "sk": "Slovak"}

# Set to your mic device index if default does not work.
# Run: python3 -c "import sounddevice as sd; print(sd.query_devices())"
# to find your device index, then set it here e.g. MIC_DEVICE = 2
MIC_DEVICE = None


# ── LOAD WHISPER ─────────────────────────────────────────
print("Loading Whisper (base)... this takes ~10s on first run")
model = whisper.load_model("base")
print("Ready!\n")


# ── HELPERS ──────────────────────────────────────────────

def record_audio(seconds=RECORD_SECONDS):
    print(f"Recording {seconds}s -- speak now!")
    device_info = sd.query_devices(kind="input")
    channels = min(1, int(device_info["max_input_channels"]))
    audio = sd.rec(
        int(seconds * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=channels,
        dtype="float32",
        device=MIC_DEVICE,
    )
    sd.wait()
    return audio.flatten()


def transcribe(audio):
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        tmp = f.name
    with wave.open(tmp, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes((audio * 32767).astype(np.int16).tobytes())
    result = model.transcribe(tmp, task="transcribe")
    os.unlink(tmp)
    return result["text"].strip(), result["language"]


def translate(text, source_lang, target_lang):
    src = LANG_NAMES.get(source_lang, source_lang)
    tgt = LANG_NAMES[target_lang]
    prompt = (
        f"Translate the following {src} text to {tgt}. "
        f"Output ONLY the translation, no explanation.\n\n"
        f"Text: {text}\n\nTranslation:"
    )
    response = requests.post(
        "http://localhost:11434/api/generate",
        json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
        timeout=60,
    )
    return response.json()["response"].strip()


def speak(text, lang):
    import subprocess
    import scipy.io.wavfile as wav
    from gtts import gTTS

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        tmp_wav = f.name

    if lang == "hi":
        # gTTS for Hindi -- requires internet connection
        tmp_mp3 = tmp_wav.replace(".wav", ".mp3")
        tts = gTTS(text=text, lang="hi", slow=False)
        tts.save(tmp_mp3)
        subprocess.run(
            ["ffmpeg", "-y", "-i", tmp_mp3, tmp_wav],
            capture_output=True
        )
        os.unlink(tmp_mp3)
    else:
        voice = VOICES.get(lang)
        if not voice or not voice.exists():
            print(f"  [No voice file for {lang} -- skipping TTS]")
            os.unlink(tmp_wav)
            return
        subprocess.run(
            ["python3", "-m", "piper", "--model", str(voice), "--output_file", tmp_wav],
            input=text.encode(),
            capture_output=True,
        )

    rate, data = wav.read(tmp_wav)
    sd.play(data, rate)
    sd.wait()
    os.unlink(tmp_wav)


def get_targets(source_lang):
    return [l for l in LANG_NAMES.keys() if l != source_lang]


# ── MAIN ─────────────────────────────────────────────────

def main():
    print("=" * 52)
    print("  3-Way Translator: English <-> Hindi <-> Slovak")
    print("=" * 52)
    print("Press Enter to start recording | Ctrl+C to quit\n")

    while True:
        try:
            input("Press Enter to speak...")
            audio = record_audio()

            rms = np.sqrt(np.mean(audio ** 2))
            if rms < SILENCE_THRESHOLD:
                print("Too quiet -- no speech detected. Try again.\n")
                continue

            print("Transcribing...")
            text, detected_lang = transcribe(audio)

            # Normalise detected language
            # Whisper can return 'cs' (Czech) for Slovak -- remap it
            lang_map = {"en": "en", "hi": "hi", "sk": "sk", "cs": "sk"}
            detected_lang = lang_map.get(detected_lang, "en")

            src_name = LANG_NAMES.get(detected_lang, detected_lang)
            print(f"\n[{src_name}]: {text}\n")

            for target in get_targets(detected_lang):
                tgt_name = LANG_NAMES[target]
                print(f"Translating to {tgt_name}...", end=" ", flush=True)
                translation = translate(text, detected_lang, target)
                print(translation)
                print(f"Speaking {tgt_name}...")
                speak(translation, target)

            print()

        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}\n")


if __name__ == "__main__":
    main()
