from fastapi import FastAPI, WebSocket
from agents import BudgetAwarePlannerAgent
from google.adk.runners import Runner
from google.adk.sessions import DatabaseSessionService
from google.genai.types import Content, Part
import json
import logging
import os
from pathlib import Path
import sqlite3

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# 1. Initialize the custom ADK agent from agents.py
agent = BudgetAwarePlannerAgent(name="LiveBudgetPlanner")

# 2. Set up ADK Session Service for state management
# Used to hold state across agent steps (budget, itinerary)
SESSIONS_DIR = Path(os.path.expanduser("~")) / ".adk" / "sessions"
os.makedirs(SESSIONS_DIR, exist_ok=True)
DB_FILE = SESSIONS_DIR / "backend_sessions.db"
SESSION_URL = f"sqlite:///{DB_FILE}"

session_service = DatabaseSessionService(db_url=SESSION_URL)
runner = Runner(
    agent=agent,
    session_service=session_service,
    app_name=agent.name
)

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    logger.info("New WebSocket connection accepted")
    
    # Listen for the initial setup message from the Chrome extension
    try:
        setup_msg_raw = await websocket.receive_text()
        setup_msg = json.loads(setup_msg_raw)
        logger.info(f"Received setup message: {setup_msg}")
    except Exception as e:
        logger.error(f"Error receiving setup message: {e}")
        return

    # Create a unique session ID for this WebSocket connection
    user_id = "browser_user"
    session_id = f"{user_id}_ws_session"
    
    # Ensure session exists
    session = await session_service.get_session(
        app_name=agent.name, user_id=user_id, session_id=session_id
    )
    if session is None:
        session = await session_service.create_session(
            app_name=agent.name, user_id=user_id, session_id=session_id
        )

    while True:
        try:
            # Receive the audio/text chunks from extension
            data = await websocket.receive_text()
            payload = json.loads(data)
            
            # The extension streams realtime_input payload. 
            # In a full audio implementation, we'd transcribe the base64 audio chunk here.
            # Here we expect the client to send "text" for simplicity, or default if missing.
            user_text = payload.get("realtime_input", {}).get("text", "Plan a $500 trip.")
            logger.info(f"User input parsed as: {user_text}")

            # Run the agent asynchronously based on the user's input
            final_response_text = ""
            logger.info("Running ADK agent...")
            
            # Execute the Runner
            async for event in runner.run_async(
                user_id=session.user_id,
                session_id=session.id,
                new_message=Content(parts=[Part(text=user_text)], role="user")
            ):
                if not event.content:
                    continue
                    
                for part in event.content.parts:
                    if hasattr(part, "text") and part.text:
                        logger.info(f"Agent partial text: {part.text}")
                        final_response_text += part.text
            
            # Turn result back into the format the extension expects
            # The Chrome extension is parsing this: data.serverContent.modelTurn.parts[0].text
            response_payload = {
                "serverContent": {
                    "modelTurn": {
                        "parts": [{"text": final_response_text}]
                    }
                }
            }
            logger.info(f"Sending response payload back to extension")
            await websocket.send_json(response_payload)
            
        except sqlite3.OperationalError as e:
            logger.error(f"SQLite operational error : {e}")
            break
        except Exception as e:
            logger.error(f"Connection closed or error occurred during processing: {e}")
            break

if __name__ == "__main__":
    import uvicorn
    port = int(os.environ.get("PORT", 8080))
    logger.info(f"Starting server on 0.0.0.0:{port}")
    uvicorn.run(app, host="0.0.0.0", port=port)
