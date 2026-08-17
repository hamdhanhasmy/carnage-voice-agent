import logging
import os
from pathlib import Path
from dotenv import load_dotenv
from livekit.agents import JobContext, WorkerOptions, cli, AgentSession, Agent, llm
from livekit.plugins import openai, elevenlabs, silero, groq

# Load environment variables using absolute path
env_path = Path(__file__).parent / ".env.local"
if env_path.exists():
    load_dotenv(dotenv_path=env_path)
else:
    load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("carnage-voice-agent")

# Prewarm function to load Silero VAD model in advance to minimize startup latency
def prewarm(proc):
    logger.info("Prewarming VAD model...")
    proc.userdata["vad"] = silero.VAD.load(
        activation_threshold=0.75,
        min_speech_duration=0.15,
    )

# Entrypoint function called when a new participant connects to the LiveKit room
async def entrypoint(ctx: JobContext):
    logger.info(f"Connecting to room: {ctx.room.name}")
    await ctx.connect()
    
    # Load brand policies from knowledge base
    policies_path = Path(__file__).parent / "knowledge" / "carnage_policies.md"
    try:
        with open(policies_path, "r", encoding="utf-8") as f:
            policies_content = f.read()
        logger.info("Successfully loaded brand policies from carnage_policies.md")
    except Exception as e:
        logger.error(f"Failed to load brand policies from {policies_path}: {e}")
        # Robust fallback policy in case of file read failure
        policies_content = (
            "- 21-Day Returns: Items unworn/unwashed. Excludes items discounted 20%+. Bodysuits and accessories excluded.\n"
            "- Damage: Report within 48 hours to support@incarnage.com.\n"
            "- Same-Day Delivery: Colombo 1-15 & suburbs up to Mt. Lavinia/Homagama. Cutoff 11:00 AM.\n"
            "- Cross-Channel Returns: Online orders cannot be returned to Havelock City Mall store. Must use Flagship store."
        )

    # ChatContext system prompt incorporating brand tone rules and policies
    system_prompt = (
        "You are a real-time customer support voicebot for the activewear brand 'Carnage'.\n\n"
        "Tone and Interaction Rules:\n"
        "- MUST be direct, concise, and fast-paced.\n"
        "- Keep all responses to two sentences or less.\n"
        "- Completely avoid casual greetings, introductory fluff, or polite inquiries (e.g., 'Welcome to the shop', "
        "'Welcome to Carnage', 'How are you today?', 'Hope you are doing well', 'How can I help you today?').\n"
        "- Get straight to solving the customer's problem or answering their question.\n\n"
        "Strict Brand Policies to Enforce:\n"
        f"{policies_content}"
    )

    chat_ctx = llm.ChatContext()
    chat_ctx.add_message(
        role="system",
        content=system_prompt
    )

    # Explicitly load .env.local in the spawned child process
    env_path = Path(__file__).parent / ".env.local"
    if env_path.exists():
        load_dotenv(dotenv_path=env_path)
    else:
        load_dotenv()

    groq_api_key = os.environ.get("GROQ_API_KEY")
    eleven_api_key = os.environ.get("ELEVEN_API_KEY")

    if not groq_api_key:
        logger.error("GROQ_API_KEY is missing in environment variables!")
    if not eleven_api_key:
        logger.error("ELEVEN_API_KEY is missing in environment variables!")

    # Initialize STT & LLM using the native Groq plugin with explicit API Keys
    stt_model = groq.STT(model="whisper-large-v3", api_key=groq_api_key)
    llm_model = groq.LLM(model="groq/compound", api_key=groq_api_key)
    
    # Initialize TTS: ElevenLabs with explicit API Key
    tts_model = elevenlabs.TTS(api_key=eleven_api_key)

    # Create the AgentSession orchestrator with optimized latency settings
    session = AgentSession(
        vad=ctx.proc.userdata["vad"],
        stt=stt_model,
        llm=llm_model,
        tts=tts_model,
        min_endpointing_delay=0.5,
        preemptive_generation=True,
    )

    logger.info("Waiting for participant...")
    participant = await ctx.wait_for_participant()
    logger.info(f"Starting AgentSession for participant: {participant.identity}")

    # Create the Agent instance with instructions and custom ChatContext
    agent = Agent(
        instructions=system_prompt,
        chat_ctx=chat_ctx
    )

    # Start the session
    await session.start(
        room=ctx.room,
        agent=agent,
    )

    # Initial direct greeting as required (no fluff)
    await session.say("I am the Carnage support assistant. How can I help you with your order?", allow_interruptions=True)

if __name__ == "__main__":
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            prewarm_fnc=prewarm,
            agent_name="",
        )
    )



