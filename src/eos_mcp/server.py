"""Main MCP server entry point for Eos lighting control."""

import asyncio
import logging
import sys
from contextlib import asynccontextmanager
from typing import Optional

from mcp.server.fastmcp import FastMCP

from .connection.tcp_osc import TcpOscConnection
from .state.manager import StateManager
from .utils.config import load_config
from .utils.logging import setup_logging


# Global instances
_connection: Optional[TcpOscConnection] = None
_state_manager: Optional[StateManager] = None
_logger: Optional[logging.Logger] = None


@asynccontextmanager
async def server_lifespan():
    """Manage server lifecycle: startup and shutdown."""
    global _connection, _state_manager, _logger

    # Load configuration
    config = load_config()

    # Setup logging
    _logger = setup_logging(config.get("log_level", "INFO"))
    _logger.info("Eos MCP Server starting...")

    # Initialize connection
    _connection = TcpOscConnection()
    _state_manager = StateManager(_connection)

    # Auto-connect if configured
    if config.get("auto_connect"):
        host = config.get("eos_host", "127.0.0.1")
        port = config.get("eos_port", 3032)
        _logger.info(f"Auto-connecting to Eos at {host}:{port}")

        try:
            success = await _connection.connect(host, port)
            if success:
                _logger.info("Connected to Eos, starting initial sync...")
                await _state_manager.initial_sync(timeout=config.get("sync_timeout", 30))
                _logger.info("Initial sync complete")
            else:
                _logger.warning("Failed to auto-connect to Eos")
        except Exception as e:
            _logger.error(f"Error during auto-connect: {e}")

    yield  # Server is running

    # Cleanup on shutdown
    _logger.info("Eos MCP Server shutting down...")
    if _connection:
        await _connection.disconnect()
    _logger.info("Shutdown complete")


# Create FastMCP server instance (without lifespan for now)
mcp = FastMCP("eos-lighting-control")

# Initialize at module level
config = load_config()
_logger = setup_logging(config.get("log_level", "INFO"))
_logger.info("Eos MCP Server initializing...")

_connection = TcpOscConnection()
_state_manager = StateManager(_connection)


def get_connection() -> TcpOscConnection:
    """Get global connection instance.

    Returns:
        TcpOscConnection instance
    """
    if _connection is None:
        raise RuntimeError("Connection not initialized")
    return _connection


def get_state_manager() -> StateManager:
    """Get global state manager instance.

    Returns:
        StateManager instance
    """
    if _state_manager is None:
        raise RuntimeError("State manager not initialized")
    return _state_manager


# Set global references for MCP components
from .mcp import set_globals
set_globals(mcp, get_connection, get_state_manager)

# Import MCP interface modules to register tools, resources, and prompts
# This must come AFTER set_globals is called
from .mcp import tools, resources, prompts  # noqa: F401


def main():
    """Main entry point for the server."""
    try:
        mcp.run(transport="stdio")
    except KeyboardInterrupt:
        print("\nShutdown requested by user", file=sys.stderr)
    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
