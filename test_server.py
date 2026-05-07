#!/usr/bin/env python3
"""Test script to launch server and capture errors."""

import sys
import traceback

try:
    from eos_mcp.server import main
    print("Starting server...")
    main()
except KeyboardInterrupt:
    print("\nServer stopped by user")
except Exception as e:
    print(f"\n❌ Server error: {e}")
    traceback.print_exc()
    sys.exit(1)
