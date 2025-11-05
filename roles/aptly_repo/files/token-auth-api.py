#!/usr/bin/env python3
"""
Token Authentication API for Private APT Repository
Simple HTTP API for nginx to verify tokens
"""

import json
import os
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

# Add script directory to path for token_manager import
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)

# Import token manager (same directory)
# Both scripts are installed to /usr/local/bin
sys.path.insert(0, '/usr/local/bin')
try:
    # Try importing as module (token_manager.py)
    import token_manager
    TokenManager = token_manager.TokenManager
except ImportError:
    # Fallback: try direct import
    from token_manager import TokenManager

TOKEN_DB_PATH = os.getenv('TOKEN_DB_PATH', '/var/lib/apt-repo/tokens.json')
API_PORT = int(os.getenv('API_PORT', '8080'))


class TokenAuthHandler(BaseHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        self.token_manager = TokenManager(TOKEN_DB_PATH)
        super().__init__(*args, **kwargs)

    def do_GET(self):
        """Handle GET requests for token verification"""
        parsed_path = urlparse(self.path)
        query_params = parse_qs(parsed_path.query)
        
        if parsed_path.path == '/verify':
            token = query_params.get('token', [None])[0]
            package = query_params.get('package', [None])[0]
            
            if not token:
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({"valid": False, "error": "Token required"}).encode())
                return
            
            is_valid = self.token_manager.verify_token(token, package)
            
            self.send_response(200 if is_valid else 403)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            response = {
                "valid": is_valid,
                "token": token
            }
            
            if is_valid:
                token_data = self.token_manager.tokens["tokens"].get(token, {})
                response["username"] = token_data.get("username")
                response["packages"] = token_data.get("packages", [])
            
            self.wfile.write(json.dumps(response).encode())
        
        elif parsed_path.path == '/health':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok"}).encode())
        
        else:
            self.send_response(404)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({"error": "Not found"}).encode())

    def log_message(self, format, *args):
        """Suppress default logging"""
        pass


def run_server():
    server = HTTPServer(('127.0.0.1', API_PORT), TokenAuthHandler)
    print(f"Token Auth API running on port {API_PORT}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server")
        server.shutdown()


if __name__ == '__main__':
    run_server()

