"""Python-OSC implementation of Eos connection interface."""

import asyncio
import logging
from typing import Dict, List, Optional, Callable, Any
from pythonosc import udp_client, osc_server, dispatcher
from threading import Thread

from .base import EosConnection, ConnectionState


logger = logging.getLogger(__name__)


class PythonOSCConnection(EosConnection):
    """Eos connection implementation using python-osc library."""

    def __init__(self):
        """Initialize OSC connection."""
        self._state = ConnectionState.DISCONNECTED
        self._client: Optional[udp_client.SimpleUDPClient] = None
        self._server: Optional[osc_server.ThreadingOSCUDPServer] = None
        self._server_thread: Optional[Thread] = None
        self._dispatcher = dispatcher.Dispatcher()
        self._callbacks: List[Callable[[str, Dict], None]] = []
        self._data_cache: Dict[str, Any] = {}
        self._setup_dispatcher()

    def _setup_dispatcher(self):
        """Set up OSC message dispatcher with handlers."""
        # Catch-all handler to capture all OSC messages
        self._dispatcher.set_default_handler(self._handle_osc_message)

    def _handle_osc_message(self, address: str, *args):
        """Handle incoming OSC message.

        Args:
            address: OSC address path
            *args: OSC message arguments
        """
        logger.debug(f"Received OSC: {address} {args}")

        # Parse and cache the data
        self._parse_and_cache(address, args)

        # Notify subscribers
        for callback in self._callbacks:
            try:
                callback(address, {"address": address, "args": args})
            except Exception as e:
                logger.error(f"Error in update callback: {e}")

    def _parse_and_cache(self, address: str, args: tuple):
        """Parse OSC message and update cache.

        Args:
            address: OSC address path
            args: OSC message arguments
        """
        # Store raw OSC data indexed by address
        self._data_cache[address] = args

        # Parse common patterns
        parts = address.split("/")

        # Show name: /eos/out/show/name
        if len(parts) >= 4 and parts[1:4] == ["eos", "out", "show"]:
            if "show" not in self._data_cache:
                self._data_cache["show"] = {}
            if parts[4] == "name" and args:
                self._data_cache["show"]["name"] = args[0]

        # Active cue: /eos/out/active/cue/{list}/{cue}
        elif len(parts) >= 6 and parts[1:5] == ["eos", "out", "active", "cue"]:
            if "active_cue" not in self._data_cache:
                self._data_cache["active_cue"] = {}
            list_id = parts[5]
            if len(parts) > 6:
                cue_id = parts[6]
                self._data_cache["active_cue"][f"{list_id}/{cue_id}"] = args

        # Cue lists: /eos/out/cue/{list}/{cue}/...
        elif len(parts) >= 5 and parts[1:4] == ["eos", "out", "cue"]:
            if "cues" not in self._data_cache:
                self._data_cache["cues"] = {}
            list_id = parts[4]
            if list_id not in self._data_cache["cues"]:
                self._data_cache["cues"][list_id] = {}

            if len(parts) > 5:
                cue_id = parts[5]
                cue_key = f"{list_id}/{cue_id}"
                if cue_key not in self._data_cache["cues"][list_id]:
                    self._data_cache["cues"][list_id][cue_key] = {}

                # Parse cue properties
                if len(parts) > 6:
                    property_name = "/".join(parts[6:])
                    self._data_cache["cues"][list_id][cue_key][property_name] = args

        # Groups: /eos/out/group/{group}/...
        elif len(parts) >= 5 and parts[1:4] == ["eos", "out", "group"]:
            if "groups" not in self._data_cache:
                self._data_cache["groups"] = {}
            group_id = parts[4]
            if group_id not in self._data_cache["groups"]:
                self._data_cache["groups"][group_id] = {}

            if len(parts) > 5:
                property_name = "/".join(parts[5:])
                self._data_cache["groups"][group_id][property_name] = args

        # Patch: /eos/out/patch/{channel}/...
        elif len(parts) >= 5 and parts[1:4] == ["eos", "out", "patch"]:
            if "patch" not in self._data_cache:
                self._data_cache["patch"] = {}
            channel_id = parts[4]
            if channel_id not in self._data_cache["patch"]:
                self._data_cache["patch"][channel_id] = {}

            if len(parts) > 5:
                property_name = "/".join(parts[5:])
                self._data_cache["patch"][channel_id][property_name] = args

        # Presets: /eos/out/preset/{type}/{preset}/...
        elif len(parts) >= 6 and parts[1:4] == ["eos", "out", "preset"]:
            if "presets" not in self._data_cache:
                self._data_cache["presets"] = {}
            preset_type = parts[4]
            if preset_type not in self._data_cache["presets"]:
                self._data_cache["presets"][preset_type] = {}

            preset_id = parts[5]
            if preset_id not in self._data_cache["presets"][preset_type]:
                self._data_cache["presets"][preset_type][preset_id] = {}

            if len(parts) > 6:
                property_name = "/".join(parts[6:])
                self._data_cache["presets"][preset_type][preset_id][property_name] = args

    async def connect(self, host: str, port: int) -> bool:
        """Connect to Eos console.

        Args:
            host: IP address of Eos console
            port: OSC port (typically 3032)

        Returns:
            True if connection successful
        """
        try:
            logger.info(f"Connecting to Eos at {host}:{port}")
            self._state = ConnectionState.CONNECTING

            # Create UDP client for sending
            self._client = udp_client.SimpleUDPClient(host, port)

            # Create UDP server for receiving (on port+1 to avoid conflicts)
            receive_port = port + 1
            self._server = osc_server.ThreadingOSCUDPServer(
                ("0.0.0.0", receive_port), self._dispatcher
            )

            # Start server in background thread
            self._server_thread = Thread(target=self._server.serve_forever, daemon=True)
            self._server_thread.start()

            logger.info(f"OSC server listening on port {receive_port}")

            # Subscribe to Eos updates
            self._client.send_message("/eos/subscribe", 1)

            # Request initial show data
            await self._request_initial_data()

            self._state = ConnectionState.CONNECTED
            logger.info("Successfully connected to Eos")
            return True

        except Exception as e:
            logger.error(f"Failed to connect to Eos: {e}")
            self._state = ConnectionState.ERROR
            return False

    async def _request_initial_data(self):
        """Request initial show data from Eos."""
        try:
            logger.info("Requesting initial show data from Eos...")

            # Request show information
            self._client.send_message("/eos/get/show/name", [])
            logger.debug("Sent: /eos/get/show/name")

            # Try different patterns to request cue lists
            for list_id in [1]:  # Just try list 1 first
                self._client.send_message(f"/eos/get/cue/{list_id}/count", [])
                logger.debug(f"Sent: /eos/get/cue/{list_id}/count")

                self._client.send_message(f"/eos/get/cue/{list_id}/list", [])
                logger.debug(f"Sent: /eos/get/cue/{list_id}/list")

                # Try first few cues
                for cue_num in [1, 2, 3, 4, 5]:
                    self._client.send_message(f"/eos/get/cue/{list_id}/{cue_num}", [])
                    logger.debug(f"Sent: /eos/get/cue/{list_id}/{cue_num}")

            # Request groups
            self._client.send_message("/eos/get/group/count", [])
            self._client.send_message("/eos/get/group/list", [])
            for group_id in [1, 2, 3]:
                self._client.send_message(f"/eos/get/group/{group_id}", [])

            # Request patch
            self._client.send_message("/eos/get/patch/count", [])
            self._client.send_message("/eos/get/patch/list", [])
            for chan in [1, 2, 3, 4, 5]:
                self._client.send_message(f"/eos/get/chan/{chan}", [])
                self._client.send_message(f"/eos/get/patch/{chan}", [])

            # Give console time to respond
            await asyncio.sleep(2)

            logger.info("Finished requesting initial show data")

        except Exception as e:
            logger.error(f"Error requesting initial data: {e}")

    async def disconnect(self) -> None:
        """Disconnect from Eos console."""
        try:
            logger.info("Disconnecting from Eos")

            # Unsubscribe from updates
            if self._client:
                self._client.send_message("/eos/subscribe", 0)

            # Stop server
            if self._server:
                self._server.shutdown()
                self._server = None

            if self._server_thread:
                self._server_thread.join(timeout=2)
                self._server_thread = None

            self._client = None
            self._state = ConnectionState.DISCONNECTED
            logger.info("Disconnected from Eos")

        except Exception as e:
            logger.error(f"Error during disconnect: {e}")

    def get_state(self) -> ConnectionState:
        """Get current connection state."""
        return self._state

    async def get_show_info(self) -> Dict[str, Any]:
        """Get show metadata."""
        return self._data_cache.get("show", {})

    async def get_cue_lists(self) -> List[Dict[str, Any]]:
        """Get all cue lists."""
        cue_lists = []
        cues_data = self._data_cache.get("cues", {})

        for list_id, cues in cues_data.items():
            cue_lists.append({
                "list_id": float(list_id),
                "cue_count": len(cues),
                "cues": list(cues.keys())
            })

        return cue_lists

    async def get_cues(self, list_id: float) -> List[Dict[str, Any]]:
        """Get cues from a specific list."""
        cues_data = self._data_cache.get("cues", {})
        list_key = str(int(list_id)) if list_id == int(list_id) else str(list_id)

        if list_key not in cues_data:
            return []

        cues = []
        for cue_key, cue_data in cues_data[list_key].items():
            cue_number = float(cue_key.split("/")[1])
            cues.append({
                "list_id": list_id,
                "cue_number": cue_number,
                "data": cue_data
            })

        return sorted(cues, key=lambda x: x["cue_number"])

    async def get_cue_detail(self, list_id: float, cue_id: float) -> Dict[str, Any]:
        """Get detailed information about a specific cue."""
        cues_data = self._data_cache.get("cues", {})
        list_key = str(int(list_id)) if list_id == int(list_id) else str(list_id)

        if list_key not in cues_data:
            return {}

        cue_key = f"{list_key}/{cue_id}"
        return cues_data[list_key].get(cue_key, {})

    async def get_groups(self) -> List[Dict[str, Any]]:
        """Get all groups."""
        groups = []
        groups_data = self._data_cache.get("groups", {})

        for group_id, group_data in groups_data.items():
            groups.append({
                "group_id": float(group_id),
                "data": group_data
            })

        return sorted(groups, key=lambda x: x["group_id"])

    async def get_group_detail(self, group_id: float) -> Dict[str, Any]:
        """Get detailed information about a specific group."""
        groups_data = self._data_cache.get("groups", {})
        group_key = str(int(group_id)) if group_id == int(group_id) else str(group_id)

        return groups_data.get(group_key, {})

    async def get_patch(self) -> List[Dict[str, Any]]:
        """Get patch information."""
        patch_list = []
        patch_data = self._data_cache.get("patch", {})

        for channel_id, channel_data in patch_data.items():
            patch_list.append({
                "channel": int(channel_id),
                "data": channel_data
            })

        return sorted(patch_list, key=lambda x: x["channel"])

    async def get_channel_info(self, channel: int) -> Dict[str, Any]:
        """Get information about a specific channel."""
        patch_data = self._data_cache.get("patch", {})
        return patch_data.get(str(channel), {})

    async def get_presets(self, preset_type: str) -> List[Dict[str, Any]]:
        """Get presets of a specific type."""
        presets = []
        presets_data = self._data_cache.get("presets", {})

        if preset_type not in presets_data:
            return []

        for preset_id, preset_data in presets_data[preset_type].items():
            presets.append({
                "preset_type": preset_type,
                "preset_id": float(preset_id),
                "data": preset_data
            })

        return sorted(presets, key=lambda x: x["preset_id"])

    async def get_preset_detail(self, preset_type: str, preset_id: float) -> Dict[str, Any]:
        """Get detailed information about a specific preset."""
        presets_data = self._data_cache.get("presets", {})

        if preset_type not in presets_data:
            return {}

        preset_key = str(int(preset_id)) if preset_id == int(preset_id) else str(preset_id)
        return presets_data[preset_type].get(preset_key, {})

    async def send_command(self, command: str, args: Dict[str, Any]) -> bool:
        """Send OSC command to Eos.

        Args:
            command: Command type
            args: Command arguments

        Returns:
            True if successful
        """
        if not self._client:
            logger.error("Cannot send command: not connected")
            return False

        try:
            # Map command types to OSC addresses
            if command == "fire_cue":
                list_id = args["list"]
                cue_id = args["cue"]
                self._client.send_message(f"/eos/cue/{list_id}/{cue_id}/fire", [])

            elif command == "go_to_cue":
                list_id = args["list"]
                cue_id = args["cue"]
                self._client.send_message(f"/eos/cue/{list_id}/{cue_id}", [])

            elif command == "stop":
                list_id = args["list"]
                self._client.send_message(f"/eos/cue/{list_id}/stop", [])

            elif command == "set_level":
                channel = args["channel"]
                level = args["level"]
                self._client.send_message(f"/eos/chan/{channel}", [level])

            elif command == "update_label":
                entity_type = args.get("type", "cue")
                if entity_type == "cue":
                    list_id = args["list"]
                    cue_id = args["cue"]
                    label = args["label"]
                    self._client.send_message(f"/eos/cue/{list_id}/{cue_id}/label", [label])

            elif command == "record_cue":
                list_id = args["list"]
                cue_id = args["cue"]
                self._client.send_message(f"/eos/newcmd", [f"record cue {list_id}/{cue_id}"])

            else:
                logger.warning(f"Unknown command type: {command}")
                return False

            logger.info(f"Sent command: {command} with args: {args}")
            return True

        except Exception as e:
            logger.error(f"Error sending command: {e}")
            return False

    def subscribe_updates(self, callback: Callable[[str, Dict], None]) -> None:
        """Subscribe to real-time updates."""
        self._callbacks.append(callback)
        logger.debug(f"Added update callback, total callbacks: {len(self._callbacks)}")
