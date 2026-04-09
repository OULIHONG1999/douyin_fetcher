from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Optional


@dataclass
class FetchResult:
    success: bool
    input_text: str
    input_url: Optional[str]
    resolved_url: Optional[str]
    output_file: Optional[str]
    elapsed_ms: int
    error_code: Optional[str] = None
    error_message: Optional[str] = None

    def to_dict(self) -> dict:
        return asdict(self)
