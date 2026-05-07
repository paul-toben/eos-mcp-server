# Context-Aware Cue List Operations

## Overview

The MCP server now **remembers which cue list you're working with**, so you don't have to specify it every time!

## How It Works

### Active Cue List Tracking

The server maintains an **"active cue list"** state that:
- Defaults to cue list **1** on startup
- Automatically updates when you perform operations on a specific list
- Can be explicitly set using the `set_active_cue_list` tool

### Smart Defaulting

When you use cue commands **without specifying a list number**, they automatically use the active cue list:

```
# Before (had to specify list every time):
record_cue(1, 21)      # List 1, cue 21
record_cue(1, 22)      # List 1, cue 22
record_cue(1, 23)      # List 1, cue 23

# Now (smart defaults):
set_active_cue_list(1)  # Set list 1 as active
record_cue(21)          # Records in list 1 automatically
record_cue(22)          # Records in list 1 automatically
record_cue(23)          # Records in list 1 automatically
```

---

## New Tools

### 1. `set_active_cue_list(list_number)`

Explicitly set which cue list you want to work with.

**Examples:**
```python
set_active_cue_list(1)   # Work with cue list 1
set_active_cue_list(2)   # Switch to cue list 2
```

**Natural language:**
- "Set active cue list to 1"
- "Switch to cue list 2"
- "I want to work with cue list 3"

---

### 2. `get_active_cue_list()`

Check which cue list is currently active.

**Example:**
```python
get_active_cue_list()   # Returns: "Active cue list is: 1"
```

**Natural language:**
- "What cue list am I working with?"
- "Which cue list is active?"

---

## Updated Tools (Context-Aware)

All cue-related tools now support **optional list numbers** that default to the active list:

### `fire_cue(cue_number, list_number=None)`

**Before:**
```python
fire_cue(1, 5)    # Had to specify list
```

**Now:**
```python
fire_cue(5)       # Uses active list
fire_cue(5, 2)    # Explicitly use list 2
```

**Natural language:**
- "Fire cue 5" → Uses active list
- "Fire cue 5 in list 2" → Explicitly uses list 2

---

### `record_cue(cue_number, label=None, list_number=None)`

**Before:**
```python
record_cue(1, 21, "Flash 1")    # Had to specify list
```

**Now:**
```python
record_cue(21, "Flash 1")       # Uses active list
record_cue(21, "Flash 1", 2)    # Explicitly use list 2
```

**Natural language:**
- "Record cue 21" → Uses active list
- "Record cues 21 through 31" → All use active list
- "Record cue 21 with label Flash 1" → Uses active list
- "Record cue 50 in list 2" → Explicitly uses list 2

---

### `go_to_cue(cue_number, list_number=None)`

**Now:**
```python
go_to_cue(10)       # Uses active list
go_to_cue(10, 2)    # Explicitly use list 2
```

---

### `update_cue_label(cue_number, label, list_number=None)`

**Now:**
```python
update_cue_label(5, "New Label")       # Uses active list
update_cue_label(5, "New Label", 2)    # Explicitly use list 2
```

---

### `stop_cue_list(list_number=None)`

**Now:**
```python
stop_cue_list()     # Stops active list
stop_cue_list(2)    # Explicitly stop list 2
```

---

## Automatic Context Updates

The active cue list **automatically updates** when you perform operations on a specific list:

```
# Start with list 1 active (default)
get_active_cue_list()    # Returns: 1

# Fire a cue in list 2
fire_cue(5, 2)           # Explicitly use list 2

# Now list 2 is automatically active!
get_active_cue_list()    # Returns: 2

# Subsequent commands use list 2
record_cue(21)           # Records cue 21 in list 2 (not list 1!)
```

This is smart context tracking - the server **learns which list you're working with** based on your actions.

---

## Real-World Usage Examples

### Example 1: Creating Multiple Cues

**Before (verbose):**
```
"Record cue 21 in list 1 with label Flash 1"
"Record cue 22 in list 1 with label Flash 2"
"Record cue 23 in list 1 with label Flash 3"
```

**Now (concise):**
```
"I'm working with cue list 1"
"Record cues 21 through 23, labeled Flash 1, Flash 2, Flash 3"
```

The server understands you're working with list 1 for all three cues!

---

### Example 2: Switching Between Lists

```
"Set active cue list to 1"
"Record cue 10"              # List 1
"Record cue 11"              # List 1

"Switch to cue list 2"
"Record cue 20"              # List 2
"Fire cue 5"                 # List 2

"Back to cue list 1"
"Fire cue 10"                # List 1
```

---

### Example 3: The Problem This Solves

**Your original request:**
> "Record cues 21 through 31, labeled Flash 1, Flash 2, etc."

**Without context awareness:**
- You'd have to say: "Record cue 1/21 with label Flash 1, record cue 1/22 with label Flash 2..." (repetitive!)

**With context awareness:**
- Server knows you're working with list 1
- Just says: "Record cue 21 with label Flash 1, record cue 22 with label Flash 2..."
- Much more natural!

---

## Implementation Details

### State Manager
- Added `_active_cue_list` field to track current list (defaults to 1.0)
- Added `get_active_cue_list()` and `set_active_cue_list()` methods

### MCP Tools
- Updated parameter order: `cue_number` comes first (required), `list_number` comes last (optional)
- All tools check if `list_number is None` and default to `state_mgr.get_active_cue_list()`
- Successful operations automatically update the active list via `state_mgr.set_active_cue_list()`

### Files Changed
- `src/eos_mcp/state/manager.py` - Added context tracking
- `src/eos_mcp/mcp/tools.py` - Updated all cue tools + added new tools

---

## Testing

After restarting Claude Desktop, try:

1. **Check default active list:**
   ```
   "What cue list am I working with?"
   # Expected: "Active cue list is: 1"
   ```

2. **Record cues without specifying list:**
   ```
   "Record cue 50"
   # Expected: Records cue 1/50
   ```

3. **Switch to a different list:**
   ```
   "Set active cue list to 2"
   "Record cue 60"
   # Expected: Records cue 2/60
   ```

4. **Create multiple cues (the original request!):**
   ```
   "I'm working with cue list 1"
   "Create cues 21 through 31, labeled Flash 1 through Flash 11"
   # Expected: All cues recorded in list 1 with labels
   ```

---

## Benefits

✅ **More natural language** - "Record cue 21" instead of "Record cue 1/21"
✅ **Less repetition** - Set the list once, work with many cues
✅ **Context awareness** - Server learns from your actions
✅ **Backwards compatible** - Can still explicitly specify lists when needed
✅ **Automatic updates** - Active list follows your work

---

**Status**: ✅ IMPLEMENTED - Ready to test!

Restart Claude Desktop and try: "Create cues 21 through 31 labeled Flash 1 through Flash 11" 🎭✨
