#!/usr/bin/env python3
"""
Simple HTTP server to serve the dashboard
"""
import http.server
import socketserver
import os
import webbrowser

PORT = 8080

class MyHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
        super().end_headers()
    
    def do_GET(self):
        if self.path == '/':
            self.path = '/dashboard.html'
        return super().do_GET()

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    with socketserver.TCPServer(("0.0.0.0", PORT), MyHTTPRequestHandler) as httpd:
        print(f"🌐 Dashboard server draait op poort {PORT}")
        print(f"\n✅ Open deze link in je browser:")
        print(f"   http://localhost:{PORT}")
        print(f"\n⏹️  Druk Ctrl+C om te stoppen\n")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Server gestopt")

if __name__ == '__main__':
    main()
