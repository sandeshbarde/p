"""
eRTMAC-NWIS Launcher Script
Starts the FastAPI server and opens the browser interface
"""
import os
import sys
import webbrowser
import uvicorn

if __name__ == "__main__":
    port = 8000
    host = "127.0.0.1"
    url = f"http://{host}:{port}"
    
    print("=" * 70)
    print("  eRTMAC-NWIS (Nearby Wells Intelligence System)")
    print("  AI-Powered Offset Well Knowledge & Decision Support Platform")
    print("=" * 70)
    print(f"  Server starting at: {url}")
    print("=" * 70)
    
    # Run the server
    uvicorn.run("backend.server:app", host=host, port=port, reload=False)
