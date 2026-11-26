from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import json
import os
import subprocess

scene = Path(__file__).resolve().parent
tools = scene.parent / ".threejs-earth-renderer"
handler = partial(SimpleHTTPRequestHandler, directory=str(scene))
with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
    Thread(target=server.serve_forever, daemon=True).start()
    config = dict(url=f"http://127.0.0.1:{server.server_port}/index.html",
                  framesDir=str(scene / "frames"), endFrame=109, timeoutMs=30000,
                  executablePath=os.environ.get("CHROME_PATH", ""))
    path = tools / "portrait-config.json"
    path.write_text(json.dumps(config), encoding="utf-8")
    try:
        subprocess.run(["node", str(tools / "capture-portrait.mjs"), str(path)], check=True)
    finally:
        server.shutdown()
