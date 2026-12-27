import contextlib
import io
import json
import pathlib
import threading
import unittest
import zipfile
from http.server import BaseHTTPRequestHandler, HTTPServer

import deploy

UPLOAD = {"id": "u1", "extension": "@jane/hello-drone", "name": "Hello drone", "version": "0.2.0", "permissions": ["Use the cameras"]}


def drone(states, upload=(201, UPLOAD)):
    left = iter(states)

    class Fake(BaseHTTPRequestHandler):
        def answer(self, status, body):
            self.rfile.read(int(self.headers.get("Content-Length") or 0))
            self.send_response(status)
            self.end_headers()
            self.wfile.write(json.dumps(body).encode())

        def do_POST(self):
            self.answer(*(upload if self.path.endswith("/uploads") else (200, {"status": "installing"})))

        def do_GET(self):
            self.answer(200, next(left))

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def listed(state, **more):
    return {"extensions": [{"id": "@jane/hello-drone", "state": state, **more}]}


class Deploy(unittest.TestCase):
    def deploy(self, *args):
        server = drone(*args)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            deploy.deploy(f"127.0.0.1:{server.server_port}", pause=0)
        return said.getvalue()

    def test_the_zip_holds_the_program_that_the_manifest_starts(self):
        names = zipfile.ZipFile(io.BytesIO(deploy.pack(deploy.FOLDER))).namelist()
        manifest = json.loads(pathlib.Path("extension.json").read_text())
        self.assertLessEqual({"extension.json", "icon.svg", manifest["run"][1]}, set(names))
        self.assertEqual([name for name in names if name.startswith(".") or "__pycache__" in name], [])

    def test_waits_until_it_runs_and_says_what_it_can_do(self):
        said = self.deploy([listed("installing"), listed("starting"), listed("running"), listed("running")])
        self.assertIn("Use the cameras", said)
        self.assertIn("Hello drone is running", said)
        self.assertIn("/extensions/@jane/hello-drone/settings", said)

    def test_says_what_a_program_that_starts_and_then_crashes_printed(self):
        with self.assertRaisesRegex(SystemExit, "crashing. NameError: boom"):
            self.deploy([listed("running"), listed("crashing", error="NameError: boom")])

    def test_says_why_it_was_not_installed(self):
        with self.assertRaisesRegex(SystemExit, "not installed: no such package"):
            self.deploy([{"extensions": [], "upload": {"error": "no such package"}}])

    def test_lists_every_problem_of_a_refused_zip(self):
        with self.assertRaisesRegex(SystemExit, "id: too short\nport: too low"):
            self.deploy([], (422, {"error": "x", "problems": ["id: too short", "port: too low"]}))


if __name__ == "__main__":
    unittest.main()
