import json
import os
import tempfile
import threading
import time
import sounddevice as sd
import soundfile as sf
import whisper
from elevenlabs.client import ElevenLabs
from playsound3 import playsound
from dotenv import load_dotenv
import requests
import pvporcupine
import numpy as np

load_dotenv()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
ELEVENLABS_API_KEY = os.getenv("ELEVEN_LABS_API_KEY")
ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID")
PORCUPINE_ACCESS_KEY = os.getenv("PORCUPINE_ACCESS_KEY")

eleven = ElevenLabs(api_key=ELEVENLABS_API_KEY)
whisper_model = whisper.load_model("small")


def record_to_wav(duration:float = 4.0, samplerate:int = 16000, channels:int = 1) -> tempfile:
    """Record audio and return path to a temp .wav file"""
    tmp_wav = tempfile.mktemp(suffix=".wav")
    print(f"[Recorder] Recording for {duration}s...")
    recording = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=channels, dtype="float32")
    sd.wait()
    sf.write(tmp_wav, recording, samplerate)
    print(f"[Recorder] Saved {tmp_wav}")
    return tmp_wav

def transcribe_with_whisper(wav_path: str) -> str:
    """Transcribe the audio into text using OpenAI Transcription"""
    transcript = whisper_model.transcribe(wav_path)
    return transcript["text"]

def get_llm_reply(messages:list) -> str:
    """Parse the transcribed text and generate text response by using OpenAI LLM"""
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
}
    response = requests.post(url, headers=headers, data=json.dumps({
        "model": "x-ai/grok-4-fast:free",
        "messages": messages
}))

    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]

def tts_and_play(text:str):
    """Convert text to speech, save to temp file, play, then delete"""
    tmp_mp3 = tempfile.mktemp(suffix=".mp3")
    audio_generator = eleven.text_to_speech.convert(
        voice_id=ELEVENLABS_VOICE_ID,
        text=text,
        output_format="mp3_44100_128"
    )

    audio_bytes = b"".join(audio_generator)

    with open(tmp_mp3, "wb") as f:
        f.write(audio_bytes)

    print("[TTS] Playing response...")
    playsound(tmp_mp3)
    time.sleep(0.2)
    os.remove(tmp_mp3)
    print(f"[TTS] Deleted temp file {tmp_mp3}")

def hotword_callback():
    print("Hotword detected! Recording now...")
    wav_path = record_to_wav()
    transcript = transcribe_with_whisper(wav_path)
    os.remove(wav_path)
    print("You: ", transcript)
    conversation_history.append({'role':'user', 'content':transcript})
    reply = get_llm_reply(conversation_history)
    print("Assistant: ", reply)
    conversation_history.append({'role':'assistant', 'content':reply})
    tts_and_play(reply)

if __name__ == "__main__":
    print("Voice assistant ready. Say the hotword to speak!")
    conversation_history = [
        {'role':'system', 'content':'You are a helpful everyday voice assistant. Remember information mentioned by the user and refer to it accurately in later messages.'}
    ]

    porcupine = pvporcupine.create(keyword_paths=["Hey-Rose_en_mac_v3_0_0/Hey-Rose_en_mac_v3_0_0.ppn"], access_key=PORCUPINE_ACCESS_KEY)

    audio_buffer = np.zeros(0, dtype=np.int16)

    def audio_callback(indata, frames, time_info, status):
        global audio_buffer
        if status:
            print(status)
        pcm = (indata[:, 0] * 32767).astype(np.int16)
        audio_buffer = np.concatenate((audio_buffer, pcm))

        while len(audio_buffer) >= porcupine.frame_length:
            frame = audio_buffer[:porcupine.frame_length]
            audio_buffer = audio_buffer[porcupine.frame_length:]
            result = porcupine.process(frame)
            if result >= 0:
                threading.Thread(target=hotword_callback).start()

    with sd.InputStream(
        channels=1,
        samplerate=porcupine.sample_rate,
        callback=audio_callback
    ):
        while True:
            time.sleep(1)
