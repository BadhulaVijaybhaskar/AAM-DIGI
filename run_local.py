#!/usr/bin/env python3
"""
Run AAM services locally without Docker
"""
import subprocess
import sys
import os
import time
from threading import Thread

def run_service(name, cmd, cwd):
    """Run a service in background"""
    print(f"Starting {name}...")
    try:
        subprocess.run(cmd, cwd=cwd, shell=True)
    except KeyboardInterrupt:
        print(f"Stopping {name}")

def main():
    print("Starting AAM Phase C locally (without Docker)")
    print("=" * 50)
    
    # Check if required files exist
    services = [
        ("CRM Service", "python main.py", "crm"),
        ("Orchestrator", "python main.py", "orchestrator"),
    ]
    
    threads = []
    
    try:
        for name, cmd, cwd in services:
            if os.path.exists(cwd):
                thread = Thread(target=run_service, args=(name, cmd, cwd))
                thread.daemon = True
                thread.start()
                threads.append(thread)
                time.sleep(2)  # Stagger startup
            else:
                print(f"Warning: {cwd} directory not found")
        
        print("\nServices started!")
        print("CRM API: http://localhost:8002")
        print("Orchestrator: http://localhost:8001")
        print("\nPress Ctrl+C to stop all services")
        
        # Keep main thread alive
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\nStopping all services...")
        sys.exit(0)

if __name__ == "__main__":
    main()