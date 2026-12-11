"""Local browser with a server-side Poly Haven API proxy and compliant User-Agent."""
from __future__ import annotations
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
import json

API="https://api.polyhaven.com"
UA="PolyHaven8KLibraryBrowser/1.0 (GitHub: bkpandey10771-create/PolyHaven-8K-Library-)"

class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory=str(Path(__file__).resolve().parents[2]/"web"),**kwargs)
    def do_GET(self):
        if not self.path.startswith("/api/"):
            return super().do_GET()
        target=API+self.path[4:]
        request=Request(target,headers={"User-Agent":UA,"Accept":"application/json"})
        try:
            with urlopen(request,timeout=45) as response:
                body=response.read(); status=response.status
        except HTTPError as exc:
            body=exc.read(); status=exc.code
        except (URLError,TimeoutError) as exc:
            body=json.dumps({"error":str(exc)}).encode(); status=502
        self.send_response(status)
        self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Cache-Control","public, max-age=300")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers(); self.wfile.write(body)

def main():
    import argparse
    parser=argparse.ArgumentParser(description="Run the Poly Haven browser locally")
    parser.add_argument("--host",default="127.0.0.1")
    parser.add_argument("--port",type=int,default=8765)
    args=parser.parse_args()
    print(f"Poly Haven browser: http://{args.host}:{args.port}")
    ThreadingHTTPServer((args.host,args.port),Handler).serve_forever()

if __name__=="__main__": main()
