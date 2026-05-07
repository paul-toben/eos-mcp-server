"""MCP resource definitions for Eos show data access."""

import json
import logging
from ._globals import mcp, get_connection, get_state_manager

logger = logging.getLogger(__name__)


@mcp.resource("eos://show/info")
async def get_show_info_resource() -> str:
    """Get show metadata.

    Returns:
        JSON with show name, version, and other metadata
    """
    logger.info("Resource request: show info")
    state_mgr = get_state_manager()
    show_info = state_mgr.get_show_info()
    return json.dumps(show_info, indent=2)


@mcp.resource("eos://status")
async def get_status_resource() -> str:
    """Get connection and synchronization status.

    Returns:
        JSON with connection state and sync status
    """
    logger.info("Resource request: status")
    connection = get_connection()
    state_mgr = get_state_manager()

    status = {
        "connection_state": connection.get_state().value,
        "is_synchronized": state_mgr.is_synchronized(),
        "show_info": state_mgr.get_show_info(),
    }
    return json.dumps(status, indent=2)


@mcp.resource("eos://cuelists")
async def get_cuelists_resource() -> str:
    """Get all cue lists.

    Returns:
        JSON with all cue lists
    """
    logger.info("Resource request: cuelists")
    connection = get_connection()
    cue_lists = await connection.get_cue_lists()
    return json.dumps(cue_lists, indent=2)


@mcp.resource("eos://cuelists/{list_id}")
async def get_cuelist_resource(list_id: str) -> str:
    """Get specific cue list with all cues.

    Args:
        list_id: Cue list number

    Returns:
        JSON with cue list details
    """
    logger.info(f"Resource request: cue list {list_id}")
    connection = get_connection()
    cues = await connection.get_cues(float(list_id))
    return json.dumps({"list_id": float(list_id), "cues": cues}, indent=2)


@mcp.resource("eos://cuelists/{list_id}/cues/{cue_id}")
async def get_cue_resource(list_id: str, cue_id: str) -> str:
    """Get specific cue details.

    Args:
        list_id: Cue list number
        cue_id: Cue number

    Returns:
        JSON with cue details
    """
    logger.info(f"Resource request: cue {cue_id} in list {list_id}")
    connection = get_connection()
    cue = await connection.get_cue_detail(float(list_id), float(cue_id))
    return json.dumps(
        {"list_id": float(list_id), "cue_id": float(cue_id), "details": cue},
        indent=2,
    )


@mcp.resource("eos://groups")
async def get_groups_resource() -> str:
    """Get all groups.

    Returns:
        JSON with all groups
    """
    logger.info("Resource request: groups")
    connection = get_connection()
    groups = await connection.get_groups()
    return json.dumps(groups, indent=2)


@mcp.resource("eos://groups/{group_id}")
async def get_group_resource(group_id: str) -> str:
    """Get specific group details.

    Args:
        group_id: Group number

    Returns:
        JSON with group details
    """
    logger.info(f"Resource request: group {group_id}")
    connection = get_connection()
    group = await connection.get_group_detail(float(group_id))
    return json.dumps({"group_id": float(group_id), "details": group}, indent=2)


@mcp.resource("eos://patch")
async def get_patch_resource() -> str:
    """Get patch information.

    Returns:
        JSON with all patch data
    """
    logger.info("Resource request: patch")
    connection = get_connection()
    patch = await connection.get_patch()
    return json.dumps(patch, indent=2)


@mcp.resource("eos://patch/channels/{channel_id}")
async def get_channel_resource(channel_id: str) -> str:
    """Get specific channel information.

    Args:
        channel_id: Channel number

    Returns:
        JSON with channel patch and usage data
    """
    logger.info(f"Resource request: channel {channel_id}")
    connection = get_connection()
    channel = await connection.get_channel_info(int(channel_id))

    # Include usage analysis
    state_mgr = get_state_manager()
    analyzer = state_mgr.get_analyzer()
    usage = analyzer.analyze_channel_usage(int(channel_id))

    return json.dumps(
        {"channel": int(channel_id), "patch": channel, "usage": usage}, indent=2
    )
