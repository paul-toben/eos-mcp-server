"""MCP prompt templates for common lighting tasks."""

import logging
from ._globals import mcp

logger = logging.getLogger(__name__)


@mcp.prompt()
def analyze_show_structure() -> str:
    """Prompt template for analyzing show structure and relationships."""
    return """I'll help you analyze the structure of your lighting show. I can answer questions like:

- "Is channel 3 used in preset 23?"
- "Show me all presets used in cues 123 through 154"
- "Which cues use focus preset 10?"
- "What channels are active in cue 50?"
- "Where is channel 15 used throughout the show?"
- "Compare cue 10 and cue 20"
- "Search for all items labeled 'downstage'"

What would you like to know about your show?"""


@mcp.prompt()
def create_cue() -> str:
    """Prompt template for creating a new lighting cue."""
    return """I'll help you create a new lighting cue. I need the following information:

1. **Cue list number** (e.g., 1)
2. **Cue number** (e.g., 10 or 10.5)
3. **Cue label** (optional)
4. **Channel levels** (which channels at what intensities)
5. **Fade time** (optional)

Please provide the details and I'll record the cue for you."""


@mcp.prompt()
def modify_scene() -> str:
    """Prompt template for modifying a lighting scene."""
    return """I'll help you modify lighting levels. You can:

- Set individual channel levels: "Set channel 5 to 75%"
- Adjust multiple channels
- Record changes to a cue

What changes would you like to make?"""


@mcp.prompt()
def cue_list_overview() -> str:
    """Prompt template for getting a cue list overview."""
    return """I'll provide an overview of a cue list. Which cue list would you like to see?

I can show you:
- All cues in the list
- Cue labels and numbers
- Relationships between cues
- Which presets are used
- Channel usage across the list

Enter the cue list number (e.g., 1):"""


@mcp.prompt()
def find_usage() -> str:
    """Prompt template for finding where elements are used."""
    return """I'll help you find where show elements are used. I can track:

- **Channels**: "Where is channel 15 used?"
- **Presets**: "Which cues use color preset 5?"
- **Groups**: "Where is group 3 referenced?"

What would you like to find?"""
