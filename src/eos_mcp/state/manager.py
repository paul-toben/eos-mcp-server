"""State synchronization manager for Eos show data."""

import asyncio
import logging
from typing import Optional

from ..connection.base import EosConnection, ConnectionState
from .cache import ShowDataCache
from .analyzer import ShowDataAnalyzer


logger = logging.getLogger(__name__)


class StateManager:
    """Manages synchronization and caching of show data from Eos."""

    def __init__(self, connection: EosConnection):
        """Initialize state manager.

        Args:
            connection: EosConnection instance
        """
        self.connection = connection
        self.cache = ShowDataCache()
        self.analyzer = ShowDataAnalyzer(self.cache)
        self._sync_in_progress = False

        # Context tracking: remember the active/current cue list
        self._active_cue_list: float = 1.0  # Default to cue list 1

        # Subscribe to connection updates
        self.connection.subscribe_updates(self._handle_update)

    def _handle_update(self, update_type: str, data: dict):
        """Handle real-time updates from Eos.

        Args:
            update_type: Type of update (OSC address)
            data: Update data
        """
        logger.debug(f"Received update: {update_type}")
        # Updates are already cached in the connection layer
        # This could trigger additional processing or notifications

    async def initial_sync(self, timeout: int = 30):
        """Perform initial synchronization of show data.

        Args:
            timeout: Timeout in seconds for sync operation
        """
        if self._sync_in_progress:
            logger.warning("Sync already in progress")
            return

        self._sync_in_progress = True
        logger.info("Starting initial show data synchronization")

        try:
            # Wait for connection to be ready
            start_time = asyncio.get_event_loop().time()
            while self.connection.get_state() not in [
                ConnectionState.CONNECTED,
                ConnectionState.SYNCHRONIZED,
            ]:
                if asyncio.get_event_loop().time() - start_time > timeout:
                    raise TimeoutError("Connection timeout during sync")
                await asyncio.sleep(0.1)

            # Sync show info
            show_info = await self.connection.get_show_info()
            self.cache.update_show_info(show_info)

            # Sync cue lists (check lists 1-10)
            for list_id in range(1, 11):
                try:
                    cues = await self.connection.get_cues(float(list_id))
                    if cues:
                        self.cache.update_cue_list(float(list_id), cues)
                        logger.info(f"Synced cue list {list_id}: {len(cues)} cues")
                except Exception as e:
                    logger.debug(f"No cue list {list_id}: {e}")

            # Sync groups
            groups = await self.connection.get_groups()
            for group in groups:
                group_id = group.get("group_id")
                if group_id is not None:
                    self.cache.update_group(group_id, group.get("data", {}))
            logger.info(f"Synced {len(groups)} groups")

            # Sync patch
            patch = await self.connection.get_patch()
            for channel_data in patch:
                channel = channel_data.get("channel")
                if channel is not None:
                    self.cache.update_patch(channel, channel_data.get("data", {}))
            logger.info(f"Synced patch: {len(patch)} channels")

            # Sync presets
            for preset_type in ["intensity", "focus", "color", "beam"]:
                try:
                    presets = await self.connection.get_presets(preset_type)
                    for preset in presets:
                        preset_id = preset.get("preset_id")
                        if preset_id is not None:
                            self.cache.update_preset(
                                preset_type, preset_id, preset.get("data", {})
                            )
                    logger.info(f"Synced {len(presets)} {preset_type} presets")
                except Exception as e:
                    logger.debug(f"Error syncing {preset_type} presets: {e}")

            logger.info("Initial synchronization complete")

        except Exception as e:
            logger.error(f"Error during initial sync: {e}")
            raise

        finally:
            self._sync_in_progress = False

    async def get_cue_range(
        self, list_number: float, start_cue: float, end_cue: float
    ):
        """Get cues in a specific range.

        Args:
            list_number: Cue list number
            start_cue: Starting cue number
            end_cue: Ending cue number

        Returns:
            List of cues in range
        """
        all_cues = self.cache.get_cue_list(list_number)
        return [
            c for c in all_cues
            if start_cue <= c.get("cue_number", 0) <= end_cue
        ]

    def get_analyzer(self) -> ShowDataAnalyzer:
        """Get the analyzer instance for complex queries.

        Returns:
            ShowDataAnalyzer instance
        """
        return self.analyzer

    def get_show_info(self) -> dict:
        """Get cached show information.

        Returns:
            Show info dictionary
        """
        return self.cache.get_show_info()

    def is_synchronized(self) -> bool:
        """Check if initial sync is complete.

        Returns:
            True if synchronized
        """
        return (
            self.connection.get_state() == ConnectionState.SYNCHRONIZED
            or not self._sync_in_progress
        )

    def get_active_cue_list(self) -> float:
        """Get the currently active/selected cue list number.

        Returns:
            Active cue list number (defaults to 1.0)
        """
        return self._active_cue_list

    def set_active_cue_list(self, list_number: float) -> None:
        """Set the active/selected cue list number.

        This tracks which cue list the user is currently working with,
        allowing commands to default to this list when not specified.

        Args:
            list_number: Cue list number to make active
        """
        self._active_cue_list = list_number
        logger.info(f"Active cue list set to: {list_number}")
