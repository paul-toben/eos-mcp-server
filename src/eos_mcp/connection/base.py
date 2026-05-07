"""Abstract interface for Eos console communication."""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Callable, Any
from enum import Enum


class ConnectionState(Enum):
    """Connection state enumeration."""
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    SYNCHRONIZED = "synchronized"
    ERROR = "error"


class EosConnection(ABC):
    """Abstract interface for Eos console communication.

    This interface defines the contract that any Eos connection implementation
    must fulfill, allowing swapping between python-osc and EosSyncLib without
    changing business logic.
    """

    @abstractmethod
    async def connect(self, host: str, port: int) -> bool:
        """Connect to Eos console.

        Args:
            host: IP address of Eos console
            port: OSC port number (typically 3032)

        Returns:
            True if connection successful, False otherwise
        """
        pass

    @abstractmethod
    async def disconnect(self) -> None:
        """Disconnect from Eos console."""
        pass

    @abstractmethod
    def get_state(self) -> ConnectionState:
        """Get current connection state.

        Returns:
            Current ConnectionState
        """
        pass

    @abstractmethod
    async def get_show_info(self) -> Dict[str, Any]:
        """Get show metadata (name, version, etc.).

        Returns:
            Dictionary with show information
        """
        pass

    @abstractmethod
    async def get_cue_lists(self) -> List[Dict[str, Any]]:
        """Get all cue lists.

        Returns:
            List of cue list dictionaries
        """
        pass

    @abstractmethod
    async def get_cues(self, list_id: float) -> List[Dict[str, Any]]:
        """Get cues from a specific list.

        Args:
            list_id: Cue list number

        Returns:
            List of cue dictionaries with full detail
        """
        pass

    @abstractmethod
    async def get_cue_detail(self, list_id: float, cue_id: float) -> Dict[str, Any]:
        """Get detailed information about a specific cue.

        Args:
            list_id: Cue list number
            cue_id: Cue number

        Returns:
            Dictionary with cue details including channel data
        """
        pass

    @abstractmethod
    async def get_groups(self) -> List[Dict[str, Any]]:
        """Get all groups.

        Returns:
            List of group dictionaries
        """
        pass

    @abstractmethod
    async def get_group_detail(self, group_id: float) -> Dict[str, Any]:
        """Get detailed information about a specific group.

        Args:
            group_id: Group number

        Returns:
            Dictionary with group details including channels
        """
        pass

    @abstractmethod
    async def get_patch(self) -> List[Dict[str, Any]]:
        """Get patch information.

        Returns:
            List of patch/channel dictionaries
        """
        pass

    @abstractmethod
    async def get_channel_info(self, channel: int) -> Dict[str, Any]:
        """Get information about a specific channel.

        Args:
            channel: Channel number

        Returns:
            Dictionary with channel patch and configuration
        """
        pass

    @abstractmethod
    async def get_presets(self, preset_type: str) -> List[Dict[str, Any]]:
        """Get presets of a specific type.

        Args:
            preset_type: Type of preset ('intensity', 'focus', 'color', 'beam')

        Returns:
            List of preset dictionaries
        """
        pass

    @abstractmethod
    async def get_preset_detail(self, preset_type: str, preset_id: float) -> Dict[str, Any]:
        """Get detailed information about a specific preset.

        Args:
            preset_type: Type of preset
            preset_id: Preset number

        Returns:
            Dictionary with preset details including channel data
        """
        pass

    @abstractmethod
    async def send_command(self, command: str, args: Dict[str, Any]) -> bool:
        """Send OSC command to Eos.

        Args:
            command: Command type (e.g., 'fire_cue', 'set_level')
            args: Command arguments

        Returns:
            True if command sent successfully, False otherwise
        """
        pass

    @abstractmethod
    def subscribe_updates(self, callback: Callable[[str, Dict], None]) -> None:
        """Subscribe to real-time updates from Eos.

        Args:
            callback: Function to call with (update_type, data) on updates
        """
        pass
