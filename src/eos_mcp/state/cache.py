"""Local cache for show data with indexing for fast lookups."""

import logging
from typing import Dict, List, Any, Optional


logger = logging.getLogger(__name__)


class ShowDataCache:
    """Cache for Eos show data with indexing for efficient queries."""

    def __init__(self):
        """Initialize cache structures."""
        self._show_info: Dict[str, Any] = {}
        self._cue_lists: Dict[float, List[Dict]] = {}
        self._groups: Dict[float, Dict] = {}
        self._patch: Dict[int, Dict] = {}
        self._presets: Dict[str, Dict[float, Dict]] = {
            "intensity": {},
            "focus": {},
            "color": {},
            "beam": {},
        }

        # Indexes for fast lookups
        self._channel_to_cues: Dict[int, List[str]] = {}  # channel -> [cue_ids]
        self._channel_to_presets: Dict[int, List[str]] = {}  # channel -> [preset_ids]
        self._channel_to_groups: Dict[int, List[float]] = {}  # channel -> [group_ids]

    def update_show_info(self, info: Dict[str, Any]):
        """Update show metadata."""
        self._show_info = info
        logger.debug(f"Updated show info: {info}")

    def get_show_info(self) -> Dict[str, Any]:
        """Get show metadata."""
        return self._show_info

    def update_cue_list(self, list_id: float, cues: List[Dict]):
        """Update cue list data."""
        self._cue_lists[list_id] = cues
        self._rebuild_channel_indexes()
        logger.debug(f"Updated cue list {list_id} with {len(cues)} cues")

    def get_cue_list(self, list_id: float) -> List[Dict]:
        """Get cue list data."""
        return self._cue_lists.get(list_id, [])

    def get_all_cue_lists(self) -> Dict[float, List[Dict]]:
        """Get all cue lists."""
        return self._cue_lists

    def update_group(self, group_id: float, data: Dict):
        """Update group data."""
        self._groups[group_id] = data
        self._rebuild_channel_indexes()
        logger.debug(f"Updated group {group_id}")

    def get_group(self, group_id: float) -> Optional[Dict]:
        """Get group data."""
        return self._groups.get(group_id)

    def get_all_groups(self) -> Dict[float, Dict]:
        """Get all groups."""
        return self._groups

    def update_patch(self, channel: int, data: Dict):
        """Update patch data for a channel."""
        self._patch[channel] = data
        logger.debug(f"Updated patch for channel {channel}")

    def get_channel_patch(self, channel: int) -> Optional[Dict]:
        """Get patch data for a channel."""
        return self._patch.get(channel)

    def get_all_patch(self) -> Dict[int, Dict]:
        """Get all patch data."""
        return self._patch

    def update_preset(self, preset_type: str, preset_id: float, data: Dict):
        """Update preset data."""
        if preset_type in self._presets:
            self._presets[preset_type][preset_id] = data
            self._rebuild_channel_indexes()
            logger.debug(f"Updated {preset_type} preset {preset_id}")

    def get_preset(self, preset_type: str, preset_id: float) -> Optional[Dict]:
        """Get preset data."""
        if preset_type in self._presets:
            return self._presets[preset_type].get(preset_id)
        return None

    def get_all_presets(self, preset_type: str) -> Dict[float, Dict]:
        """Get all presets of a type."""
        return self._presets.get(preset_type, {})

    def _rebuild_channel_indexes(self):
        """Rebuild indexes for channel lookups."""
        # Reset indexes
        self._channel_to_cues.clear()
        self._channel_to_presets.clear()
        self._channel_to_groups.clear()

        # Index cues
        for list_id, cues in self._cue_lists.items():
            for cue in cues:
                channels = self._extract_channels_from_cue(cue)
                for channel in channels:
                    if channel not in self._channel_to_cues:
                        self._channel_to_cues[channel] = []
                    cue_id = f"{list_id}/{cue.get('cue_number', 0)}"
                    if cue_id not in self._channel_to_cues[channel]:
                        self._channel_to_cues[channel].append(cue_id)

        # Index presets
        for preset_type, presets in self._presets.items():
            for preset_id, preset_data in presets.items():
                channels = self._extract_channels_from_preset(preset_data)
                for channel in channels:
                    if channel not in self._channel_to_presets:
                        self._channel_to_presets[channel] = []
                    preset_key = f"{preset_type}/{preset_id}"
                    if preset_key not in self._channel_to_presets[channel]:
                        self._channel_to_presets[channel].append(preset_key)

        # Index groups
        for group_id, group_data in self._groups.items():
            channels = self._extract_channels_from_group(group_data)
            for channel in channels:
                if channel not in self._channel_to_groups:
                    self._channel_to_groups[channel] = []
                if group_id not in self._channel_to_groups[channel]:
                    self._channel_to_groups[channel].append(group_id)

    def _extract_channels_from_cue(self, cue: Dict) -> List[int]:
        """Extract channel numbers from cue data."""
        channels = []
        # Parse cue data structure (will depend on actual OSC format)
        # This is a placeholder - actual implementation depends on Eos OSC structure
        data = cue.get("data", {})
        for key, value in data.items():
            if "chan" in key.lower():
                # Extract channel numbers from keys or values
                try:
                    # Example: "chan/1/level" -> 1
                    parts = key.split("/")
                    for part in parts:
                        if part.isdigit():
                            channels.append(int(part))
                except (ValueError, IndexError):
                    pass
        return list(set(channels))

    def _extract_channels_from_preset(self, preset_data: Dict) -> List[int]:
        """Extract channel numbers from preset data."""
        channels = []
        # Parse preset data structure
        for key, value in preset_data.items():
            if "chan" in key.lower():
                try:
                    parts = key.split("/")
                    for part in parts:
                        if part.isdigit():
                            channels.append(int(part))
                except (ValueError, IndexError):
                    pass
        return list(set(channels))

    def _extract_channels_from_group(self, group_data: Dict) -> List[int]:
        """Extract channel numbers from group data."""
        channels = []
        # Parse group data structure
        for key, value in group_data.items():
            if "chan" in key.lower() or "member" in key.lower():
                try:
                    parts = key.split("/")
                    for part in parts:
                        if part.isdigit():
                            channels.append(int(part))
                except (ValueError, IndexError):
                    pass
        return list(set(channels))

    def find_cues_with_channel(self, channel: int) -> List[str]:
        """Find cues using a specific channel."""
        return self._channel_to_cues.get(channel, [])

    def find_presets_with_channel(self, channel: int) -> List[str]:
        """Find presets using a specific channel."""
        return self._channel_to_presets.get(channel, [])

    def find_groups_with_channel(self, channel: int) -> List[float]:
        """Find groups containing a specific channel."""
        return self._channel_to_groups.get(channel, [])

    def clear(self):
        """Clear all cached data."""
        self._show_info.clear()
        self._cue_lists.clear()
        self._groups.clear()
        self._patch.clear()
        for preset_type in self._presets:
            self._presets[preset_type].clear()
        self._channel_to_cues.clear()
        self._channel_to_presets.clear()
        self._channel_to_groups.clear()
        logger.info("Cache cleared")
