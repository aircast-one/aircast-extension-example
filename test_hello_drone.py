import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

import hello_drone


def aircastd(body):
    class Fake(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200 if self.path == "/api/v1/vehicle" else 404)
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Fake)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


class HelloDrone(unittest.TestCase):
    def page(self, body):
        server = aircastd(body)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        hello_drone.API = f"http://127.0.0.1:{server.server_port}"
        return hello_drone.render()

    def test_shows_the_flight_mode_battery_and_altitude(self):
        page = self.page(json.dumps({"live": True, "armed": True, "mode": "Guided", "batteryPct": 94, "altM": 18.489}).encode())
        self.assertIn("<h1>Armed</h1>", page)
        self.assertIn("Flight mode: Guided", page)
        self.assertIn("Battery: 94%", page)
        self.assertIn("Altitude: 18 m", page)

    def test_leaves_out_what_the_drone_does_not_report(self):
        page = self.page(json.dumps({"live": True, "armed": False, "mode": "Stabilize"}).encode())
        self.assertIn("Flight mode: Stabilize", page)
        self.assertNotIn("Battery", page)
        self.assertNotIn("Altitude", page)

    def test_an_empty_battery_on_the_ground_is_still_shown(self):
        page = self.page(json.dumps({"live": True, "armed": False, "mode": "Land", "batteryPct": 0, "altM": -0.035}).encode())
        self.assertIn("Battery: 0%", page)
        self.assertIn("Altitude: 0 m", page)

    def test_says_when_there_is_no_flight_controller(self):
        self.assertIn("No flight controller", self.page(b'{"live": false, "armed": false}'))

    def test_never_puts_markup_from_the_api_into_the_page(self):
        page = self.page(json.dumps({"live": True, "armed": True, "mode": "<script>"}).encode())
        self.assertNotIn("<script>", page)

    def test_stays_up_when_the_answer_is_broken(self):
        self.assertIn("Aircast does not answer", self.page(b"not json"))


if __name__ == "__main__":
    unittest.main()
