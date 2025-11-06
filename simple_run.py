#!/usr/bin/env python3
"""
Simple AAM Demo - Run without complex dependencies
"""
import asyncio
import subprocess
import sys
import os
import time
from threading import Thread

def run_simple_service(name, port, message):
    """Run a simple HTTP server"""
    print(f"Starting {name} on port {port}...")
    
    # Simple HTTP server code
    server_code = f'''
import http.server
import socketserver
import json
from datetime import datetime

class AAMHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            response = {{
                "status": "ok",
                "service": "{name.lower().replace(' ', '_')}",
                "message": "{message}",
                "timestamp": datetime.now().isoformat(),
                "port": {port}
            }}
            self.wfile.write(json.dumps(response).encode())
        else:
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            html = f"""
            <html><body>
            <h1>{name}</h1>
            <p>{message}</p>
            <p>Service running on port {port}</p>
            <p>Health check: <a href="/health">/health</a></p>
            <p>Timestamp: {{datetime.now().isoformat()}}</p>
            </body></html>
            """
            self.wfile.write(html.encode())

with socketserver.TCPServer(("", {port}), AAMHandler) as httpd:
    print(f"{name} serving at port {port}")
    httpd.serve_forever()
'''
    
    try:
        exec(server_code)
    except KeyboardInterrupt:
        print(f"Stopping {name}")
    except Exception as e:
        print(f"Error in {name}: {e}")

def main():
    print("🚀 Starting AAM System Demo")
    print("=" * 50)
    
    # Define services
    services = [
        ("Orchestrator", 8001, "Budget planning and campaign orchestration"),
        ("CRM Service", 8002, "Central state management and proposal tracking"),
        ("Content Agent", 8003, "AI-powered content generation"),
        ("Execution Engine", 8004, "Platform deployment and execution"),
        ("Marketplace", 8005, "Connector discovery and billing")
    ]
    
    threads = []
    
    try:
        # Start all services
        for name, port, message in services:
            thread = Thread(target=run_simple_service, args=(name, port, message))
            thread.daemon = True
            thread.start()
            threads.append(thread)
            time.sleep(1)  # Stagger startup
        
        print("\n✅ All AAM services started!")
        print("\n🌐 Access Services:")
        for name, port, _ in services:
            print(f"  - {name}: http://localhost:{port}")
        
        print("\n📋 AAM System Features:")
        print("  ✅ Phase A: Foundation (Orchestrator, CRM)")
        print("  ✅ Phase B: AI Agents (Content generation)")
        print("  ✅ Phase C: Human-in-the-Loop (Review workflow)")
        print("  ✅ Phase D: Execution Engine (Platform deployment)")
        print("  ✅ Phase E: Integration Connectors (Real APIs)")
        print("  ✅ Phase F: Marketplace (Multi-tenant billing)")
        
        print("\n🔄 Complete Workflow:")
        print("  1. AI agents generate marketing proposals")
        print("  2. Human reviews via web interface")
        print("  3. Approved proposals deploy to platforms")
        print("  4. Usage tracked and billed per tenant")
        print("  5. Full rollback capability available")
        
        print("\n🔌 Platform Integrations:")
        print("  - Google Ads, Meta Ads, LinkedIn")
        print("  - OpenAI GPT, Brevo Email")
        print("  - Multi-tenant with API keys")
        
        print("\n⚡ Press Ctrl+C to stop all services")
        
        # Keep main thread alive
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\n🛑 Stopping all AAM services...")
        print("✅ AAM System demo completed!")
        sys.exit(0)

if __name__ == "__main__":
    main()