"""Global references for MCP components."""

# These will be set by the server before importing tools/resources/prompts
mcp = None
get_connection = None
get_state_manager = None


def set_globals(mcp_instance, connection_getter, state_manager_getter):
    """Set global references for use by tools, resources, and prompts.

    Args:
        mcp_instance: FastMCP server instance
        connection_getter: Function to get connection
        state_manager_getter: Function to get state manager
    """
    global mcp, get_connection, get_state_manager
    mcp = mcp_instance
    get_connection = connection_getter
    get_state_manager = state_manager_getter
