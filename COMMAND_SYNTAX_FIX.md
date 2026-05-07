# ETC Eos Command Syntax Fixes

## Problem

Commands were failing because we were using **incorrect Eos command-line syntax**. The console couldn't understand commands like `"record cue 1.0 cue 2"` or `"cue 1 cue 5 go"`.

## Root Cause

**ETC Eos uses SLASH NOTATION (`/`) to separate cue list numbers from cue numbers**, not the word "cue".

## Correct Eos Command Syntax

According to [ETC documentation](https://www.etcconnect.com/WebDocs/Controls/EosFamilyOnlineHelp/en/Content/12_Cues_and_Cue_Lists/About_Cues_and_Cue_Lists.htm):

### Slash Notation Format
```
Cue {list} / {cue}
```

The slash (`/`) is used to specify which cue list a cue belongs to.

### Examples
- `Cue 1 / 5` - Refers to cue 5 in cue list 1
- `Record Cue 14 / 1` - Records cue 1 in cue list 14
- `Goto Cue 2 / 10` - Jumps to cue 10 in cue list 2

---

## Fixed Commands

### 1. Record Cue ✅

**Before (WRONG):**
```python
"record cue {list_id} cue {cue_id}"
# Example: "record cue 1 cue 21" ❌
```

**After (CORRECT):**
```python
"Record Cue {list_id} / {cue_id}"
# Example: "Record Cue 1 / 21" ✅
```

**With label:**
```python
"Record Cue {list_id} / {cue_id} Label {label}"
# Example: "Record Cue 1 / 21 Label Flash 1" ✅
```

### 2. Fire Cue (Go) ✅

**Before (WRONG):**
```python
"cue {list_id} cue {cue_id} go"
# Example: "cue 1 cue 5 go" ❌
```

**After (CORRECT):**
```python
"Cue {list_id} / {cue_id} Go"
# Example: "Cue 1 / 5 Go" ✅
```

### 3. Go To Cue ✅

**Before (WRONG):**
```python
"goto cue {list_id} cue {cue_id}"
# Example: "goto cue 1 cue 10" ❌
```

**After (CORRECT):**
```python
"Goto Cue {list_id} / {cue_id}"
# Example: "Goto Cue 1 / 10" ✅
```

### 4. Stop Cue List ✅

**Before (WRONG):**
```python
"cue {list_id} stop"
# Example: "cue 1 stop" ❌ (might work but inconsistent)
```

**After (CORRECT):**
```python
"Cue {list_id} / Stop"
# Example: "Cue 1 / Stop" ✅
```

### 5. Set Cue Label ✅

**Already using correct /eos/set/ OSC path:**
```python
"/eos/set/cue/{list_id}/{cue_id}/label"
# No changes needed - this was already correct
```

---

## Enhanced record_cue Tool

The `record_cue` MCP tool now supports an optional `label` parameter:

### Python Tool Signature
```python
@mcp.tool()
async def record_cue(
    list_number: float,
    cue_number: float,
    label: str = None  # NEW: Optional label parameter
) -> str:
    """Record a new cue with current channel levels."""
```

### Usage Examples

**Record a single cue:**
```python
record_cue(1, 21)  # Records cue 1/21
```

**Record a cue with a label:**
```python
record_cue(1, 21, "Flash 1")  # Records cue 1/21 labeled "Flash 1"
```

**Create multiple cues with labels:**
```python
for i in range(21, 32):  # Cues 21-31
    record_cue(1, i, f"Flash {i-20}")  # "Flash 1", "Flash 2", etc.
```

---

## Test Commands

After restarting Claude Desktop, try:

1. **Create a cue with label:**
   - "Record cue 1/50 with label Test Cue"

2. **Create multiple cues:**
   - "Create cues 21 through 25 in list 1, labeled Flash 1 through Flash 5"

3. **Fire a cue:**
   - "Fire cue 1/5"

4. **Go to a cue:**
   - "Go to cue 1/10"

---

## References

- [ETC Eos: About Cues and Cue Lists](https://www.etcconnect.com/WebDocs/Controls/EosFamilyOnlineHelp/en/Content/12_Cues_and_Cue_Lists/About_Cues_and_Cue_Lists.htm)
- [ETC Eos Family Level 1 Essentials Workbook](https://www.etcconnect.com/uploadedFiles/Main_Site/Documents/Public/Video_Tutorial/Eos_Family_L1_Essentials_v2.9A.pdf)
- [ETC Community: EOS Syntax](https://community.etcconnect.com/control_consoles/eos-family-consoles/f/eos-family/32036/eos-syntax)

---

## Summary of Files Changed

1. **`src/eos_mcp/connection/tcp_osc.py`**
   - Fixed `fire_cue` command syntax (line ~557)
   - Fixed `go_to_cue` command syntax (line ~563)
   - Fixed `stop` command syntax (line ~568)
   - Fixed `record_cue` command syntax (line ~591)
   - Added label support to `record_cue` (line ~593-596)

2. **`src/eos_mcp/mcp/tools.py`**
   - Added `label` parameter to `record_cue` tool (line ~427)
   - Enhanced documentation and examples

---

**Status**: ✅ FIXED - All commands now use correct Eos slash notation syntax!

Restart Claude Desktop to test creating cues with labels.
