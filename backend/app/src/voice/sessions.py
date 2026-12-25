
from dataclasses import dataclass, field
from uuid import UUID, uuid4



@dataclass
class VoiceSession:
    room_name: str 
    participant_identity: str
    thread_id: UUID = field(default_factory=uuid4)
    is_closed: bool = False


    def close(self) -> None:
        
        if self.is_closed is True:
            return

        self.is_closed = True


