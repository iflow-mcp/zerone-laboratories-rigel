#!/usr/bin/env python3
"""Simple test to verify MCP server works."""

import sys
import json
import subprocess
import time

def test_mcp_server():
    """Test MCP server basic functionality."""
    cmd = [sys.executable, "-m", "core.mcp.rigel_tools_server"]

    print(f"Starting MCP server: {' '.join(cmd)}")

    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    # Wait a bit for server to start
    time.sleep(2)

    try:
        # Send initialize request
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "test-client",
                    "version": "1.0.0"
                }
            }
        }

        print(f"Sending: {json.dumps(init_request)}")
        proc.stdin.write(json.dumps(init_request) + "\n")
        proc.stdin.flush()

        # Read response
        response_line = proc.stdout.readline()
        print(f"Received: {response_line}")

        if response_line:
            response = json.loads(response_line)
            print(f"Response: {json.dumps(response, indent=2)}")

            if "result" in response:
                print("✅ Initialize successful!")

                # Send initialized notification
                initialized = {
                    "jsonrpc": "2.0",
                    "method": "notifications/initialized"
                }
                proc.stdin.write(json.dumps(initialized) + "\n")
                proc.stdin.flush()

                # Send tools/list request
                tools_request = {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/list"
                }

                print(f"Sending: {json.dumps(tools_request)}")
                proc.stdin.write(json.dumps(tools_request) + "\n")
                proc.stdin.flush()

                # Read response
                tools_response_line = proc.stdout.readline()
                print(f"Received: {tools_response_line}")

                if tools_response_line:
                    tools_response = json.loads(tools_response_line)
                    print(f"Tools Response: {json.dumps(tools_response, indent=2)}")

                    if "result" in tools_response:
                        tools = tools_response["result"].get("tools", [])
                        print(f"✅ Found {len(tools)} tools!")
                        for tool in tools:
                            print(f"  - {tool.get('name', 'unknown')}: {tool.get('description', '')[:50]}")
                        return True
                    else:
                        print(f"❌ Tools list error: {tools_response}")
                        return False
            else:
                print(f"❌ Initialize error: {response}")
                return False
        else:
            print("❌ No response from server")
            return False

    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        proc.terminate()
        proc.wait(timeout=5)

if __name__ == "__main__":
    success = test_mcp_server()
    sys.exit(0 if success else 1)