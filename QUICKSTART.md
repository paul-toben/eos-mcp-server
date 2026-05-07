# Quick Start Guide

Get the ETC Eos MCP Server running in 5 minutes.

## Prerequisites

- Python 3.10 or higher
- ETC Eos console or simulator with OSC enabled
- Claude Desktop (optional, for MCP integration)

## Step 1: Install Dependencies

Choose one option:

### Option A: Using Poetry (Recommended)
```bash
cd eos-mcp-server
poetry install
```

### Option B: Using pip
```bash
cd eos-mcp-server
pip install -r requirements.txt
```

## Step 2: Configure Connection

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` with your Eos console IP address:
```bash
# Example configuration
EOS_HOST=10.0.1.234        # Your Eos console IP
EOS_PORT=3032              # OSC port (usually 3032)
EOS_AUTO_CONNECT=true      # Connect on startup
LOG_LEVEL=INFO             # Logging level
```

## Step 3: Configure Eos Console

1. On your Eos console, go to: **Setup → System Settings → Show Control**

2. Enable OSC:
   - ✅ Enable OSC TX (transmit)
   - ✅ Enable OSC RX (receive)
   - Set **OSC UDP TX Port** to `3032`

3. Note the console's IP address (shown in network settings)

## Step 4: Test the Server

Run the server directly to test connection:

```bash
# Using Poetry
poetry run eos-mcp-server

# Or using Python
python -m eos_mcp.server
```

You should see:
```
2024-01-01 12:00:00 - eos_mcp - INFO - Eos MCP Server starting...
2024-01-01 12:00:00 - eos_mcp - INFO - Auto-connecting to Eos at 10.0.1.234:3032
2024-01-01 12:00:00 - eos_mcp - INFO - OSC server listening on port 3033
2024-01-01 12:00:00 - eos_mcp - INFO - Successfully connected to Eos
2024-01-01 12:00:00 - eos_mcp - INFO - Connected to Eos, starting initial sync...
2024-01-01 12:00:00 - eos_mcp - INFO - Initial sync complete
```

Press `Ctrl+C` to stop.

## Step 5: Configure Claude Desktop

1. Open Claude Desktop configuration:
   - macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`
   - Windows: `%APPDATA%/Claude/claude_desktop_config.json`
   - Linux: `~/.config/Claude/claude_desktop_config.json`

2. Add the Eos MCP server:
```json
{
  "mcpServers": {
    "eos-lighting": {
      "command": "poetry",
      "args": ["run", "eos-mcp-server"],
      "cwd": "/full/path/to/eos-mcp-server",
      "env": {
        "EOS_HOST": "10.0.1.234",
        "EOS_PORT": "3032",
        "EOS_AUTO_CONNECT": "true"
      }
    }
  }
}
```

**Important:** Replace `/full/path/to/eos-mcp-server` with the actual path!

3. Restart Claude Desktop

## Step 6: Test with Claude

Open Claude Desktop and try these queries:

### Basic Queries
```
"What cue lists are available?"
"Show me all cues in list 1"
"What's the patch information?"
```

### Analytical Queries (Primary Feature)
```
"Is channel 3 used in focus preset 23?"
"Show me all presets used in cues 100 through 150"
"Where is channel 15 used in the show?"
"Which cues use color preset 5?"
"Give me a complete usage analysis for channel 10"
```

### Control Commands
```
"Fire cue 5 in list 1"
"Set channel 10 to 75%"
"Update the label for cue 5 to 'Opening Scene'"
```

## Troubleshooting

### Connection Issues

**Problem:** Server can't connect to Eos

**Solutions:**
1. Verify Eos console IP address: `ping 10.0.1.234`
2. Check OSC is enabled on console
3. Verify port 3032 is not blocked by firewall
4. Check `.env` configuration is correct
5. Try connecting manually on console network

**Problem:** Server starts but no data

**Solutions:**
1. Increase sync timeout: `EOS_SYNC_TIMEOUT=60` in `.env`
2. Check Eos console is responding to OSC requests
3. Review logs for errors (stderr output)

### Claude Desktop Issues

**Problem:** Server doesn't appear in Claude

**Solutions:**
1. Verify JSON syntax in config file (use a JSON validator)
2. Check the `cwd` path is correct and absolute
3. Restart Claude Desktop completely
4. Check MCP logs in Claude Desktop settings

**Problem:** Tools work but give errors

**Solutions:**
1. Ensure server is connected to Eos (check connection_status tool)
2. Wait for initial sync to complete
3. Use reconnect tool if connection was lost

### Debugging

**Enable debug logging:**
```bash
# In .env
LOG_LEVEL=DEBUG
```

**Check connection status:**
Ask Claude: `"What's the connection status?"`

**Manual reconnect:**
Ask Claude: `"Reconnect to the Eos console"`

## Example Use Cases

### Scenario 1: Finding Channel Usage

**Question:** "Where is channel 25 used in my show?"

**What happens:**
1. Claude calls `analyze_channel_usage(25)`
2. Server searches cache indexes
3. Returns:
   - Patch information
   - All cues using the channel
   - All presets containing the channel
   - All groups including the channel
   - Usage statistics

### Scenario 2: Preset Analysis

**Question:** "Show me all presets used in cues 100-200"

**What happens:**
1. Claude calls `find_presets_in_cue_range(1, 100, 200)`
2. Server scans cues 100-200 in list 1
3. Extracts all preset references
4. Returns organized by type (intensity, focus, color, beam)

### Scenario 3: Cross-Reference Query

**Question:** "Is channel 5 in focus preset 10?"

**What happens:**
1. Claude calls `find_channels_in_preset("focus", 10)`
2. Server retrieves preset 10 data
3. Extracts all channels with their values
4. Returns whether channel 5 is present and its parameters

## Next Steps

- Read [README.md](README.md) for full documentation
- Review [IMPLEMENTATION.md](IMPLEMENTATION.md) for architecture details
- Check example queries in README
- Experiment with analytical tools
- Try controlling your show from Claude

## Getting Help

- Check logs (stderr output when running server)
- Review troubleshooting section above
- Read full README documentation
- Open an issue on GitHub

## Tips for Success

1. **Start Simple:** Test basic queries before complex analysis
2. **Verify Sync:** Check connection status before running queries
3. **Use Labels:** Label your cues/groups/presets for easier searching
4. **Be Specific:** Provide cue list numbers, channel numbers explicitly
5. **Iterate:** Claude can chain multiple queries for complex analysis

---

**You're ready to go!** Start analyzing your lighting show with AI-powered queries. 🎭✨
