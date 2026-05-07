# ETC Eos MCP Server - Setup Complete! ✅

## Configuration Summary

### Server Configuration (.env)
```
EOS_HOST=10.0.1.127
EOS_PORT=3032
EOS_AUTO_CONNECT=true
LOG_LEVEL=INFO
```

### Claude Desktop Configuration
Location: `~/Library/Application Support/Claude/claude_desktop_config.json`

```json
"eos-lighting": {
  "command": "/Users/paultoben/Library/CloudStorage/Dropbox/Programming Projects/eos-mcp-server/venv/bin/eos-mcp-server",
  "env": {
    "EOS_HOST": "10.0.1.127",
    "EOS_PORT": "3032",
    "EOS_AUTO_CONNECT": "true",
    "LOG_LEVEL": "INFO"
  }
}
```

## Next Steps

### 1. Ensure Eos Console is Ready
- Console IP: **10.0.1.127**
- OSC Port: **3032**
- OSC TX/RX: **Enabled** (in System Settings → Show Control)

### 2. Restart Claude Desktop
**IMPORTANT:** You must restart Claude Desktop for the configuration to take effect.

1. Quit Claude Desktop completely
2. Relaunch Claude Desktop
3. The Eos MCP Server will automatically start when Claude launches

### 3. Verify Connection in Claude

Open Claude Desktop and ask:

```
"What's the connection status to the Eos console?"
```

If connected, you'll see:
- Connection state: "connected" or "synchronized"
- Show info from your console

### 4. Test Analytical Tools

Try these queries:

**Basic Queries:**
```
"List all cue lists"
"Show me the patch information"
"What groups are in the show?"
```

**Analytical Queries (Primary Feature):**
```
"Is channel 3 used in focus preset 10?"
"Show me all presets used in cues 1 through 50"
"Where is channel 15 used in the show?"
"Which cues use color preset 5?"
"Give me a complete usage analysis for channel 10"
"Compare cue 5 and cue 10 in list 1"
"Search for all items labeled 'downstage'"
```

**Control Commands:**
```
"Fire cue 5 in list 1"
"Set channel 10 to 75%"
"Go to cue 20 in list 1"
```

## Available Tools (23 total)

### Analytical Tools (Primary Focus)
- `find_channels_in_preset` - Find all channels in a preset
- `find_presets_in_cue_range` - Find presets used in cue range
- `find_cues_using_channel` - Find cues using a channel
- `find_cues_using_preset` - Find cues using a preset
- `find_cues_using_group` - Find cues using a group
- `analyze_channel_usage` - Complete channel usage analysis
- `compare_cues` - Compare two cues
- `search_by_label` - Search by label text

### Query Tools
- `list_cue_lists` - List all cue lists
- `get_cue_list` - Get cue list with all cues
- `get_cue_details` - Get specific cue details
- `list_groups` - List all groups
- `get_group_details` - Get group details
- `get_patch_info` - Get patch information
- `get_channel_info` - Get channel details

### Control Tools
- `fire_cue` - Fire/execute a cue
- `go_to_cue` - Jump to a cue
- `stop_cue_list` - Stop playback
- `set_channel_level` - Set channel DMX level
- `update_cue_label` - Update cue label
- `record_cue` - Record new cue

### Utility Tools
- `get_connection_status` - Check connection status
- `reconnect` - Reconnect to console

## Troubleshooting

### If Claude Desktop doesn't see the server:
1. Check the config file syntax (JSON must be valid)
2. Restart Claude Desktop completely
3. Check MCP logs in Claude Desktop settings

### If connection fails:
1. Verify Eos console IP: `ping 10.0.1.127`
2. Check OSC is enabled on console
3. Verify port 3032 is not blocked
4. Ask Claude: "Reconnect to the Eos console"

### If tools don't work:
1. Check connection status first
2. Wait for initial sync to complete
3. Use reconnect tool if needed

## Server Management

### Manual Server Test (without Claude)
```bash
cd /Users/paultoben/Library/CloudStorage/Dropbox/Programming\ Projects/eos-mcp-server
source venv/bin/activate
python test_mcp_client.py
```

### View Server Logs
Logs are written to stderr when the server runs. To see them:
1. Open Claude Desktop
2. Go to Settings → Developer → MCP Logs
3. Look for "eos-lighting" server logs

## Success! 🎉

Your ETC Eos MCP Server is configured and ready to:
- Connect to your Eos console at 10.0.1.127
- Answer complex analytical questions about your show
- Control the console via natural language
- Provide real-time show data access

**Just restart Claude Desktop and start asking questions!** 🎭✨

---

Last configured: February 10, 2026
Server version: 0.1.0
