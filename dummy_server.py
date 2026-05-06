import http.server
import socketserver
import json
import random
import os

PORT = 8000

class DummyHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        # Serve index.html at root
        if self.path == '/':
            try:
                with open('templates/index.html', 'r', encoding='utf-8') as f:
                    content = f.read()
                # Hacky replacement of Django template tags for the dummy server
                content = content.replace('{% load static %}', '')
                content = content.replace('{% static \'css/style.css\' %}', '/static/css/style.css')
                content = content.replace('{% static \'js/main.js\' %}', '/static/js/main.js')
                
                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                self.wfile.write(content.encode('utf-8'))
                return
            except Exception as e:
                self.send_error(500, str(e))
                return
        elif self.path.startswith('/static/'):
            # The path is already /static/..., which matches our directory structure
            pass
            
        elif self.path == '/result/':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = {
                'confidence_score': random.randint(70, 95),
                'stress_level': 'Low',
                'face_stress_percent': random.randint(5, 20),
                'audio_stress_score': random.randint(10, 30)
            }
            self.wfile.write(json.dumps(response).encode())
            return
            
        return super().do_GET()

    def do_POST(self):
        if self.path == '/analyze-face/':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = {'status': 'success', 'emotion': random.choice(['Neutral', 'Neutral', 'Happy', 'Stress'])}
            self.wfile.write(json.dumps(response).encode())
            return
            
        elif self.path == '/analyze-audio/':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            response = {'status': 'success', 'stress_level': 'Low', 'stress_score': 20}
            self.wfile.write(json.dumps(response).encode())
            return

        self.send_response(404)
        self.end_headers()

# Move to the project root directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

with socketserver.TCPServer(("", PORT), DummyHandler) as httpd:
    print(f"Dummy Server running instantly at http://127.0.0.1:{PORT}")
    httpd.serve_forever()
