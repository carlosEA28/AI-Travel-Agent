from uuid import UUID

from livekit import agents, rtc
from livekit.agents.inference.llm import openai
from livekit.plugins import silero
from openai.types.chat.chat_completion_audio_param import Voice

from core.config import  settings
from livekit.agents import Agent, AgentServer, AgentSession, TurnHandlingOptions

from voice.sessions import VoiceSession

server = AgentServer()


def validate_voice_settings():
    if settings.livekit_api_key == "" or settings.livekit_api_secret == "" or settings.livekit_url =="":
        raise ValueError("Livekit env not loaded")




@server.rtc_session()
async def my_agent(ctx: agents.JobContext) -> None:


    sessions: dict[str, VoiceSession] = {}

    session = AgentSession(
        stt=openai.STT(
            model="gpt-4o-mini-transcribe",
            language="pt",
            api_key=settings.openai_api_key.get_secret_value(),
        ),
        tts=openai.TTS(
            model="gpt-4o-mini-tts",
            voice="ash",
            api_key=settings.openai_api_key.get_secret_value(),
        ),
        vad=silero.VAD.load(),
        turn_handling=TurnHandlingOptions(
            turn_detection="vad",
        ),
    )

    await session.start(
        room=ctx.room,
        agent=Agent(
            instructions="You are a helpful AI travel assistant."
        ),
    )

def _on_participant_connected(ctx: agents.JobContext, thread_id: UUID, participant: rtc.RemoteParticipant, sessions: dict[str, VoiceSession]) -> VoiceSession | None:
    existing_session = sessions.get(participant.identity)

    if existing_session and existing_session.is_closed:
        return existing_session 
    
    new_session = VoiceSession(
        room_name=ctx.room.name,
        participant_identity=participant.identity,
        thread_id=thread_id
    )

    sessions[new_session.participant_identity] = new_session

    return new_session

def _on_participant_disconnected(participant: rtc.RemoteParticipant, sessions: dict[str, VoiceSession]):
    
    session = sessions.pop(participant.identity, None)
    if session is None:
        return

    session.close()


if __name__ == "__main__":
    validate_voice_settings()
    agents.cli.run_app(server)
    