"""Tests for connection implementations."""

import pytest
from eos_mcp.connection.base import EosConnection, ConnectionState
from eos_mcp.connection.python_osc import PythonOSCConnection


class TestConnectionInterface:
    """Test the abstract connection interface."""

    def test_connection_state_enum(self):
        """Test ConnectionState enum values."""
        assert ConnectionState.DISCONNECTED.value == "disconnected"
        assert ConnectionState.CONNECTING.value == "connecting"
        assert ConnectionState.CONNECTED.value == "connected"
        assert ConnectionState.SYNCHRONIZED.value == "synchronized"
        assert ConnectionState.ERROR.value == "error"


class TestPythonOSCConnection:
    """Test Python-OSC connection implementation."""

    def test_initialization(self):
        """Test connection initialization."""
        conn = PythonOSCConnection()
        assert conn.get_state() == ConnectionState.DISCONNECTED
        assert conn._client is None
        assert conn._server is None

    @pytest.mark.asyncio
    async def test_disconnect_when_not_connected(self):
        """Test disconnecting when not connected."""
        conn = PythonOSCConnection()
        await conn.disconnect()  # Should not raise
        assert conn.get_state() == ConnectionState.DISCONNECTED

    def test_subscribe_updates(self):
        """Test subscribing to updates."""
        conn = PythonOSCConnection()
        callback_called = []

        def callback(update_type, data):
            callback_called.append((update_type, data))

        conn.subscribe_updates(callback)
        assert len(conn._callbacks) == 1

    def test_parse_and_cache_show_name(self):
        """Test parsing show name from OSC."""
        conn = PythonOSCConnection()
        conn._parse_and_cache("/eos/out/show/name", ("Test Show",))

        assert "show" in conn._data_cache
        assert conn._data_cache["show"]["name"] == "Test Show"

    def test_parse_and_cache_cue_data(self):
        """Test parsing cue data from OSC."""
        conn = PythonOSCConnection()
        conn._parse_and_cache("/eos/out/cue/1/5/label", ("Scene 1",))

        assert "cues" in conn._data_cache
        assert "1" in conn._data_cache["cues"]
        assert "1/5" in conn._data_cache["cues"]["1"]
        assert conn._data_cache["cues"]["1"]["1/5"]["label"] == ("Scene 1",)

    @pytest.mark.asyncio
    async def test_get_empty_cue_lists(self):
        """Test getting cue lists when none cached."""
        conn = PythonOSCConnection()
        cue_lists = await conn.get_cue_lists()
        assert cue_lists == []

    @pytest.mark.asyncio
    async def test_get_cues_not_found(self):
        """Test getting cues from non-existent list."""
        conn = PythonOSCConnection()
        cues = await conn.get_cues(1.0)
        assert cues == []
