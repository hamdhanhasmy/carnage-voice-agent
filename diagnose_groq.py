import os
import requests
import wave
import struct
from dotenv import load_dotenv

# Load environment variables
if os.path.exists(".env.local"):
    load_dotenv(dotenv_path=".env.local")
else:
    load_dotenv()

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")

def diagnose():
    print("\n=== STARTING GROQ API DIAGNOSTICS ===")
    if not GROQ_API_KEY:
        print("FAIL: GROQ_API_KEY is not set in .env.local")
        return
        
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}"
    }
    
    # 1. Test LLM (Llama 3.3 70B)
    print("\n1. Testing Groq LLM (llama-3.3-70b-versatile)...")
    llm_payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [{"role": "user", "content": "Say hello in one word."}]
    }
    try:
        res = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            json=llm_payload,
            headers=headers,
            timeout=10
        )
        if res.status_code == 200:
            content = res.json()['choices'][0]['message']['content'].strip()
            print(f"PASS: LLM responded successfully! Answer: '{content}'")
        else:
            print(f"FAIL: LLM returned status code {res.status_code}.")
            print(f"Response Body: {res.text}")
    except Exception as e:
        print(f"FAIL: LLM request encountered an exception: {e}")
        
    # 2. Test STT (Whisper Large V3)
    print("\n2. Testing Groq STT (whisper-large-v3)...")
    wav_path = "silent_test.wav"
    with wave.open(wav_path, "w") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(16000)
        for _ in range(16000):
            f.writeframes(struct.pack('<h', 0))
            
    try:
        with open(wav_path, "rb") as f:
            files = {
                "file": (wav_path, f, "audio/wav")
            }
            data = {
                "model": "whisper-large-v3"
            }
            res = requests.post(
                "https://api.groq.com/openai/v1/audio/transcriptions",
                files=files,
                data=data,
                headers=headers,
                timeout=10
            )
        if res.status_code == 200:
            text = res.json().get('text', '').strip()
            print(f"PASS: STT transcribed silent audio successfully! Output: '{text}'")
        else:
            print(f"FAIL: STT returned status code {res.status_code}.")
            print(f"Response Body: {res.text}")
    except Exception as e:
        print(f"FAIL: STT request encountered an exception: {e}")
    finally:
        if os.path.exists(wav_path):
            os.remove(wav_path)
            
    print("\n=== DIAGNOSTICS COMPLETED ===\n")

if __name__ == "__main__":
    diagnose()
