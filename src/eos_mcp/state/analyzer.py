"""Show data analysis engine for complex queries."""

import logging
from typing import Dict, List, Any, Optional
from .cache import ShowDataCache


logger = logging.getLogger(__name__)


class ShowDataAnalyzer:
    """Analyzes show data to answer complex queries about relationships."""

    def __init__(self, cache: ShowDataCache):
        """Initialize analyzer with cache reference.

        Args:
            cache: ShowDataCache instance
        """
        self.cache = cache

    def find_channels_in_preset(
        self, preset_type: str, preset_number: float
    ) -> Dict[str, Any]:
        """Find all channels used in a specific preset.

        Args:
            preset_type: Type of preset (intensity, focus, color, beam)
            preset_number: Preset number

        Returns:
            Dictionary with preset info and channels
        """
        preset = self.cache.get_preset(preset_type, preset_number)

        if not preset:
            return {
                "error": f"{preset_type} preset {preset_number} not found",
                "preset_type": preset_type,
                "preset_number": preset_number,
            }

        # Extract channels from preset data
        channels = self._extract_preset_channels(preset)

        return {
            "preset_type": preset_type,
            "preset_number": preset_number,
            "label": preset.get("label", [None])[0] if "label" in preset else None,
            "channels": channels,
            "channel_count": len(channels),
        }

    def find_presets_in_cue_range(
        self, list_number: float, start_cue: float, end_cue: float
    ) -> Dict[str, Any]:
        """Find all presets used in a range of cues.

        Args:
            list_number: Cue list number
            start_cue: Starting cue number
            end_cue: Ending cue number

        Returns:
            Dictionary with preset usage analysis
        """
        cues = self.cache.get_cue_list(list_number)

        if not cues:
            return {
                "error": f"Cue list {list_number} not found",
                "list_number": list_number,
            }

        # Filter cues in range
        cues_in_range = [
            c for c in cues
            if start_cue <= c.get("cue_number", 0) <= end_cue
        ]

        if not cues_in_range:
            return {
                "error": f"No cues found in range {start_cue}-{end_cue}",
                "list_number": list_number,
                "start_cue": start_cue,
                "end_cue": end_cue,
            }

        # Analyze preset usage
        preset_usage = {
            "intensity": set(),
            "focus": set(),
            "color": set(),
            "beam": set(),
        }
        cue_details = []

        for cue in cues_in_range:
            cue_presets = self._extract_presets_from_cue(cue)
            cue_details.append({
                "cue": cue.get("cue_number"),
                "label": cue.get("data", {}).get("label", [None])[0] if "data" in cue else None,
                "presets": cue_presets,
            })

            # Add to overall usage
            for preset_type, preset_nums in cue_presets.items():
                preset_usage[preset_type].update(preset_nums)

        # Convert sets to sorted lists
        for preset_type in preset_usage:
            preset_usage[preset_type] = sorted(list(preset_usage[preset_type]))

        return {
            "list_number": list_number,
            "cue_range": {"start": start_cue, "end": end_cue},
            "cue_count": len(cues_in_range),
            "presets": preset_usage,
            "cue_details": cue_details,
        }

    def find_cues_using_channel(self, channel_number: int) -> Dict[str, Any]:
        """Find all cues where a channel is active.

        Args:
            channel_number: Channel number

        Returns:
            Dictionary with cue usage information
        """
        cue_ids = self.cache.find_cues_with_channel(channel_number)

        cues = []
        for cue_id in cue_ids:
            parts = cue_id.split("/")
            if len(parts) == 2:
                list_id = float(parts[0])
                cue_num = float(parts[1])

                # Get cue data
                cue_list = self.cache.get_cue_list(list_id)
                cue_data = next(
                    (c for c in cue_list if c.get("cue_number") == cue_num),
                    None
                )

                if cue_data:
                    cues.append({
                        "list": list_id,
                        "cue": cue_num,
                        "label": cue_data.get("data", {}).get("label", [None])[0] if "data" in cue_data else None,
                    })

        return {
            "channel": channel_number,
            "usage_count": len(cues),
            "cues": sorted(cues, key=lambda x: (x["list"], x["cue"])),
        }

    def find_cues_using_preset(
        self, preset_type: str, preset_number: float
    ) -> Dict[str, Any]:
        """Find all cues that use a specific preset.

        Args:
            preset_type: Type of preset
            preset_number: Preset number

        Returns:
            Dictionary with cue usage information
        """
        all_cues = []
        for list_id, cues in self.cache.get_all_cue_lists().items():
            for cue in cues:
                presets = self._extract_presets_from_cue(cue)
                if preset_number in presets.get(preset_type, []):
                    all_cues.append({
                        "list": list_id,
                        "cue": cue.get("cue_number"),
                        "label": cue.get("data", {}).get("label", [None])[0] if "data" in cue else None,
                    })

        return {
            "preset_type": preset_type,
            "preset_number": preset_number,
            "usage_count": len(all_cues),
            "cues": sorted(all_cues, key=lambda x: (x["list"], x["cue"])),
        }

    def find_cues_using_group(self, group_number: float) -> Dict[str, Any]:
        """Find all cues that reference a group.

        Args:
            group_number: Group number

        Returns:
            Dictionary with cue usage information
        """
        all_cues = []
        for list_id, cues in self.cache.get_all_cue_lists().items():
            for cue in cues:
                groups = self._extract_groups_from_cue(cue)
                if group_number in groups:
                    all_cues.append({
                        "list": list_id,
                        "cue": cue.get("cue_number"),
                        "label": cue.get("data", {}).get("label", [None])[0] if "data" in cue else None,
                    })

        return {
            "group": group_number,
            "usage_count": len(all_cues),
            "cues": sorted(all_cues, key=lambda x: (x["list"], x["cue"])),
        }

    def analyze_channel_usage(self, channel_number: int) -> Dict[str, Any]:
        """Comprehensive channel usage analysis.

        Args:
            channel_number: Channel number

        Returns:
            Dictionary with complete usage analysis
        """
        # Get patch info
        patch_info = self.cache.get_channel_patch(channel_number)

        # Find usage
        cue_usage = self.find_cues_using_channel(channel_number)
        preset_ids = self.cache.find_presets_with_channel(channel_number)
        group_ids = self.cache.find_groups_with_channel(channel_number)

        # Parse preset IDs
        presets_by_type = {"intensity": [], "focus": [], "color": [], "beam": []}
        for preset_id in preset_ids:
            parts = preset_id.split("/")
            if len(parts) == 2:
                preset_type, num = parts
                presets_by_type[preset_type].append(float(num))

        return {
            "channel": channel_number,
            "patch_info": patch_info or {},
            "used_in_cues": cue_usage.get("cues", []),
            "used_in_presets": presets_by_type,
            "used_in_groups": sorted(group_ids),
            "statistics": {
                "total_cue_usage": len(cue_usage.get("cues", [])),
                "total_preset_usage": len(preset_ids),
                "total_group_usage": len(group_ids),
            },
        }

    def compare_cues(
        self, list_number: float, cue1: float, cue2: float
    ) -> Dict[str, Any]:
        """Compare two cues and show differences.

        Args:
            list_number: Cue list number
            cue1: First cue number
            cue2: Second cue number

        Returns:
            Dictionary with comparison results
        """
        cues = self.cache.get_cue_list(list_number)

        cue1_data = next((c for c in cues if c.get("cue_number") == cue1), None)
        cue2_data = next((c for c in cues if c.get("cue_number") == cue2), None)

        if not cue1_data or not cue2_data:
            return {
                "error": "One or both cues not found",
                "list": list_number,
                "cue1": cue1,
                "cue2": cue2,
            }

        # Extract data for comparison
        cue1_channels = self._extract_preset_channels(cue1_data.get("data", {}))
        cue2_channels = self._extract_preset_channels(cue2_data.get("data", {}))

        cue1_presets = self._extract_presets_from_cue(cue1_data)
        cue2_presets = self._extract_presets_from_cue(cue2_data)

        return {
            "list": list_number,
            "cue1": {
                "number": cue1,
                "label": cue1_data.get("data", {}).get("label", [None])[0] if "data" in cue1_data else None,
                "channel_count": len(cue1_channels),
                "presets": cue1_presets,
            },
            "cue2": {
                "number": cue2,
                "label": cue2_data.get("data", {}).get("label", [None])[0] if "data" in cue2_data else None,
                "channel_count": len(cue2_channels),
                "presets": cue2_presets,
            },
        }

    def search_by_label(self, search_term: str) -> Dict[str, Any]:
        """Search cues, groups, presets by label text.

        Args:
            search_term: Text to search for (case-insensitive)

        Returns:
            Dictionary with matching results
        """
        search_lower = search_term.lower()
        results = {"cues": [], "groups": [], "presets": []}

        # Search cues
        for list_id, cues in self.cache.get_all_cue_lists().items():
            for cue in cues:
                label = cue.get("data", {}).get("label", [None])[0] if "data" in cue else None
                if label and search_lower in label.lower():
                    results["cues"].append({
                        "list": list_id,
                        "cue": cue.get("cue_number"),
                        "label": label,
                    })

        # Search groups
        for group_id, group_data in self.cache.get_all_groups().items():
            label = group_data.get("label", [None])[0] if "label" in group_data else None
            if label and search_lower in label.lower():
                results["groups"].append({
                    "group": group_id,
                    "label": label,
                })

        # Search presets
        for preset_type in ["intensity", "focus", "color", "beam"]:
            for preset_id, preset_data in self.cache.get_all_presets(preset_type).items():
                label = preset_data.get("label", [None])[0] if "label" in preset_data else None
                if label and search_lower in label.lower():
                    results["presets"].append({
                        "type": preset_type,
                        "number": preset_id,
                        "label": label,
                    })

        return {
            "search_term": search_term,
            "total_results": len(results["cues"]) + len(results["groups"]) + len(results["presets"]),
            "results": results,
        }

    def _extract_preset_channels(self, preset_data: Dict) -> List[Dict[str, Any]]:
        """Extract channels and their values from preset data.

        Args:
            preset_data: Preset data dictionary

        Returns:
            List of channel dictionaries with parameters
        """
        channels = []
        # Parse OSC data structure (simplified - actual structure depends on Eos)
        for key, value in preset_data.items():
            if "chan" in key.lower():
                # Extract channel info
                # This is a placeholder - actual parsing depends on Eos OSC format
                try:
                    parts = key.split("/")
                    for i, part in enumerate(parts):
                        if part.isdigit():
                            channel_num = int(part)
                            channels.append({
                                "channel": channel_num,
                                "parameters": value if isinstance(value, dict) else {"value": value}
                            })
                except (ValueError, IndexError):
                    pass
        return channels

    def _extract_presets_from_cue(self, cue: Dict) -> Dict[str, List[float]]:
        """Extract preset references from cue data.

        Args:
            cue: Cue data dictionary

        Returns:
            Dictionary mapping preset types to preset numbers
        """
        presets = {"intensity": [], "focus": [], "color": [], "beam": []}

        # Parse cue data for preset references
        data = cue.get("data", {})
        for key, value in data.items():
            key_lower = key.lower()
            for preset_type in presets.keys():
                if preset_type in key_lower and "preset" in key_lower:
                    # Extract preset numbers
                    if isinstance(value, (list, tuple)):
                        for v in value:
                            if isinstance(v, (int, float)):
                                presets[preset_type].append(float(v))
                    elif isinstance(value, (int, float)):
                        presets[preset_type].append(float(value))

        # Remove duplicates and sort
        for preset_type in presets:
            presets[preset_type] = sorted(list(set(presets[preset_type])))

        return presets

    def _extract_groups_from_cue(self, cue: Dict) -> List[float]:
        """Extract group references from cue data.

        Args:
            cue: Cue data dictionary

        Returns:
            List of group numbers
        """
        groups = []
        data = cue.get("data", {})

        for key, value in data.items():
            if "group" in key.lower():
                if isinstance(value, (list, tuple)):
                    for v in value:
                        if isinstance(v, (int, float)):
                            groups.append(float(v))
                elif isinstance(value, (int, float)):
                    groups.append(float(value))

        return sorted(list(set(groups)))
