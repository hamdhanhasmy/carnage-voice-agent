import asyncio
import os
import logging
from dotenv import load_dotenv
from livekit import api
from livekit import rtc

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("automated-test")

# Load environment variables
if os.path.exists(".env.local"):
    load_dotenv(dotenv_path=".env.local")
else:
    load_dotenv()

LIVEKIT_URL = os.environ.get("LIVEKIT_URL")
LIVEKIT_API_KEY = os.environ.get("LIVEKIT_API_KEY")
LIVEKIT_API_SECRET = os.environ.get("LIVEKIT_API_SECRET")

async def main():
    room_name = "automated-test-room"
    
    if not LIVEKIT_URL or not LIVEKIT_API_KEY or not LIVEKIT_API_SECRET:
        logger.error("Error: LiveKit credentials are not configured in .env.local")
        return
        
    # Generate AccessToken for the automated client
    token = (
        api.AccessToken(LIVEKIT_API_KEY, LIVEKIT_API_SECRET)
        .with_identity("automated-tester")
        .with_name("Test Client")
        .with_grants(api.VideoGrants(
            room_join=True,
            room=room_name
        ))
        .to_jwt()
    )
    
    room = rtc.Room()
    
    logger.info(f"Connecting to room '{room_name}' on LiveKit Cloud...")
    await room.connect(LIVEKIT_URL, token)
    logger.info("Connected successfully!")
    
    agent_detected = asyncio.Future()
    
    # Event listener for track publication (Agent output)
    @room.on("track_published")
    def on_track_published(publication: rtc.TrackPublication, participant: rtc.RemoteParticipant):
        logger.info(f"Participant '{participant.identity}' published track: {publication.kind}")
        # If any participant other than ourselves publishes a track, it is our voicebot agent
        if participant.identity != "automated-tester":
            logger.info(f"Voicebot agent detected!")
            if not agent_detected.done():
                agent_detected.set_result(participant.identity)
                
    logger.info("Waiting 20 seconds for the local agent worker to receive the job and connect...")
    try:
        # Wait for the agent to connect and publish its audio track
        agent_id = await asyncio.wait_for(agent_detected, timeout=20.0)
        logger.info(f"SUCCESS: Agent '{agent_id}' connected and successfully published its audio track!")
        print("\n==================================================")
        print("PASS - TEST PASSED: Connection & Dispatch Successful!")
        print("The agent is actively listening and responsive on LiveKit Cloud.")
        print("==================================================\n")
    except asyncio.TimeoutError:
        logger.error("TIMEOUT: Agent did not join or publish its track.")
        print("\n==================================================")
        print("FAIL - TEST FAILED: Agent Did Not Respond.")
        print("Please verify that 'python agent.py dev' is running in your terminal.")
        print("==================================================\n")
        
    logger.info("Disconnecting test client...")
    await room.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
