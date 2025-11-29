"""
Simple HTTP Server for Energy Consumption Forecasting Dashboard
Serves the frontend HTML/CSS/JS files and data files
"""

import http.server
import socketserver
import os
import webbrowser
from functools import partial

PORT = 8000

class CORSRequestHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP handler with CORS headers for local development"""
    
    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
        super().end_headers()
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

def run_server():
    """Start the HTTP server"""
    
    # Change to project root directory
    project_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_dir)
    
    print(f"\n{'='*60}")
    print("  Energy Consumption Forecasting Dashboard")
    print(f"{'='*60}")
    print(f"\n  Server running at: http://localhost:{PORT}")
    print(f"  Dashboard URL:     http://localhost:{PORT}/frontend/index.html")
    print(f"\n  Press Ctrl+C to stop the server")
    print(f"{'='*60}\n")
    
    handler = partial(CORSRequestHandler, directory=project_dir)
    
    with socketserver.TCPServer(("", PORT), handler) as httpd:
        # Open browser automatically
        webbrowser.open(f"http://localhost:{PORT}/frontend/index.html")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n\nServer stopped.")
            httpd.shutdown()

if __name__ == "__main__":
    run_server()
