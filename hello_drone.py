import html
import json
import os
import pathlib
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

API = os.environ.get("AIRCASTD_API", "http://127.0.0.1:80")
PORT = json.loads(pathlib.Path(__file__).with_name("extension.json").read_text())["port"]

PAGE = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="2">
<title>Hello drone</title>
<style>
  :root {{ color-scheme: light dark; font-family: system-ui, sans-serif }}
  body {{ max-width: 40rem; margin: 15vh auto; padding: 0 1.5rem; font-size: 1.5rem }}
  h1 {{ font-size: 3rem; margin: 0 }}
</style>
<h1>{title}</h1>
{details}
</html>
"""


def read_vehicle():
    with urllib.request.urlopen(f"{API}/api/v1/vehicle", timeout=3) as response:
        return json.load(response)


def describe(vehicle):
    if not vehicle.get("live"):
        return "No flight controller", ["Connect one and this page updates by itself."]
    readings = [
        ("Flight mode", "mode", str),
        ("Battery", "batteryPct", lambda percent: f"{percent}%"),
        ("Altitude", "altM", lambda metres: f"{round(metres)} m"),
    ]
    return "Armed" if vehicle.get("armed") else "Disarmed", [
        f"{label}: {show(vehicle[key])}" for label, key, show in readings if key in vehicle
    ]


def render():
    try:
        title, details = describe(read_vehicle())
    except (OSError, ValueError) as error:
        title, details = "Aircast does not answer", [str(error)]
    return PAGE.format(title=html.escape(title), details="\n".join(f"<p>{html.escape(line)}</p>" for line in details))


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = render().encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print(f"hello-drone listens on port {PORT}", flush=True)
    ThreadingHTTPServer(("", PORT), Handler).serve_forever()
