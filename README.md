# 🎙️ Voice Assistant in Python  
A custom offline/online hybrid voice assistant built with **Porcupine Hotword Detection**, **Whisper Speech Recognition**, and **ElevenLabs Text-to-Speech**.

This assistant continuously listens for a wake word (hotword), records your command, transcribes it with Whisper, sends it to an LLM for a response, and plays back natural-sounding speech using ElevenLabs.

---

## 🚀 Features

### 🔊 **Hotword Activation (Porcupine)**
- Always-on hotword detection using **Picovoice Porcupine**
- Ultra-low CPU usage, runs locally
- Custom wake words supported

### 🎧 **Speech Recording**
- Captures microphone audio using `sounddevice`
- Stores temporary audio in `.wav` files

### 🧠 **Speech-to-Text (Whisper)**
- Uses OpenAI Whisper for accurate voice transcription  
- Audio is processed automatically after activation

### 🤖 **LLM Integration**
- Sends transcribed text to an AI model (OpenAI API or custom endpoint)
- Receives and parses JSON responses with messages + emotions

### 🗣️ **Natural Text-to-Speech (ElevenLabs)**
- Uses ElevenLabs TTS for extremely realistic voices  
- Includes support for custom voice models

### 🔁 **Event Loop**
- Fully asynchronous, supports simultaneous hotword detection and audio playback
- Threaded design to maintain responsiveness

---

## 📂 Project Structure

```
voice-assistant/  
│── voice_assistant_play.py       # Main program
│── Hey-Rose_en_mac_v3_0_0/       # Porcupine model files (if required)
│── .env.example                  # Template for API keys
│── requirements.txt              # Dependencies
│── README.md
```
---

## ⚙️ Requirements

Python 3.10+  
Install dependencies:
pip install -r requirements.txt

### Main Libraries Used

- `sounddevice` — microphone input  
- `whisper` — speech-to-text  
- `elevenlabs` — text-to-speech  
- `pvporcupine` — hotword detection  
- `numpy` — audio processing  
- `requests` — API calls  
- `playsound3` — audio playback  
- `python-dotenv` — env config  

---

## 🔐 Environment Variables

Copy the template:
cp .env.example .env

Fill with your API keys:
OPENAI_API_KEY=your_key
ELEVENLABS_API_KEY=your_key
PORCUPINE_ACCESS_KEY=your_key

---

## ▶️ Running the Assistant
python voice_assistant_play.py

---

## ✨ Author
**Ivan Zhelev**  
Python Developer & Voice AI Enthusiast  
