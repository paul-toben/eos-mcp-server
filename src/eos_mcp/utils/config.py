"""Configuration management from environment variables."""

import os
from typing import Any, Dict
from dotenv import load_dotenv


def load_config() -> Dict[str, Any]:
    """Load configuration from environment variables.

    Loads from .env file if present, then reads environment variables.

    Returns:
        Dictionary with configuration values
    """
    # Load .env file if it exists
    load_dotenv()

    return {
        "eos_host": os.getenv("EOS_HOST", "127.0.0.1"),
        "eos_port": int(os.getenv("EOS_PORT", "3032")),
        "auto_connect": os.getenv("EOS_AUTO_CONNECT", "false").lower() == "true",
        "reconnect_delay": int(os.getenv("EOS_RECONNECT_DELAY", "5")),
        "sync_timeout": int(os.getenv("EOS_SYNC_TIMEOUT", "30")),
        "log_level": os.getenv("LOG_LEVEL", "INFO"),
    }
