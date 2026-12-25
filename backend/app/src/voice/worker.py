from livekit import agents
from livekit.agents.inference.llm import openai
from livekit.plugins import silero

from core.config import  settings
from livekit.agents import Agent, AgentServer, AgentSession, TurnHandlingOptions

server = AgentServer()


def validate_voice_settings():
    if settings.livekit_api_key == "" or settings.livekit_api_secret == "" or settings.livekit_url =="":
        raise ValueError("Livekit env not loaded")




@server.rtc_session()
async def my_agent(ctx: agents.JobContext) -> None:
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


if __name__ == "__main__":
    validate_voice_settings()
    agents.cli.run_app(server)