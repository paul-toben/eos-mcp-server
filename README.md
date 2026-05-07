# ETC Eos MCP Server

An MCP (Model Context Protocol) server that enables LLMs like Claude to access and control ETC Eos lighting consoles in real-time via OSC (Open Sound Control).

## Overview

This server provides comprehensive show data analysis capabilities, allowing you to ask complex questions about your lighting show:

- **"Is channel 3 used in preset 23?"** → Find channels within presets
- **"Show me all presets used in cues 123 through 154"** → Analyze preset usage across cue ranges
- **"Which cues use focus preset 10?"** → Track preset usage throughout the show
- **"Where is channel 15 used?"** → Complete channel usage analysis
- **"Compare cue 10 and cue 20"** → Compare cues and show differences

## Features

### Analytical Capabilities (Primary Focus)
- Find channels in presets
- Find presets used in cue ranges
- Track channel usage across cues, presets, and groups
- Analyze preset usage patterns
- Compare cues
- Search by label
- Comprehensive usage analysis

### Show Data Access
- Query cue lists and cues with full detail
- Access groups and patch information
- Browse presets (intensity, focus, color, beam)
- Real-time synchronization with Eos console

### Console Control
- Fire and navigate cues
- Set channel levels
- Update labels
- Record cues

## Architecture

The server uses a layered architecture:

```
Claude (MCP Client)
    ↓
MCP Server (FastMCP)
    ↓
State Manager + Analyzer ← Cache with Indexing
    ↓
Connection Interface (Abstract)
    ↓
Python-OSC Implementation → ETC Eos Console
```

**Key Design Features:**
- Abstract connection interface allows future integration with ETC's EosSyncLib (C++)
- Comprehensive caching with indexing for fast lookups
- Analysis engine for complex show data queries
- Real-time synchronization of detailed show data

## Installation

### Prerequisites
- Python 3.10 or higher
- Poetry (for dependency management)
- ETC Eos console or simulator with OSC enabled

### Setup

1. Clone the repository:
```bash
cd /path/to/eos-mcp-server
```

2. Install dependencies:
```bash
poetry install
```

3. Configure connection:
```bash
cp .env.example .env
# Edit .env with your Eos console IP address
```

Example `.env`:
```
EOS_HOST=10.0.1.234
EOS_PORT=3032
EOS_AUTO_CONNECT=true
LOG_LEVEL=INFO
```

4. Test the server:
```bash
poetry run eos-mcp-server
```

## Configuration

### Eos Console Setup

1. Enable OSC on your Eos console:
   - Go to `Setup → System Settings → Show Control`
   - Enable OSC TX and RX
   - Set OSC UDP TX Port to `3032` (or your preferred port)
   - Note the console's IP address

2. Configure the server to connect to your console by editing `.env`

### Claude Desktop Integration

Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "eos-lighting": {
      "command": "poetry",
      "args": ["run", "eos-mcp-server"],
      "cwd": "/path/to/eos-mcp-server",
      "env": {
        "EOS_HOST": "10.0.1.234",
        "EOS_PORT": "3032",
        "EOS_AUTO_CONNECT": "true"
      }
    }
  }
}
```

Restart Claude Desktop after updating the configuration.

## Usage Examples

### Analytical Queries

Ask Claude:

```
"Is channel 3 used in focus preset 23?"
```

```
"Show me all presets used in cues 123 through 154"
```

```
"Which cues use channel 15?"
```

```
"Give me a complete analysis of channel 5 - where is it used?"
```

```
"Compare cue 10 and cue 20 in list 1"
```

```
"Search for all cues, groups, and presets labeled 'downstage'"
```

### Show Data Queries

```
"What cue lists are in the show?"
```

```
"Show me all cues in list 1"
```

```
"What's in group 5?"
```

```
"Show me the patch information"
```

### Console Control

```
"Fire cue 5 in list 1"
```

```
"Set channel 10 to 75%"
```

```
"Update the label for cue 5 to 'Scene 1'"
```

## MCP Tools

The server provides these MCP tools:

### Analytical Tools
- `find_channels_in_preset` - Find channels in a preset
- `find_presets_in_cue_range` - Find presets in cue range
- `find_cues_using_channel` - Find cues using a channel
- `find_cues_using_preset` - Find cues using a preset
- `find_cues_using_group` - Find cues using a group
- `analyze_channel_usage` - Complete channel usage analysis
- `compare_cues` - Compare two cues
- `search_by_label` - Search by label text

### Query Tools
- `list_cue_lists` - List all cue lists
- `get_cue_list` - Get cue list details
- `get_cue_details` - Get specific cue
- `list_groups` - List all groups
- `get_group_details` - Get group details
- `get_patch_info` - Get patch information
- `get_channel_info` - Get channel details

### Control Tools
- `fire_cue` - Fire a cue
- `go_to_cue` - Jump to a cue
- `stop_cue_list` - Stop playback
- `set_channel_level` - Set channel level
- `update_cue_label` - Update cue label
- `record_cue` - Record new cue

### Utility Tools
- `get_connection_status` - Check connection
- `reconnect` - Reconnect to console

## MCP Resources

Access show data via URI scheme:

- `eos://show/info` - Show metadata
- `eos://status` - Connection status
- `eos://cuelists` - All cue lists
- `eos://cuelists/{list}` - Specific cue list
- `eos://cuelists/{list}/cues/{cue}` - Specific cue
- `eos://groups` - All groups
- `eos://groups/{group}` - Specific group
- `eos://patch` - Patch information
- `eos://patch/channels/{channel}` - Channel info

## MCP Prompts

Pre-built prompt templates:

- `analyze_show_structure` - Analyze show relationships
- `create_cue` - Create new cue
- `modify_scene` - Modify lighting levels
- `cue_list_overview` - Get cue list overview
- `find_usage` - Find element usage

## Development

### Project Structure

```
eos-mcp-server/
├── src/eos_mcp/
│   ├── connection/        # Connection implementations
│   │   ├── base.py       # Abstract interface
│   │   └── python_osc.py # Python-OSC implementation
│   ├── models/           # Data models
│   ├── state/            # State management
│   │   ├── manager.py    # Sync manager
│   │   ├── cache.py      # Data cache
│   │   └── analyzer.py   # Analysis engine
│   ├── mcp/              # MCP interface
│   │   ├── tools.py      # Tool definitions
│   │   ├── resources.py  # Resource providers
│   │   └── prompts.py    # Prompt templates
│   ├── utils/            # Utilities
│   └── server.py         # Main entry point
└── tests/                # Test suite
```

### Running Tests

```bash
poetry run pytest
```

### Future: EosSyncLib Integration

The abstract connection interface allows swapping the Python-OSC implementation with ETC's official EosSyncLib (C++) in the future:

1. Create Python bindings using pybind11
2. Implement the `EosConnection` interface
3. Update configuration to use new connection type
4. No changes needed to MCP tools, resources, or business logic

## Troubleshooting

### Connection Issues

1. **Check Eos console OSC settings** - Ensure OSC is enabled and port is correct
2. **Verify network connectivity** - Ping the console IP address
3. **Check firewall** - Ensure UDP port 3032 is not blocked
4. **Review logs** - Check stderr output for connection errors

### Sync Issues

1. **Increase sync timeout** - Set `EOS_SYNC_TIMEOUT=60` in `.env`
2. **Check console response** - Verify console is sending OSC data
3. **Manual sync** - Use the `reconnect` tool to force resync

### Claude Desktop Issues

1. **Restart Claude Desktop** - After config changes
2. **Check config syntax** - Validate JSON format
3. **Review MCP logs** - Look for server startup errors

## Contributing

Contributions welcome! Areas for improvement:

- Enhanced OSC message parsing for specific Eos versions
- Additional analytical queries
- Performance optimizations
- EosSyncLib integration
- Unit and integration tests

## License

MIT License - See LICENSE file for details

## References

- [ETC Eos Family](https://www.etcconnect.com/Products/Consoles/Eos-Family/)
- [MCP Protocol](https://modelcontextprotocol.io/)
- [FastMCP Framework](https://github.com/jlowin/fastmcp)
- [python-osc](https://github.com/attwad/python-osc)
- [Eos OSC Documentation](https://github.com/ETCLabs/EosSyncLib)

## Support

For issues and questions:
- GitHub Issues: [Create an issue](#)
- ETC Forum: [ETC Community](https://community.etcconnect.com/)

---

Built with ❤️ for lighting programmers who want to leverage AI for complex show analysis.
