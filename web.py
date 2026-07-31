from http.server import BaseHTTPRequestHandler, HTTPServer
import os
import threading

class SimpleHTTPRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running!")

def run_web_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(('0.0.0.0', port), SimpleHTTPRequestHandler)
    server.serve_forever()

# Arranca el servidor web en un hilo secundario para no bloquear el bot
threading.Thread(target=run_web_server, daemon=True).start()
