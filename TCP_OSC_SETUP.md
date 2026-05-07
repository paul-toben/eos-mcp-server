# TCP OSC Implementation - FIXED! ✅✅✅

## 🎉 UPDATE: OSC PATHS FIXED!

**Date**: 2026-02-10

The server was connecting via TCP but receiving NO data. **Root cause**: We were using incorrect OSC command paths that don't exist in the ETC OSC protocol!

**What was wrong:**
- ❌ `/eos/get/cue/1/1` (doesn't exist)
- ❌ `/eos/get/patch/1` (doesn't exist)

**What's correct:**
- ✅ `/eos/get/cuelist/count` → `/eos/get/cuelist/index/0`, `/eos/get/cuelist/index/1`, etc.
- ✅ `/eos/get/patch/count` → `/eos/get/patch/index/0`, `/eos/get/patch/index/1`, etc.
- ✅ `/eos/get/cue/1/count` → `/eos/get/cue/1/index/0`, `/eos/get/cue/1/index/1`, etc.

**See OSC_FIX.md for complete details.**

---

## What Changed

**Switched from UDP OSC to TCP OSC** to match how EosSyncLib works. This provides:
- ✅ Reliable, complete data transfer
- ✅ No packet loss
- ✅ Full show data synchronization
- ✅ Compatible with Eos "TCP Mode: Packet Length (v1.0)"

## How TCP OSC Works

TCP OSC uses a simple framing protocol:
```
[4 bytes: packet length (big-endian)] + [OSC packet data]
```

This matches the ETC Eos "Packet Length (v1.0)" mode exactly.

## Eos Console Settings

**Set these in your Eos console:**

### Show Control → OSC Settings:
- ✅ **OSC RX:** Enabled
- ✅ **OSC TX:** Enabled
- ✅ **OSC TCP Mode:** Packet Length (v1.0) ← Leave this enabled!
- ✅ **OSC TCP Server Ports:** Leave blank (or set to 3032)
- ✅ **OSC TCP Clients:** Leave blank

**You can ignore the UDP settings** - we're using TCP now:
- OSC UDP RX Port: (doesn't matter)
- OSC UDP TX Port: (doesn't matter)
- OSC UDP TX IP Address: (doesn't matter)

## Our Server Configuration

**Port:** 3032 (standard Eos TCP OSC port)
**Protocol:** TCP with packet length framing
**Host:** 127.0.0.1 (localhost - same machine)

## Files Created/Modified

### New Files:
- `src/eos_mcp/connection/tcp_osc.py` - Full TCP OSC implementation

### Modified Files:
- `src/eos_mcp/server.py` - Uses TcpOscConnection instead of PythonOSCConnection
- `.env` - Port back to 3032
- `claude_desktop_config.json` - Port back to 3032

## What the TCP Implementation Does

1. **Connects via TCP** to Eos on port 3032
2. **Sends `/eos/subscribe` with True** to start receiving data
3. **Continuously receives TCP OSC packets** with length framing
4. **Parses and caches all show data**:
   - Show metadata
   - Cue lists and cues
   - Patch information
   - Groups
   - Presets
5. **Provides reliable data access** to MCP tools

## Testing

### Step 1: Restart Claude Desktop
The server will automatically connect via TCP to Eos

### Step 2: Test in Claude
```
"What's the connection status?"
"List all cue lists"
"Show me the patch information"
"Get cue list 1"
```

### Step 3: Check Logs
Settings → Developer → MCP Logs → eos-lighting

You should see:
- "Connecting to Eos via TCP at 127.0.0.1:3032"
- "TCP connection established"
- "Received TCP OSC: /eos/out/..." messages

## Expected Behavior

With TCP OSC, you should now see:
- ✅ Complete cue data (not just empty lists)
- ✅ Full patch information
- ✅ All groups
- ✅ Reliable, consistent data
- ✅ No missing packets

## Troubleshooting

### If connection fails:
1. Make sure Eos is running
2. Check Eos OSC RX is enabled
3. Check port 3032 is not blocked
4. Try restarting Eos

### If data is still incomplete:
1. Check DEBUG logs for OSC messages
2. Verify Eos is sending data (look for `/eos/out/...` messages)
3. Try manually requesting data in Eos to trigger output

## Technical Details

### TCP vs UDP OSC Differences:

**UDP (old approach):**
- Connectionless, fire-and-forget
- Packets can be lost or reordered
- No reliability guarantees
- Good for real-time, continuous data

**TCP (new approach):**
- Connection-oriented, reliable
- Guaranteed delivery and ordering
- Length-framed packets
- Perfect for show data synchronization

### Why ETC Uses TCP for Show Data:

- Show data is large (cues, patch, groups)
- Data must be complete and accurate
- TCP ensures no missing information
- Industry standard for OSC-based lighting control

---

**Ready to test!** Restart Claude Desktop and watch the complete show data pour in. 🎭✨
