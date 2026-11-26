import json
import os
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

from data import generate_data
from experiments import OUTPUT_DIR, sleep_mismatch_count, sleep_study_mix
from scoring import WEIGHTS, count_violations, room_score, room_violations
from search import random_restart

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WEB_DIR = os.path.join(BASE_DIR, "web")
HOST = "127.0.0.1"
PORT = int(os.environ.get("HOSTEL_PORT", "8000"))
DEFAULT_SEED = 42
DEFAULT_RESTARTS = 10
DEFAULT_BASE_SEED = 100
MAX_RESTARTS = 30


def parse_options(raw):
    seed = int(raw.get("seed", DEFAULT_SEED))
    restarts = int(raw.get("restarts", DEFAULT_RESTARTS))
    base_seed = int(raw.get("base_seed", DEFAULT_BASE_SEED))
    if not 1 <= restarts <= MAX_RESTARTS:
        raise ValueError("restarts must be between 1 and %d" % MAX_RESTARTS)
    supplied = raw.get("weights", {}) or {}
    weights = {key: int(supplied.get(key, default)) for key, default in WEIGHTS.items()}
    return seed, restarts, base_seed, weights


def build_room_rows(alloc, students, rooms, weights):
    students_by_id = {s.id: s for s in students}
    rows = []
    for room in rooms:
        members = alloc.get(room.id, [])
        valid = [sid for sid in members if sid in students_by_id]
        rows.append(
            {
                "id": room.id,
                "floor": room.floor,
                "capacity": room.capacity,
                "students": ", ".join(str(sid) for sid in members) or "empty",
                "mix": sleep_study_mix(members, students_by_id),
                "room_score": room_score(members, room, students_by_id, weights),
                "violations": room_violations(valid, room, students_by_id),
            }
        )
    return rows


def run_payload(seed, restarts, base_seed, weights):
    students, rooms = generate_data(seed)
    alloc, best_score, histories = random_restart(
        restarts, students, rooms, weights=weights, base_seed=base_seed
    )
    steps = [len(history) - 1 for history in histories]
    return {
        "settings": {"seed": seed, "restarts": restarts, "base_seed": base_seed},
        "best_score": best_score,
        "violations": count_violations(alloc, students, rooms),
        "mixed_sleep_rooms": sleep_mismatch_count(alloc, students, rooms),
        "average_steps": sum(steps) / len(steps),
        "restart_scores": [history[-1] for history in histories],
        "histories": histories,
        "rooms": build_room_rows(alloc, students, rooms, weights),
        "students": [asdict(s) for s in students],
    }


class HostelRequestHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            self._send_file(os.path.join(WEB_DIR, "index.html"), "text/html; charset=utf-8")
        elif path == "/api/defaults":
            self._send_json(
                {
                    "weights": WEIGHTS,
                    "seed": DEFAULT_SEED,
                    "restarts": DEFAULT_RESTARTS,
                    "base_seed": DEFAULT_BASE_SEED,
                    "max_restarts": MAX_RESTARTS,
                }
            )
        elif path == "/api/saved-outputs":
            names = []
            if os.path.isdir(OUTPUT_DIR):
                names = sorted(f for f in os.listdir(OUTPUT_DIR) if f.endswith(".png"))
            self._send_json({"files": names})
        elif path.startswith("/outputs/"):
            name = os.path.basename(path[len("/outputs/"):])
            full = os.path.join(OUTPUT_DIR, name)
            if name.endswith(".png") and os.path.isfile(full):
                self._send_file(full, "image/png")
            else:
                self._send_json({"error": "not found"}, status=404)
        else:
            self._send_json({"error": "not found"}, status=404)

    def do_POST(self):
        if urlparse(self.path).path != "/api/run":
            self._send_json({"error": "not found"}, status=404)
            return
        length = int(self.headers.get("Content-Length", 0))
        try:
            raw = json.loads(self.rfile.read(length) or b"{}")
            payload = run_payload(*parse_options(raw))
        except (ValueError, TypeError, AttributeError) as error:
            self._send_json({"error": str(error)}, status=400)
            return
        self._send_json(payload)

    def _send_json(self, data, status=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, full_path, content_type):
        with open(full_path, "rb") as handle:
            body = handle.read()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass


def main():
    server = ThreadingHTTPServer((HOST, PORT), HostelRequestHandler)
    print("Hostel Room Allocation is running.")
    print("Open this address in your web browser: http://%s:%d" % (HOST, PORT))
    print("Press Ctrl+C in this window to stop it.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
