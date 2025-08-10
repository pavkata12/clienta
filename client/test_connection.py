#!/usr/bin/env python3
"""
Simple test script to check connection to NetCafe server
WITHOUT GUI or keyboard blocking - just connection test
"""

import asyncio
import aiohttp
import json
import sys
import os

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

async def test_connection():
    print("🧪 Testing NetCafe Server Connection...")
    
    # Load config
    config_path = 'config.json'
    try:
        with open(config_path, 'r') as f:
            config = json.load(f)
    except Exception as e:
        print(f"❌ Error loading config: {e}")
        return False
    
    server_host = config['server']['host']
    server_port = config['server']['port']
    server_url = f"http://{server_host}:{server_port}"
    
    print(f"🌐 Server URL: {server_url}")
    
    # Test HTTP API
    try:
        async with aiohttp.ClientSession() as session:
            print("📡 Testing HTTP API...")
            
            # Test status endpoint
            async with session.get(f"{server_url}/api/status") as response:
                if response.status == 200:
                    data = await response.json()
                    print(f"✅ HTTP API: {data}")
                else:
                    print(f"❌ HTTP API failed: {response.status}")
                    return False
            
            # Test WebSocket
            print("🔌 Testing WebSocket connection...")
            ws_url = f"ws://{server_host}:{server_port}/ws"
            computer_id = "test-connection"
            
            async with session.ws_connect(ws_url) as ws:
                # Send computer registration
                await ws.send_str(json.dumps({
                    'type': 'register_computer',
                    'computer_id': computer_id
                }))
                
                # Wait for response
                async for msg in ws:
                    if msg.type == aiohttp.WSMsgType.TEXT:
                        data = json.loads(msg.data)
                        print(f"✅ WebSocket: {data}")
                        break
                    elif msg.type == aiohttp.WSMsgType.ERROR:
                        print(f"❌ WebSocket error: {ws.exception()}")
                        return False
                    elif msg.type == aiohttp.WSMsgType.CLOSE:
                        print("🔌 WebSocket closed")
                        break
                
                print("✅ WebSocket connection successful!")
                return True
                
    except Exception as e:
        print(f"❌ Connection test failed: {e}")
        return False

async def test_login():
    print("\n🔐 Testing login functionality...")
    
    # Load config
    with open('config.json', 'r') as f:
        config = json.load(f)
    
    server_host = config['server']['host']
    server_port = config['server']['port']
    server_url = f"http://{server_host}:{server_port}"
    
    try:
        async with aiohttp.ClientSession() as session:
            # Test login with admin credentials
            login_data = {
                'username': 'admin',
                'password': 'admin123',
                'computer_id': 'test-connection'
            }
            
            async with session.post(f"{server_url}/api/login", json=login_data) as response:
                if response.status == 200:
                    data = await response.json()
                    print(f"✅ Login successful: {data['user']['username']}")
                    print(f"🕐 Minutes available: {data['minutes']}")
                    print(f"🔑 JWT Token: {data['token'][:50]}...")
                    return True
                else:
                    error_data = await response.json()
                    print(f"❌ Login failed: {error_data}")
                    return False
                    
    except Exception as e:
        print(f"❌ Login test failed: {e}")
        return False

async def main():
    print("=" * 60)
    print("🏎️  NetCafe Connection Test")
    print("=" * 60)
    
    # Test basic connection
    connection_ok = await test_connection()
    
    if connection_ok:
        # Test login
        login_ok = await test_login()
        
        if login_ok:
            print("\n🎉 ALL TESTS PASSED!")
            print("✅ Server is running")
            print("✅ WebSocket connection works")
            print("✅ Login authentication works")
            print("\n💡 The client should be able to connect now!")
        else:
            print("\n⚠️ Connection works but login failed")
    else:
        print("\n❌ Connection tests failed")
        print("🔧 Check if server is running and config is correct")
    
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main()) 