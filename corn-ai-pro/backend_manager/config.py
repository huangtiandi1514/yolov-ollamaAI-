from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "backend_config.json"

@dataclass(frozen=True)
class ServiceConfig:
    name: str
    cwd: Path
    python: Path
    script: str
    host: str
    port: int
    health_url: str
    enabled: bool = True
    startup_timeout: int = 35


def load_services() -> list[ServiceConfig]:
    raw = json.loads(CONFIG_PATH.read_text(encoding="utf-8-sig"))
    result = []
    for item in raw["services"]:
        cwd = Path(os.path.expandvars(item["cwd"])).expanduser()
        cwd = (ROOT / cwd).resolve()
        interpreter = os.path.expandvars(item["python"])
        if interpreter in ("${CORN_PYTHON}", "${WEB_PYTHON}"):
            interpreter = sys.executable
        python = Path(interpreter).expanduser()
        result.append(ServiceConfig(
            name=item["name"], cwd=cwd, python=python, script=item["script"],
            host=item.get("host", "127.0.0.1"), port=int(item["port"]),
            health_url=item["health_url"], enabled=bool(item.get("enabled", True)),
            startup_timeout=int(item.get("startup_timeout", 35)),
        ))
    return result
