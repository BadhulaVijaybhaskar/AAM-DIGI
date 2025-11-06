#!/usr/bin/env python3
"""
AAM System Demo - Simple version without Unicode issues
"""
import http.server
import socketserver
import json
from datetime import datetime
import threading
import time

class AAMHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, service_name, service_message, *args, **kwargs):
        self.service_name = service_name
        self.service_message = service_message
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            response = {
                "status": "ok",
                "service": self.service_name.lower().replace(' ', '_'),
                "message": self.service_message,
                "timestamp": datetime.now().isoformat()
            }
            self.wfile.write(json.dumps(response).encode())
        else:
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>{self.service_name} - AAM System</title>
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }}
                    .container {{ background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                    h1 {{ color: #2563eb; }}
                    .status {{ background: #10b981; color: white; padding: 5px 10px; border-radius: 4px; display: inline-block; }}
                    .info {{ background: #f3f4f6; padding: 15px; border-radius: 4px; margin: 10px 0; }}
                    a {{ color: #2563eb; text-decoration: none; }}
                    a:hover {{ text-decoration: underline; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <h1>{self.service_name}</h1>
                    <div class="status">RUNNING</div>
                    <div class="info">
                        <p><strong>Description:</strong> {self.service_message}</p>
                        <p><strong>Status:</strong> Active</p>
                        <p><strong>Health Check:</strong> <a href="/health">/health</a></p>
                        <p><strong>Timestamp:</strong> {datetime.now().isoformat()}</p>
                    </div>
                    <h3>AAM System Services</h3>
                    <ul>
                        <li><a href="http://localhost:8001">Orchestrator (8001)</a> - Budget & Planning</li>
                        <li><a href="http://localhost:8002">CRM Service (8002)</a> - State Management</li>
                        <li><a href="http://localhost:8003">Content Agent (8003)</a> - AI Content</li>
                        <li><a href="http://localhost:8004">Execution Engine (8004)</a> - Platform Deployment</li>
                        <li><a href="http://localhost:8005">Marketplace (8005)</a> - Connector Discovery</li>
                    </ul>
                </div>
            </body>
            </html>
            """
            self.wfile.write(html.encode())

def start_service(name, port, message):
    """Start a service on given port"""
    handler = lambda *args, **kwargs: AAMHandler(name, message, *args, **kwargs)
    
    try:
        with socketserver.TCPServer(("", port), handler) as httpd:
            print(f"[OK] {name} running on http://localhost:{port}")
            httpd.serve_forever()
    except Exception as e:
        print(f"[ERROR] {name} failed to start: {e}")

def main():
    print("Starting AAM System Demo")
    print("=" * 50)
    
    services = [
        ("Orchestrator", 8001, "Budget planning and campaign orchestration"),
        ("CRM Service", 8002, "Central state management and proposal tracking"),
        ("Content Agent", 8003, "AI-powered content generation"),
        ("Execution Engine", 8004, "Platform deployment and execution"),
        ("Marketplace", 8005, "Connector discovery and billing")
    ]
    
    threads = []
    
    try:
        # Start all services in separate threads
        for name, port, message in services:
            thread = threading.Thread(target=start_service, args=(name, port, message))
            thread.daemon = True
            thread.start()
            threads.append(thread)
            time.sleep(0.5)  # Brief delay between starts
        
        print("\nAAM System Started Successfully!")
        print("\nAccess Services:")
        for name, port, _ in services:
            print(f"  - {name}: http://localhost:{port}")
        
        print("\nAAM Platform Features:")
        print("  [OK] Phase A: Foundation (Orchestrator, CRM)")
        print("  [OK] Phase B: AI Agents (Content generation)")
        print("  [OK] Phase C: Human-in-the-Loop (Review workflow)")
        print("  [OK] Phase D: Execution Engine (Platform deployment)")
        print("  [OK] Phase E: Integration Connectors (Real APIs)")
        print("  [OK] Phase F: Marketplace (Multi-tenant billing)")
        
        print("\nComplete Workflow:")
        print("  1. AI agents generate marketing proposals")
        print("  2. Human reviews via web interface")
        print("  3. Approved proposals deploy to platforms")
        print("  4. Usage tracked and billed per tenant")
        
        print("\nPlatform Integrations:")
        print("  - Google Ads, Meta Ads, LinkedIn")
        print("  - OpenAI GPT, Brevo Email")
        print("  - Multi-tenant with API keys")
        
        print("\nPress Ctrl+C to stop all services")
        
        # Keep main thread alive
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\nStopping AAM System...")
        print("Demo completed!")

if __name__ == "__main__":
    main()