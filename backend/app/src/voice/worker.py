import logging
from contextlib import AsyncExitStack
from uuid import UUID, uuid4

from livekit import agents, rtc
from livekit.agents import Agent, AgentServer, AgentSession, TurnHandlingOptions
from livekit.plugins import openai, silero

from src.core.config import settings
from src.voice.sessions import VoiceSession

logger = logging.getLogger(__name__)
server = AgentServer()


def validate_voice_settings() -> None:
    credentials = {
        "LIVEKIT_URL": settings.livekit_url,
        "LIVEKIT_API_KEY": settings.livekit_api_key,
        "LIVEKIT_API_SECRET": settings.livekit_api_secret,
    }
    missing = [
        name
        for name, value in credentials.items()
        if value is None or not value.get_secret_value().strip()
    ]
    if missing:
        raise ValueError(f"Missing LiveKit environment variables: {', '.join(missing)}")


@server.rtc_session()
async def my_agent(ctx: agents.JobContext) -> None:

    sessions: dict[str, VoiceSession] = {}

    resources = AsyncExitStack()
    shutting_down = False

    async def on_participant_connected(
        ctx: agents.JobContext, participant: rtc.RemoteParticipant
    ) -> None:
        if shutting_down:
            return
        _on_participant_connected(ctx, uuid4(), participant, sessions)

    ctx.add_participant_entrypoint(on_participant_connected)

    @ctx.room.on("participant_disconnected")
    def on_participant_disconnected(participant: rtc.RemoteParticipant) -> None:
        _on_participant_disconnected(participant, sessions)

    async def on_shutdown() -> None:
        nonlocal shutting_down
        if shutting_down:
            return
        shutting_down = True

        for voice_session in sessions.values():
            try:
                voice_session.close()
            except Exception:
                logger.exception("Failed to close a voice session")
        sessions.clear()
        try:
            await resources.aclose()
        except Exception:
            logger.exception("Failed to release voice resources")

    ctx.add_shutdown_callback(on_shutdown)

    try:
        await ctx.connect()
        if shutting_down:
            return

        stt = openai.STT(
            model="gpt-4o-mini-transcribe",
            language="pt",
            api_key=settings.openai_api_key.get_secret_value(),
        )
        resources.push_async_callback(stt.aclose)

        tts = openai.TTS(
            model="gpt-4o-mini-tts",
            voice="ash",
            api_key=settings.openai_api_key.get_secret_value(),
        )
        resources.push_async_callback(tts.aclose)

        session: AgentSession[None] = AgentSession(
            stt=stt,
            tts=tts,
            vad=silero.VAD.load(),
            turn_handling=TurnHandlingOptions(turn_detection="vad"),
        )

        async def close_agent_session() -> None:
            await session.aclose()
            # LiveKit can leave RoomIO attached when start() fails partway through.
            try:
                room_io = session.room_io
            except RuntimeError:
                return
            await room_io.aclose()

        resources.push_async_callback(close_agent_session)

        await session.start(
            room=ctx.room,
            agent=Agent(instructions="You are a helpful AI travel assistant."),
        )
    except BaseException:
        await on_shutdown()
        raise


def _on_participant_connected(
    ctx: agents.JobContext,
    thread_id: UUID,
    participant: rtc.RemoteParticipant,
    sessions: dict[str, VoiceSession],
) -> VoiceSession:
    existing_session = sessions.get(participant.identity)

    if existing_session and not existing_session.is_closed:
        return existing_session

    new_session = VoiceSession(
        room_name=ctx.room.name,
        participant_identity=participant.identity,
        thread_id=thread_id,
    )

    sessions[new_session.participant_identity] = new_session

    return new_session


def _on_participant_disconnected(
    participant: rtc.RemoteParticipant, sessions: dict[str, VoiceSession]
) -> None:
    session = sessions.pop(participant.identity, None)
    if session is None:
        return

    session.close()


if __name__ == "__main__":
    validate_voice_settings()
    agents.cli.run_app(server)
