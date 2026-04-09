from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Logger:
    quiet: bool = False

    def info(self, msg: str) -> None:
        if not self.quiet:
            print(msg, flush=True)

    def error(self, msg: str) -> None:
        print(msg, flush=True)
