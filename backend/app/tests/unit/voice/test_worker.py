import inspect
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
from uuid import UUID

import pytest

from src.voice import worker

pytestmark = pytest.mark.asyncio


class FakeAgentSession:
    def __init__(self):
        self.start = AsyncMock()
        self.aclose = AsyncMock()
        self.attached_room_io = None

    @property
    def room_io(self):
        if self.attached_room_io is None:
            raise RuntimeError("RoomIO is unavailable")
        return self.attached_room_io


@pytest.fixture
def voice_job(monkeypatch):
    on_disconnect = Mock()
    room = SimpleNamespace(name="travel-room", on=Mock(return_value=on_disconnect))
    ctx = SimpleNamespace(
        room=room,
        add_participant_entrypoint=Mock(),
        add_shutdown_callback=Mock(),
        connect=AsyncMock(),
    )
    stt = SimpleNamespace(aclose=AsyncMock())
    tts = SimpleNamespace(aclose=AsyncMock())
    agent_session = FakeAgentSession()
    monkeypatch.setattr(worker.openai, "STT", Mock(return_value=stt))
    monkeypatch.setattr(worker.openai, "TTS", Mock(return_value=tts))
    monkeypatch.setattr(worker.silero.VAD, "load", Mock())
    monkeypatch.setattr(worker, "AgentSession", Mock(return_value=agent_session))

    job = SimpleNamespace(
        ctx=ctx,
        agent_session=agent_session,
        stt=stt,
        tts=tts,
        opened=[],
    )
    connected = worker._on_participant_connected

    def record_connection(ctx, thread_id, participant, sessions):
        session = connected(ctx, thread_id, participant, sessions)
        job.sessions = sessions
        if session is not None:
            job.opened.append(session)
        return session

    monkeypatch.setattr(worker, "_on_participant_connected", record_connection)

    async def join(identity):
        entrypoint = ctx.add_participant_entrypoint.call_args.args[0]
        await entrypoint(ctx, SimpleNamespace(identity=identity))

    async def connect():
        for identity in ("alice", "bob", "carol"):
            await join(identity)

    job.join = join
    job.disconnect = lambda identity: on_disconnect.call_args.args[0](
        SimpleNamespace(identity=identity)
    )
    job.connect = connect
    return job


async def test_sessions_stay_open_until_the_job_shutdown_hook_runs(
    voice_job, monkeypatch
):
    ctx = voice_job.ctx

    async def connect():
        ctx.add_shutdown_callback.assert_called_once()
        assert inspect.iscoroutinefunction(ctx.add_shutdown_callback.call_args.args[0])
        await voice_job.connect()

    ctx.connect.side_effect = connect
    room_io = SimpleNamespace(aclose=AsyncMock())
    voice_job.agent_session.attached_room_io = room_io
    await worker.my_agent(ctx)
    voice_job.agent_session.start.assert_awaited_once()
    assert set(voice_job.sessions) == {"alice", "bob", "carol"}
    assert all(not session.is_closed for session in voice_job.opened)

    alice = voice_job.sessions["alice"]
    bob = voice_job.sessions["bob"]
    alice_thread = alice.thread_id
    assert isinstance(alice_thread, UUID)
    assert isinstance(bob.thread_id, UUID)
    assert alice_thread != bob.thread_id

    await voice_job.join("alice")
    assert voice_job.sessions["alice"] is alice
    assert not alice.is_closed
    assert alice.thread_id == alice_thread

    close_calls = [Mock(wraps=session.close) for session in voice_job.sessions.values()]
    for session, close in zip(voice_job.sessions.values(), close_calls, strict=True):
        monkeypatch.setattr(session, "close", close)
    for _ in range(2):
        voice_job.disconnect("alice")
        assert alice.is_closed
        assert set(voice_job.sessions) == {"bob", "carol"}
        assert all(not session.is_closed for session in voice_job.sessions.values())

    resources = (voice_job.stt, voice_job.tts, voice_job.agent_session, room_io)
    for resource in resources:
        resource.aclose.assert_not_awaited()

    shutdown = ctx.add_shutdown_callback.call_args.args[0]
    await shutdown()
    assert all(session.is_closed for session in voice_job.opened)
    assert voice_job.sessions == {}
    for resource in resources:
        resource.aclose.assert_awaited_once()
    await shutdown()
    await voice_job.join("late")

    assert all(session.is_closed for session in voice_job.opened)
    assert voice_job.sessions == {}
    for close in close_calls:
        close.assert_called_once()
    for resource in resources:
        resource.aclose.assert_awaited_once()


@pytest.mark.parametrize(
    "failed_phase", ["connect", "stt", "tts", "vad", "session", "start"]
)
async def test_startup_failure_closes_sessions_and_propagates_error(
    voice_job, failed_phase
):
    ctx = voice_job.ctx
    failure = RuntimeError("startup failed")

    async def connect():
        await voice_job.connect()
        if failed_phase == "connect":
            raise failure

    ctx.connect.side_effect = connect
    constructors = {
        "stt": worker.openai.STT,
        "tts": worker.openai.TTS,
        "vad": worker.silero.VAD.load,
        "session": worker.AgentSession,
    }
    if failed_phase in constructors:
        constructors[failed_phase].side_effect = failure
    room_io = SimpleNamespace(aclose=AsyncMock())

    async def start(**kwargs):
        voice_job.agent_session.attached_room_io = room_io
        raise failure

    if failed_phase == "start":
        voice_job.agent_session.start.side_effect = start

    with pytest.raises(RuntimeError) as raised:
        await worker.my_agent(ctx)

    assert raised.value is failure
    assert len(voice_job.opened) == 3
    assert all(session.is_closed for session in voice_job.opened)
    assert voice_job.sessions == {}
    if failed_phase == "tts":
        worker.openai.STT.assert_called_once()
        worker.openai.TTS.assert_called_once()
        worker.AgentSession.assert_not_called()

    resources = (
        (voice_job.stt, int(failed_phase in {"tts", "vad", "session", "start"})),
        (voice_job.tts, int(failed_phase in {"vad", "session", "start"})),
        (voice_job.agent_session, int(failed_phase == "start")),
        (room_io, int(failed_phase == "start")),
    )
    for resource, close_count in resources:
        assert resource.aclose.await_count == close_count

    shutdown = ctx.add_shutdown_callback.call_args.args[0]
    await shutdown()
    await shutdown()
    for resource, close_count in resources:
        assert resource.aclose.await_count == close_count
