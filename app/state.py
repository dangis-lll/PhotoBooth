from enum import Enum, auto
from dataclasses import dataclass, field


class AppState(Enum):
    IDLE = auto()
    COUNTDOWN = auto()
    CAPTURING = auto()
    REVIEW = auto()
    COMPOSING = auto()
    PRINTING = auto()


@dataclass
class Session:
    photos: list[str] = field(default_factory=list)
    selected: list[str] = field(default_factory=list)
    composed_path: str = ""
    template_name: str = "2x2"
