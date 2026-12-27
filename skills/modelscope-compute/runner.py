"""Entry point of the private Studio."""
import http.server
import json
import subprocess
import threading
from pathlib import Path

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ready")
    do_POST = do_GET
    def log_message(self,*args):
        pass

def compute():
    import re
    try:
        r = subprocess.run(["python","-u","task.py"], capture_output=True,timeout=180,check=True)
        value = re.search(rb"(?m)^MS_CPU_RESULT=(-?[0-9]+(?:[.][0-9]+)?)\r?$",r.stdout)
        print(Path("nonce").read_text()+"="+value[1].decode(),flush=True)
    except Exception:
        print(Path("nonce").read_text()+"=ERROR",flush=True)

httpd = http.server.HTTPServer(("0.0.0.0",7860),Handler)
threading.Thread(target=compute, daemon=True).start()
httpd.serve_forever()
