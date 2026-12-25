from uuid import UUID
from dataclasses import dataclass



@dataclass
class VoiceSession:
    room_name: str 
    participant_identity: str
    thread_id: UUID 
    is_closed: bool = False


    def close(self) -> None:
        
        if self.is_closed is True:
            return

        self.is_closed = True


