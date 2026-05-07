#!/usr/bin/env python3
"""Direct OSC test with Eos - check if we receive ANY messages."""

import sys
from pythonosc import udp_client, osc_server, dispatcher
import time
from threading import Thread

received_messages = []

def handle_message(address, *args):
    """Handle any incoming OSC message."""
    msg = f"Received: {address} {args}"
    print(msg, file=sys.stderr)
    received_messages.append((address, args))

# Create dispatcher that catches ALL messages
disp = dispatcher.Dispatcher()
disp.set_default_handler(handle_message)

# Create server on port 3033
server = osc_server.ThreadingOSCUDPServer(("0.0.0.0", 3033), disp)
server_thread = Thread(target=server.serve_forever, daemon=True)
server_thread.start()

print("OSC Server listening on port 3033", file=sys.stderr)

# Create client to send to Eos on port 3032
client = udp_client.SimpleUDPClient("127.0.0.1", 3032)

print("Sending subscription request to Eos...", file=sys.stderr)
client.send_message("/eos/subscribe", 1)

print("Requesting show data...", file=sys.stderr)
client.send_message("/eos/get/show/name", [])
client.send_message("/eos/get/version", [])
client.send_message("/eos/get/cuelist/count", [])

print("\nWaiting 5 seconds for responses...", file=sys.stderr)
time.sleep(5)

if received_messages:
    print(f"\n✅ SUCCESS! Received {len(received_messages)} messages:", file=sys.stderr)
    for addr, args in received_messages[:10]:  # Show first 10
        print(f"  {addr}: {args}", file=sys.stderr)
else:
    print("\n❌ No messages received from Eos.", file=sys.stderr)
    print("This suggests Eos is not sending OSC data.", file=sys.stderr)
    print("\nTroubleshooting:", file=sys.stderr)
    print("1. Check OSC TX is enabled in Eos", file=sys.stderr)
    print("2. Check OSC UDP TX Port is 3033", file=sys.stderr)
    print("3. Check OSC UDP TX IP Address is 127.0.0.1", file=sys.stderr)
    print("4. Try sending a manual OSC command in Eos to trigger output", file=sys.stderr)

server.shutdown()
