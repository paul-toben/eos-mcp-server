"""MCP tool definitions for Eos console control and analysis."""

import json
import logging
from ._globals import mcp, get_connection, get_state_manager

logger = logging.getLogger(__name__)


# Analytical Tools (PRIMARY FOCUS)


@mcp.tool()
async def find_channels_in_preset(preset_type: str, preset_number: float) -> str:
    """Find all channels used in a specific preset.

    Args:
        preset_type: Type of preset ('intensity', 'focus', 'color', 'beam')
        preset_number: Preset number (e.g., 23 or 23.5)

    Returns:
        JSON string with list of channels and their values in the preset
    """
    logger.info(f"Finding channels in {preset_type} preset {preset_number}")

    state_mgr = get_state_manager()
    analyzer = state_mgr.get_analyzer()

    result = analyzer.find_channels_in_preset(preset_type, preset_number)
    return json.dumps(result, indent=2)


@mcp.tool()
async def find_presets_in_cue_range(
    list_number: float, start_cue: float, end_cue: float
) -> str:
    """Find all presets used in a range of cues.

    Args:
        list_number: Cue list number
        start_cue: Starting cue number
        end_cue: Ending cue number

    Returns:
        JSON with all presets referenced in the cue range
    """
    logger.info(f"Finding presets in cues {start_cue}-{end_cue} of list {list_number}")

    state_mgr = get_state_manager()
    analyzer = state_mgr.get_analyzer()

    result = analyzer.find_presets_in_cue_range(list_number, start_cue, end_cue)
    return json.dumps(result, indent=2)


@mcp.tool()
async def find_cues_using_channel(channel_number: int) -> str:
    """Find all cues where a channel is active.

    Args:
        channel_number: Channel number

    Returns:
        JSON with list of cues using the channel
    """
    logger.info(f"Finding cues using channel {channel_number}")

    state_mgr = get_state_manager()
    analyzer = state_mgr.get_analyzer()

    result = analyzer.find_cues_using_channel(channel_number)
    return json.dumps(result, indent=2)


@mcp.tool()
async def find_cues_using_preset(preset_type: str, preset_number: float) -> str:
    """Find all cues that use a specific preset.

    Args:
        preset_type: Type of preset ('intensity', 'focus', 'color', 'beam')
        preset_number: Preset number

    Returns:
        JSON with list of cues using the preset
    """
    logger.info(f"Finding cues using {preset_type} preset {preset_number}")

    state_mgr = get_state_manager()
    analyzer = state_mgr.get_analyzer()

    result = analyzer.find_cues_using_preset(preset_type, preset_number)
    return json.dumps(result, indent=2)


@mcp.tool()
async def find_cues_using_group(group_number: float) -> str:
    """Find all cues that reference a group.

    Args:
        group_number: Group number

    Returns:
        JSON with list of cues using the group
    """
    logger.info(f"Finding cues using group {group_number}")

    state_mgr = get_state_manager()
    analyzer = state_mgr.get_analyzer()

    result = analyzer.find_cues_using_group(group_number)
    return json.dumps(result, indent=2)


@mcp.tool()
async def analyze_channel_usage(channel_number: int) -> str:
    """Get detailed usage analysis for a channel (cues, presets, groups).

    Args:
        channel_number: Channel number

    Returns:
        JSON with comprehensive channel usage analysis
    """
    logger.info(f"Analyzing usage for channel {channel_number}")

    state_mgr = get_state_manager()
    analyzer = state_mgr.get_analyzer()

    result = analyzer.analyze_channel_usage(channel_number)
    return json.dumps(result, indent=2)


@mcp.tool()
async def compare_cues(list_number: float, cue1: float, cue2: float) -> str:
    """Compare two cues and show differences.

    Args:
        list_number: Cue list number
        cue1: First cue number
        cue2: Second cue number

    Returns:
        JSON with comparison of the two cues
    """
    logger.info(f"Comparing cues {cue1} and {cue2} in list {list_number}")

    state_mgr = get_state_manager()
    analyzer = state_mgr.get_analyzer()

    result = analyzer.compare_cues(list_number, cue1, cue2)
    return json.dumps(result, indent=2)


@mcp.tool()
async def search_by_label(search_term: str) -> str:
    """Search cues, groups, presets by label text.

    Args:
        search_term: Text to search for (case-insensitive)

    Returns:
        JSON with matching cues, groups, and presets
    """
    logger.info(f"Searching for label: {search_term}")

    state_mgr = get_state_manager()
    analyzer = state_mgr.get_analyzer()

    result = analyzer.search_by_label(search_term)
    return json.dumps(result, indent=2)


# Basic Query Tools


@mcp.tool()
async def list_cue_lists() -> str:
    """List all cue lists in the show.

    Returns:
        JSON with all cue lists
    """
    logger.info("Listing cue lists")

    connection = get_connection()
    cue_lists = await connection.get_cue_lists()
    return json.dumps(cue_lists, indent=2)


@mcp.tool()
async def get_cue_list(list_number: float) -> str:
    """Get specific cue list with all cues.

    Args:
        list_number: Cue list number

    Returns:
        JSON with cue list details
    """
    logger.info(f"Getting cue list {list_number}")

    connection = get_connection()
    cues = await connection.get_cues(list_number)
    return json.dumps({"list_number": list_number, "cues": cues}, indent=2)


@mcp.tool()
async def get_cue_details(list_number: float, cue_number: float) -> str:
    """Get specific cue with full channel data.

    Args:
        list_number: Cue list number
        cue_number: Cue number

    Returns:
        JSON with detailed cue information
    """
    logger.info(f"Getting details for cue {cue_number} in list {list_number}")

    connection = get_connection()
    cue = await connection.get_cue_detail(list_number, cue_number)
    return json.dumps(
        {"list_number": list_number, "cue_number": cue_number, "details": cue},
        indent=2,
    )


@mcp.tool()
async def list_groups() -> str:
    """List all groups in the show.

    Returns:
        JSON with all groups
    """
    logger.info("Listing groups")

    connection = get_connection()
    groups = await connection.get_groups()
    return json.dumps(groups, indent=2)


@mcp.tool()
async def get_group_details(group_number: float) -> str:
    """Get group with channel details.

    Args:
        group_number: Group number

    Returns:
        JSON with group details including channels
    """
    logger.info(f"Getting details for group {group_number}")

    connection = get_connection()
    group = await connection.get_group_detail(group_number)
    return json.dumps({"group_number": group_number, "details": group}, indent=2)


@mcp.tool()
async def get_patch_info() -> str:
    """Get complete patch information.

    Returns:
        JSON with all patch data
    """
    logger.info("Getting patch information")

    connection = get_connection()
    patch = await connection.get_patch()
    return json.dumps(patch, indent=2)


@mcp.tool()
async def get_channel_info(channel_number: int) -> str:
    """Get specific channel patch and usage info.

    Args:
        channel_number: Channel number

    Returns:
        JSON with channel patch and usage information
    """
    logger.info(f"Getting info for channel {channel_number}")

    connection = get_connection()
    channel = await connection.get_channel_info(channel_number)

    # Also get usage info
    state_mgr = get_state_manager()
    analyzer = state_mgr.get_analyzer()
    usage = analyzer.analyze_channel_usage(channel_number)

    return json.dumps(
        {"channel_number": channel_number, "patch": channel, "usage": usage},
        indent=2,
    )


# Control Tools


@mcp.tool()
async def fire_cue(cue_number: float, list_number: float = None) -> str:
    """Fire (execute) a specific cue.

    Args:
        cue_number: Cue number to fire
        list_number: Cue list number (defaults to active cue list if not specified)

    Returns:
        Status message

    Examples:
        fire_cue(5)          # Fires cue 5 in the active cue list
        fire_cue(5, 1)       # Fires cue 5 in cue list 1
    """
    state_mgr = get_state_manager()

    # Default to active cue list if not specified
    if list_number is None:
        list_number = state_mgr.get_active_cue_list()
        logger.info(f"Using active cue list: {list_number}")

    logger.info(f"Firing cue {list_number}/{cue_number}")

    connection = get_connection()
    success = await connection.send_command(
        "fire_cue", {"list": list_number, "cue": cue_number}
    )

    if success:
        # Update active cue list context
        state_mgr.set_active_cue_list(list_number)
        return f"Successfully fired cue {list_number}/{cue_number}"
    else:
        return f"Failed to fire cue {list_number}/{cue_number} - console may not be connected"


@mcp.tool()
async def go_to_cue(cue_number: float, list_number: float = None) -> str:
    """Jump to a specific cue without firing it.

    Args:
        cue_number: Cue number to jump to
        list_number: Cue list number (defaults to active cue list if not specified)

    Returns:
        Status message

    Examples:
        go_to_cue(10)        # Go to cue 10 in the active cue list
        go_to_cue(10, 2)     # Go to cue 10 in cue list 2
    """
    state_mgr = get_state_manager()

    # Default to active cue list if not specified
    if list_number is None:
        list_number = state_mgr.get_active_cue_list()
        logger.info(f"Using active cue list: {list_number}")

    logger.info(f"Going to cue {list_number}/{cue_number}")

    connection = get_connection()
    success = await connection.send_command(
        "go_to_cue", {"list": list_number, "cue": cue_number}
    )

    if success:
        # Update active cue list context
        state_mgr.set_active_cue_list(list_number)
        return f"Successfully moved to cue {list_number}/{cue_number}"
    else:
        return f"Failed to go to cue {list_number}/{cue_number} - console may not be connected"


@mcp.tool()
async def stop_cue_list(list_number: float = None) -> str:
    """Stop playback of a cue list.

    Args:
        list_number: Cue list number (defaults to active cue list if not specified)

    Returns:
        Status message

    Examples:
        stop_cue_list()      # Stop the active cue list
        stop_cue_list(2)     # Stop cue list 2
    """
    state_mgr = get_state_manager()

    # Default to active cue list if not specified
    if list_number is None:
        list_number = state_mgr.get_active_cue_list()
        logger.info(f"Using active cue list: {list_number}")

    logger.info(f"Stopping cue list {list_number}")

    connection = get_connection()
    success = await connection.send_command("stop", {"list": list_number})

    if success:
        return f"Successfully stopped cue list {list_number}"
    else:
        return f"Failed to stop cue list {list_number} - console may not be connected"


@mcp.tool()
async def set_channel_level(channel: int, level: float) -> str:
    """Set DMX level for a channel.

    Args:
        channel: Channel number
        level: Level value (0-100)

    Returns:
        Status message
    """
    logger.info(f"Setting channel {channel} to level {level}")

    if not 0 <= level <= 100:
        return f"Error: Level must be between 0 and 100 (got {level})"

    connection = get_connection()
    success = await connection.send_command(
        "set_level", {"channel": channel, "level": level}
    )

    if success:
        return f"Successfully set channel {channel} to {level}%"
    else:
        return f"Failed to set channel {channel} - console may not be connected"


@mcp.tool()
async def update_cue_label(
    cue_number: float, label: str, list_number: float = None
) -> str:
    """Change cue label.

    Args:
        cue_number: Cue number
        label: New label text
        list_number: Cue list number (defaults to active cue list if not specified)

    Returns:
        Status message

    Examples:
        update_cue_label(5, "New Label")       # Update cue 5 in active list
        update_cue_label(5, "New Label", 2)    # Update cue 5 in list 2
    """
    state_mgr = get_state_manager()

    # Default to active cue list if not specified
    if list_number is None:
        list_number = state_mgr.get_active_cue_list()
        logger.info(f"Using active cue list: {list_number}")

    logger.info(f"Updating label for cue {list_number}/{cue_number} to '{label}'")

    connection = get_connection()
    success = await connection.send_command(
        "update_label",
        {"type": "cue", "list": list_number, "cue": cue_number, "label": label},
    )

    if success:
        # Update active cue list context
        state_mgr.set_active_cue_list(list_number)
        return f"Successfully updated label for cue {list_number}/{cue_number} to '{label}'"
    else:
        return f"Failed to update label - console may not be connected"


@mcp.tool()
async def record_cue(
    cue_number: float, label: str = None, list_number: float = None
) -> str:
    """Record a new cue with current channel levels.

    Args:
        cue_number: Cue number to record (e.g., 21)
        label: Optional label for the cue (e.g., "Flash 1")
        list_number: Cue list number (defaults to active cue list if not specified)

    Returns:
        Status message

    Examples:
        record_cue(21)                    # Record cue 21 in active list
        record_cue(21, "Flash 1")         # Record cue 21 with label in active list
        record_cue(21, "Flash 1", 2)      # Record cue 21 with label in list 2
    """
    state_mgr = get_state_manager()

    # Default to active cue list if not specified
    if list_number is None:
        list_number = state_mgr.get_active_cue_list()
        logger.info(f"Using active cue list: {list_number}")

    logger.info(f"Recording cue {list_number}/{cue_number}" + (f" with label '{label}'" if label else ""))

    connection = get_connection()
    command_args = {"list": list_number, "cue": cue_number}
    if label:
        command_args["label"] = label

    success = await connection.send_command("record_cue", command_args)

    if success:
        # Update active cue list context
        state_mgr.set_active_cue_list(list_number)
        msg = f"Successfully recorded cue {list_number}/{cue_number}"
        if label:
            msg += f' with label "{label}"'
        return msg
    else:
        return f"Failed to record cue {list_number}/{cue_number} - console may not be connected"


# Utility Tools


@mcp.tool()
async def set_active_cue_list(list_number: float) -> str:
    """Set the active/current cue list for subsequent operations.

    This allows you to work with a specific cue list without specifying it
    in every command. Once set, commands like fire_cue, record_cue, etc.
    will default to this list.

    Args:
        list_number: Cue list number to make active (e.g., 1, 2, etc.)

    Returns:
        Status message

    Examples:
        set_active_cue_list(1)   # Work with cue list 1
        record_cue(21)           # Records cue 21 in list 1
        fire_cue(5)              # Fires cue 5 in list 1

        set_active_cue_list(2)   # Switch to cue list 2
        record_cue(10)           # Now records cue 10 in list 2
    """
    state_mgr = get_state_manager()
    state_mgr.set_active_cue_list(list_number)

    return f"Active cue list set to {list_number}. Subsequent cue commands will default to this list."


@mcp.tool()
async def get_active_cue_list() -> str:
    """Get the currently active/selected cue list number.

    Returns:
        The active cue list number
    """
    state_mgr = get_state_manager()
    active_list = state_mgr.get_active_cue_list()

    return f"Active cue list is: {active_list}"


@mcp.tool()
async def get_connection_status() -> str:
    """Check Eos connection status.

    Returns:
        JSON with connection status and show info
    """
    logger.info("Checking connection status")

    connection = get_connection()
    state_mgr = get_state_manager()

    state = connection.get_state()
    show_info = state_mgr.get_show_info()

    return json.dumps(
        {
            "connection_state": state.value,
            "is_synchronized": state_mgr.is_synchronized(),
            "show_info": show_info,
        },
        indent=2,
    )


@mcp.tool()
async def reconnect() -> str:
    """Attempt to reconnect to Eos console.

    Returns:
        Status message
    """
    logger.info("Attempting to reconnect to Eos")

    from ..utils.config import load_config

    connection = get_connection()
    state_mgr = get_state_manager()

    # Disconnect first
    await connection.disconnect()

    # Reconnect
    config = load_config()
    success = await connection.connect(config["eos_host"], config["eos_port"])

    if success:
        # Resync data
        await state_mgr.initial_sync()
        return "Successfully reconnected to Eos and resynced data"
    else:
        return "Failed to reconnect to Eos"
