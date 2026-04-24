from __future__ import annotations

import os
from dotenv import load_dotenv

load_dotenv()


def get_env(key: str, default: str = "") -> str:
    return os.getenv(key, default)


def get_env_float(key: str, default: float = 0.0) -> float:
    return float(os.getenv(key, str(default)))


def get_env_bool(key: str, default: bool = False) -> bool:
    return os.getenv(key, str(default)).lower() in ("true", "1", "yes")


# API Keys
CLAUDE_API_KEY: str = get_env("CLAUDE_API_KEY")
OPENAI_API_KEY: str = get_env("OPENAI_API_KEY")
QWEN_API_KEY: str = get_env("QWEN_API_KEY")
QWEN_MODEL: str = get_env("QWEN_MODEL", "qwen-vl-max")

# Defaults
DEFAULT_VISION_MODEL: str = get_env("DEFAULT_VISION_MODEL", "claude")
PADDLE_OCR_LANG: str = get_env("PADDLE_OCR_LANG", "ch")
PADDLE_USE_GPU: bool = get_env_bool("PADDLE_USE_GPU", False)
DEFAULT_SLIDE_WIDTH: float = get_env_float("DEFAULT_SLIDE_WIDTH", 13.33)
DEFAULT_SLIDE_HEIGHT: float = get_env_float("DEFAULT_SLIDE_HEIGHT", 7.5)
