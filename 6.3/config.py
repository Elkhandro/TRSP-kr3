
import os
from enum import Enum

from dotenv import load_dotenv


load_dotenv()


class AppMode(str, Enum):
    
    DEV = "DEV"
    PROD = "PROD"


def get_mode() -> AppMode:
   
    raw = os.getenv("MODE", "DEV").upper()
    if raw not in AppMode._value2member_map_:
        raise ValueError(
            f"Недопустимое значение MODE='{raw}'. Допустимые: DEV, PROD"
        )
    return AppMode(raw)



MODE = get_mode()
DOCS_USER = os.getenv("DOCS_USER", "admin")
DOCS_PASSWORD = os.getenv("DOCS_PASSWORD", "admin")
