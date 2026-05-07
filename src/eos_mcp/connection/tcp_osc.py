"""TCP OSC implementation for Eos connection - matches EosSyncLib approach."""

import asyncio
import logging
import struct
from typing import Dict, List, Optional, Callable, Any
from pythonosc import osc_message_builder, osc_bundle_builder
from pythonosc.osc_message import OscMessage

from .base import EosConnection, ConnectionState


logger = logging.getLogger(__name__)


class TcpOscConnection(EosConnection):
    """Eos connection implementation using TCP OSC (like EosSyncLib).

    TCP OSC uses a 4-byte length prefix before each OSC packet.
    This matches Eos "Packet Length (v1.0)" mode.
    """

    def __init__(self):
        """Initialize TCP OSC connection."""
        self._state = ConnectionState.DISCONNECTED
        self._reader: Optional[asyncio.StreamReader] = None
        self._writer: Optional[asyncio.StreamWriter] = None
        self._callbacks: List[Callable[[str, Dict], None]] = []
        self._data_cache: Dict[str, Any] = {}
        self._receive_task: Optional[asyncio.Task] = None

    async def connect(self, host: str, port: int) -> bool:
        """Connect to Eos console via TCP.

        Args:
            host: IP address of Eos console
            port: TCP port (typically 3032)

        Returns:
            True if connection successful
        """
        try:
            logger.info(f"Connecting to Eos via TCP at {host}:{port}")
            self._state = ConnectionState.CONNECTING

            # Create TCP connection
            self._reader, self._writer = await asyncio.open_connection(host, port)

            logger.info("TCP connection established")

            # Start receiving task
            self._receive_task = asyncio.create_task(self._receive_loop())

            # Subscribe to Eos updates (with True argument)
            await self._send_osc_message("/eos/subscribe", [True])

            # Request initial show data
            await self._request_initial_data()

            self._state = ConnectionState.CONNECTED
            logger.info("Successfully connected to Eos via TCP OSC")
            return True

        except Exception as e:
            logger.error(f"Failed to connect to Eos: {e}")
            self._state = ConnectionState.ERROR
            return False

    async def _send_osc_message(self, address: str, args: List[Any] = None):
        """Send an OSC message over TCP with length prefix.

        Args:
            address: OSC address path
            args: List of arguments
        """
        if not self._writer:
            logger.error("Cannot send message: not connected")
            return

        try:
            # Build OSC message
            builder = osc_message_builder.OscMessageBuilder(address=address)
            if args:
                for arg in args:
                    if isinstance(arg, bool):
                        if arg:
                            builder.add_arg(True)
                        else:
                            builder.add_arg(False)
                    elif isinstance(arg, int):
                        builder.add_arg(arg, arg_type='i')
                    elif isinstance(arg, float):
                        builder.add_arg(arg, arg_type='f')
                    elif isinstance(arg, str):
                        builder.add_arg(arg, arg_type='s')
                    else:
                        builder.add_arg(arg)

            msg = builder.build()

            # Get OSC packet data
            dgram = msg.dgram

            # TCP OSC format: 4-byte length prefix + OSC data
            length = len(dgram)
            packet = struct.pack('>I', length) + dgram

            # Send packet
            self._writer.write(packet)
            await self._writer.drain()

            logger.debug(f"Sent TCP OSC: {address} {args}")

        except Exception as e:
            logger.error(f"Error sending OSC message: {e}")

    async def _receive_loop(self):
        """Receive and parse TCP OSC messages continuously."""
        logger.info("Starting TCP OSC receive loop")

        try:
            while self._reader and not self._reader.at_eof():
                # Read 4-byte length prefix
                length_bytes = await self._reader.readexactly(4)
                packet_length = struct.unpack('>I', length_bytes)[0]

                # Read OSC packet data
                packet_data = await self._reader.readexactly(packet_length)

                # Parse OSC message
                try:
                    # Try to parse as OSC message
                    msg = OscMessage(packet_data)
                    await self._handle_osc_message(msg.address, msg.params)
                except Exception as e:
                    logger.debug(f"Could not parse as single message: {e}")
                    # Might be a bundle, but for now just log

        except asyncio.CancelledError:
            logger.info("Receive loop cancelled")
        except Exception as e:
            logger.error(f"Error in receive loop: {e}")
            self._state = ConnectionState.ERROR

    async def _handle_osc_message(self, address: str, params: List[Any]):
        """Handle received OSC message.

        Args:
            address: OSC address path
            params: Message parameters
        """
        # Log all received messages at INFO level temporarily for debugging
        if "/eos/out/" in address:
            logger.info(f"📥 Received: {address} = {params}")
        else:
            logger.debug(f"Received TCP OSC: {address} {params}")

        # Parse and cache the data
        self._parse_and_cache(address, params)

        # Notify subscribers
        for callback in self._callbacks:
            try:
                callback(address, {"address": address, "params": params})
            except Exception as e:
                logger.error(f"Error in update callback: {e}")

    def _parse_and_cache(self, address: str, params: List[Any]):
        """Parse OSC message and update cache according to ETC OSC documentation format.

        Args:
            address: OSC address path
            params: Message parameters (first param is always index, second is UID, rest is data)
        """
        # Store raw OSC data indexed by address
        self._data_cache[address] = params

        # Parse address path
        parts = address.split("/")

        # Show name: /eos/out/show/name
        if address == "/eos/out/show/name" and params:
            if "show" not in self._data_cache:
                self._data_cache["show"] = {}
            self._data_cache["show"]["name"] = params[0]
            logger.info(f"Show name: {params[0]}")
            return

        # Count responses: /eos/out/get/<type>/count
        if address.endswith("/count") and len(params) > 0:
            count_value = params[0]
            if "/cuelist/count" in address:
                self._data_cache["_counts"] = self._data_cache.get("_counts", {})
                self._data_cache["_counts"]["cuelists"] = count_value
                logger.info(f"Cuelist count: {count_value}")
            elif "/patch/count" in address:
                self._data_cache["_counts"] = self._data_cache.get("_counts", {})
                self._data_cache["_counts"]["patch"] = count_value
                logger.info(f"Patch count: {count_value}")
            elif "/group/count" in address:
                self._data_cache["_counts"] = self._data_cache.get("_counts", {})
                self._data_cache["_counts"]["groups"] = count_value
                logger.info(f"Group count: {count_value}")
            elif "/cue/" in address and "/count" in address:
                # /eos/out/get/cue/<list>/count
                list_match = address.split("/cue/")[1].split("/")[0]
                self._data_cache["_counts"] = self._data_cache.get("_counts", {})
                self._data_cache["_counts"][f"cues_{list_match}"] = count_value
                logger.info(f"Cue count for list {list_match}: {count_value}")
            return

        # Data responses with /list/ pattern: /eos/out/get/<type>/<number>/list/<index>/<count>
        if "/eos/out/get/" in address and "/list/" in address and len(params) >= 2:
            # All ETC responses start with: <uint32: index> <string: UID> ...
            index = params[0]
            uid = params[1]

            # CUELIST: /eos/out/get/cuelist/<list number>/list/<index>/<count>
            if "/cuelist/" in address:
                if "cuelists" not in self._data_cache:
                    self._data_cache["cuelists"] = {}

                # Extract list number from path
                list_num = address.split("/cuelist/")[1].split("/")[0]

                cuelist_data = {
                    "uid": uid,
                    "number": list_num,
                    "label": params[2] if len(params) > 2 else "",
                }

                # Additional cuelist fields if present
                if len(params) > 3:
                    cuelist_data["playback_mode"] = params[3]
                if len(params) > 4:
                    cuelist_data["fader_mode"] = params[4]

                self._data_cache["cuelists"][list_num] = cuelist_data
                logger.info(f"Cuelist {list_num}: {cuelist_data.get('label', '(no label)')}")

            # CUE: /eos/out/get/cue/<list>/<cue>/<part>/list/<index>/<count>
            elif "/cue/" in address:
                if "cues" not in self._data_cache:
                    self._data_cache["cues"] = {}

                # Extract list and cue numbers
                cue_path = address.split("/cue/")[1]
                path_parts = cue_path.split("/")
                list_num = path_parts[0]
                cue_num = path_parts[1]
                part_num = path_parts[2] if len(path_parts) > 2 else "0"

                if list_num not in self._data_cache["cues"]:
                    self._data_cache["cues"][list_num] = {}

                cue_key = f"{cue_num}"
                cue_data = {
                    "uid": uid,
                    "list": list_num,
                    "number": cue_num,
                    "part": part_num,
                    "label": params[2] if len(params) > 2 else "",
                }

                # Parse cue timing fields (per ETC documentation)
                if len(params) > 3:
                    cue_data["up_time"] = params[3]  # ms
                if len(params) > 4:
                    cue_data["up_delay"] = params[4]  # ms
                if len(params) > 5:
                    cue_data["down_time"] = params[5]  # ms
                if len(params) > 6:
                    cue_data["down_delay"] = params[6]  # ms

                self._data_cache["cues"][list_num][cue_key] = cue_data
                logger.info(f"Cue {list_num}/{cue_num}: {cue_data.get('label', '(no label)')}")

            # PATCH: /eos/out/get/patch/<channel>/<part>/list/<index>/<count>
            elif "/patch/" in address:
                if "patch" not in self._data_cache:
                    self._data_cache["patch"] = {}

                # Extract channel number
                channel_num = address.split("/patch/")[1].split("/")[0]

                patch_data = {
                    "uid": uid,
                    "channel": channel_num,
                    "label": params[2] if len(params) > 2 else "",
                    "manufacturer": params[3] if len(params) > 3 else "",
                    "model": params[4] if len(params) > 4 else "",
                    "address": params[5] if len(params) > 5 else 0,
                }

                self._data_cache["patch"][channel_num] = patch_data
                logger.info(f"Patch channel {channel_num}: {patch_data.get('label', '(no label)')} - {patch_data.get('manufacturer', '')} {patch_data.get('model', '')}")

            # GROUP: /eos/out/get/group/<number>/list/<index>/<count>
            elif "/group/" in address:
                if "groups" not in self._data_cache:
                    self._data_cache["groups"] = {}

                # Extract group number
                group_num = address.split("/group/")[1].split("/")[0]

                group_data = {
                    "uid": uid,
                    "number": group_num,
                    "label": params[2] if len(params) > 2 else "",
                }

                self._data_cache["groups"][group_num] = group_data
                logger.info(f"Group {group_num}: {group_data.get('label', '(no label)')}")

    async def _request_initial_data(self):
        """Request initial show data from Eos using correct OSC paths per ETC documentation."""
        try:
            logger.info("Requesting initial show data via TCP OSC (using correct ETC paths)...")

            # Request show information
            await self._send_osc_message("/eos/get/show/name", [])
            await asyncio.sleep(0.1)

            # Step 1: Request COUNTS first (per ETC OSC documentation)
            logger.info("Step 1: Requesting counts...")

            # Cue lists count
            await self._send_osc_message("/eos/get/cuelist/count", [])
            await asyncio.sleep(0.2)

            # Patch count
            await self._send_osc_message("/eos/get/patch/count", [])
            await asyncio.sleep(0.2)

            # Groups count
            await self._send_osc_message("/eos/get/group/count", [])
            await asyncio.sleep(0.2)

            # Give console time to respond with counts
            await asyncio.sleep(2.0)  # Increased to ensure we get counts

            # Step 2: Request data BY INDEX using actual counts from Eos
            logger.info("Step 2: Requesting data by index...")

            # Get counts from cache (populated by Eos responses)
            counts = self._data_cache.get("_counts", {})
            cuelist_count = counts.get("cuelists", 10)  # Default to 10 if not received
            patch_count = counts.get("patch", 50)       # Default to 50 if not received
            group_count = counts.get("groups", 20)      # Default to 20 if not received
            cue_count = counts.get("cues_1", 50)        # Default to 50 for list 1

            logger.info(f"Counts from Eos: cuelists={cuelist_count}, patch={patch_count}, groups={group_count}, cues_1={cue_count}")

            # Request cue lists by index (trust Eos count completely)
            logger.info(f"Requesting {cuelist_count} cue lists by index...")
            for idx in range(cuelist_count):
                await self._send_osc_message(f"/eos/get/cuelist/index/{idx}", [])
                if idx % 3 == 0 and idx > 0:
                    await asyncio.sleep(0.1)

            await asyncio.sleep(0.5)

            # Request cues for list 1 by index (trust Eos count completely)
            logger.info(f"Requesting {cue_count} cues for list 1 by index...")
            for idx in range(cue_count):
                await self._send_osc_message(f"/eos/get/cue/1/index/{idx}", [])
                if idx % 10 == 0 and idx > 0:
                    await asyncio.sleep(0.1)

            await asyncio.sleep(0.5)

            # Request patch by index (trust Eos count completely - NO CAPS!)
            logger.info(f"Requesting {patch_count} patch channels by index...")
            for idx in range(patch_count):
                await self._send_osc_message(f"/eos/get/patch/index/{idx}", [])
                if idx % 10 == 0 and idx > 0:
                    await asyncio.sleep(0.1)

            await asyncio.sleep(0.5)

            # Request groups by index (trust Eos count completely)
            logger.info(f"Requesting {group_count} groups by index...")
            for idx in range(group_count):
                await self._send_osc_message(f"/eos/get/group/index/{idx}", [])
                if idx % 5 == 0 and idx > 0:
                    await asyncio.sleep(0.1)

            # Give console time to respond with all data
            await asyncio.sleep(2)

            logger.info("Initial data requests complete (using correct ETC OSC index-based paths)")

        except Exception as e:
            logger.error(f"Error requesting initial data: {e}")

    async def disconnect(self) -> None:
        """Disconnect from Eos console."""
        try:
            logger.info("Disconnecting from Eos")

            # Unsubscribe from updates
            if self._writer:
                await self._send_osc_message("/eos/subscribe", [False])

            # Cancel receive task
            if self._receive_task:
                self._receive_task.cancel()
                try:
                    await self._receive_task
                except asyncio.CancelledError:
                    pass

            # Close connection
            if self._writer:
                self._writer.close()
                await self._writer.wait_closed()

            self._reader = None
            self._writer = None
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
            logger.warning(f"Cue list {list_id} not found in cache")
            return []

        cues = []
        for cue_key, cue_data in cues_data[list_key].items():
            cues.append({
                "list_id": list_id,
                "cue_number": cue_data.get("cue_number", 0),
                "label": cue_data.get("label"),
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
        if not self._writer:
            logger.error("Cannot send command: not connected")
            return False

        try:
            # Per ETC OSC docs (page 6): "Typically you should build Eos command lines
            # and send them with the command /eos/cmd or /eos/newcmd"

            if command == "fire_cue":
                list_id = args["list"]
                cue_id = args["cue"]
                # Use slash notation: "Cue {list} / {cue} Go"
                await self._send_osc_message("/eos/newcmd", [f"Cue {list_id} / {cue_id} Go"])

            elif command == "go_to_cue":
                list_id = args["list"]
                cue_id = args["cue"]
                # Use slash notation: "Goto Cue {list} / {cue}"
                await self._send_osc_message("/eos/newcmd", [f"Goto Cue {list_id} / {cue_id}"])

            elif command == "stop":
                list_id = args["list"]
                # Stop cue list playback: "Cue {list} / Stop"
                await self._send_osc_message("/eos/newcmd", [f"Cue {list_id} / Stop"])

            elif command == "set_level":
                channel = args["channel"]
                level = args["level"]
                # Use channel at level syntax
                await self._send_osc_message("/eos/newcmd", [f"chan {channel} at {level}"])

            elif command == "update_label":
                entity_type = args.get("type", "cue")
                if entity_type == "cue":
                    list_id = args["list"]
                    cue_id = args["cue"]
                    label = args["label"]
                    # Per ETC OSC docs: /eos/set/cue/<list>/<cue>/label for base cue
                    await self._send_osc_message(f"/eos/set/cue/{list_id}/{cue_id}/label", [label])

            elif command == "record_cue":
                list_id = args["list"]
                cue_id = args["cue"]
                label = args.get("label")  # Optional label

                # Per Eos docs: "Record Cue {list} / {cue}" using slash notation
                cmd = f"Record Cue {list_id} / {cue_id}"

                # Add label if provided
                if label:
                    # After recording, set the label: "Cue {list} / {cue} Label {text}"
                    cmd += f" Label {label}"

                await self._send_osc_message("/eos/newcmd", [cmd])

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
