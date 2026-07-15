import os
import re
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

DEFAULT_FILENAME_PATTERN = (
    r"^Wk(\d+)\s*\|\s*WC\s+(.+?)\s*\|\s*Mallow:SOS Brief$"
)


@dataclass(frozen=True)
class Settings:
    google_client_secret: Path
    google_token_path: Path
    section_heading: str
    filename_pattern: re.Pattern[str]
    output_dir: Path

    @classmethod
    def from_env(cls) -> "Settings":
        pattern_str = os.getenv("FILENAME_PATTERN", DEFAULT_FILENAME_PATTERN).strip()
        return cls(
            google_client_secret=Path(
                os.getenv("GOOGLE_CLIENT_SECRET", "credentials/client_secret.json")
            ),
            google_token_path=Path(
                os.getenv("GOOGLE_TOKEN_PATH", "credentials/token.json")
            ),
            section_heading=os.getenv("SECTION_HEADING", "WITS Update").strip(),
            filename_pattern=re.compile(pattern_str, re.IGNORECASE),
            output_dir=Path(os.getenv("OUTPUT_DIR", "output")),
        )
