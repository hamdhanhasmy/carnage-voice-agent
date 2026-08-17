import os
import random
import json
import logging
from http.server import SimpleHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
from pathlib import Path
from dotenv import load_dotenv
from livekit import api

# Load environment variables from .env.local first, fallback to .env
if os.path.exists(".env.local"):
    load_dotenv(dotenv_path=".env.local")
else:
    load_dotenv()

LIVEKIT_API_KEY = os.environ.get("LIVEKIT_API_KEY")
LIVEKIT_API_SECRET = os.environ.get("LIVEKIT_API_SECRET")
LIVEKIT_URL = os.environ.get("LIVEKIT_URL")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("token-server")

class CarnageSupportHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed_url = urlparse(self.path)
        path = parsed_url.path
        
        # Endpoint: Generate Connection Token
        if path == "/api/token":
            if not LIVEKIT_API_KEY or not LIVEKIT_API_SECRET:
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(json.dumps({
                    "error": "LiveKit credentials not configured. Please fill LIVEKIT_API_KEY and LIVEKIT_API_SECRET in your .env.local file."
                }).encode())
                logger.error("LiveKit credentials missing in environment variables.")
                return
            
            # Read or generate parameters
            query_params = parse_qs(parsed_url.query)
            room_name = query_params.get("room", ["carnage-support-room"])[0]
            identity = f"customer-{random.randint(1000, 9999)}"
            
            try:
                # Generate LiveKit AccessToken
                token = (
                    api.AccessToken(LIVEKIT_API_KEY, LIVEKIT_API_SECRET)
                    .with_identity(identity)
                    .with_name("Carnage Guest")
                    .with_grants(api.VideoGrants(
                        room_join=True,
                        room=room_name
                    ))
                    .to_jwt()
                )
                
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(json.dumps({
                    "token": token, 
                    "url": LIVEKIT_URL,
                    "room": room_name,
                    "identity": identity
                }).encode())
                logger.info(f"Generated AccessToken for Room: {room_name}, Identity: {identity}")
            except Exception as e:
                logger.error(f"Failed to generate AccessToken: {e}")
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(json.dumps({"error": str(e)}).encode())
            return
        
        # Route: Serve index.html
        if path == "/" or path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            index_path = Path(__file__).parent / "index.html"
            with open(index_path, "r", encoding="utf-8") as f:
                self.wfile.write(f.read().encode())
            return
            
        # Route: Serve styles.css
        if path == "/styles.css":
            self.send_response(200)
            self.send_header("Content-Type", "text/css")
            self.end_headers()
            css_path = Path(__file__).parent / "styles.css"
            with open(css_path, "r", encoding="utf-8") as f:
                self.wfile.write(f.read().encode())
            return
            
        # Default: 404 Not Found (Prevent directory traversal / private key exposure)
        self.send_response(404)
        self.end_headers()
        self.wfile.write(b"Not Found")

def run(port=8000):
    server_address = ('', port)
    httpd = HTTPServer(server_address, CarnageSupportHandler)
    logger.info(f"Carnage Support Web Server running at: http://localhost:{port}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        logger.info("Stopping web server...")
        httpd.server_close()

if __name__ == "__main__":
    run()
