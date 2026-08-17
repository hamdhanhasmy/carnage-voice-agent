# Carnage Customer Support Voicebot

A high-performance, real-time AI voice assistant for the activewear brand **Carnage**. This project features a modern, glassmorphic web interface connected to LiveKit Cloud, utilizing Groq for speech-to-text (Whisper) and LLM reasoning (Llama), and ElevenLabs for natural-sounding text-to-speech synthesis.

## Features
- **Real-Time WebRTC Connection**: Ultra-low latency voice streaming using LiveKit.
- **Dynamic Web Interface**: Glassmorphic dark-theme caller dashboard with sound wave visualizers and a live-updating conversation transcript (with typing indicator status).
- **Fast Reasoning & STT**: Speech processing powered by Groq's high-speed inference (Whisper Large V3 and Llama 3.3).
- **Custom Brand Policies**: The agent strictly enforces Carnage policies (returns, shipping cutoffs, and damage reports) loaded from a markdown knowledge base.

---

## Tech Stack
- **Voice Pipeline**: [LiveKit Agents SDK](https://github.com/livekit/agents)
- **STT & LLM**: [Groq Cloud API](https://groq.com/)
- **TTS**: [ElevenLabs API](https://elevenlabs.io/)
- **Frontend**: Vanilla HTML5, CSS3 (Glassmorphic Styling), and JavaScript (WebRTC Client)
- **Server**: Lightweight Python HTTP & JWT token server

---

## Getting Started

### 1. Prerequisites
Ensure you have Python 3.10+ installed.

### 2. Installation
Clone the repository and install the dependencies:
```bash
# Navigate to project folder
cd "Carnage Voice Agent"

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
.\venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install required packages
pip install -r requirements.txt
```

### 3. Environment Setup
Create a `.env.local` file in the root directory (based on `.env.example`):
```env
LIVEKIT_URL=wss://your-project.livekit.cloud
LIVEKIT_API_KEY=your_livekit_api_key
LIVEKIT_API_SECRET=your_livekit_api_secret

GROQ_API_KEY=your_groq_api_key
ELEVEN_API_KEY=your_elevenlabs_api_key
```

### 4. Running the Project

#### Step A: Start the Voice Agent
In your first terminal, activate the environment and start the agent worker:
```bash
.\venv\Scripts\activate
python agent.py dev
```

#### Step B: Start the Web Server
In a second terminal, activate the environment and run the static server to host the website and generate tokens:
```bash
.\venv\Scripts\activate
python server.py
```

#### Step C: Open in Browser
Open **`http://localhost:8000`** in your web browser, click **"Start Voice Call"**, and speak with the Carnage assistant!
