import os, subprocess, sys, tempfile, threading
from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 20_000
slots = threading.Semaphore(4)          # at most 4 runs at once

def limits():                           # Linux/macOS only
    import resource
    resource.setrlimit(resource.RLIMIT_CPU, (20, 20))
    resource.setrlimit(resource.RLIMIT_FSIZE, (1_000_000, 1_000_000))

@app.get("/")
def home():
    return send_from_directory(app.root_path, "index.html")

@app.get("/lab")
def lab():
    return send_from_directory(app.root_path, "lab.html")

@app.post("/run")
def run():
    code = (request.get_json(silent=True) or {}).get("code", "")
    if not isinstance(code, str) or not code.strip():
        return jsonify(output="Write some code first."), 400
    if not slots.acquire(blocking=False):
        return jsonify(output="Server is busy. Try again in a few seconds."), 429
    try:
        with tempfile.TemporaryDirectory() as d:
            script, log = os.path.join(d, "main.py"), os.path.join(d, "out.txt")
            with open(script, "w", encoding="utf-8") as f:
                f.write(code)
            env = {"PATH": os.environ.get("PATH", ""), "HOME": d, "USERPROFILE": d,
                   "SYSTEMROOT": os.environ.get("SYSTEMROOT", ""),
                   "PYTHONIOENCODING": "utf-8", "OMP_NUM_THREADS": "1",
                   "PYTHONPATH": os.pathsep.join(p for p in sys.path if p)}
            with open(log, "wb") as out:
                try:
                    subprocess.run([sys.executable, script], cwd=d, env=env, stdout=out,
                                   stderr=subprocess.STDOUT, timeout=30,
                                   preexec_fn=limits if os.name == "posix" else None)
                    note = ""
                except subprocess.TimeoutExpired:
                    note = "\nStopped: the run took more than 30 seconds."
            with open(log, encoding="utf-8", errors="replace") as f:
                return jsonify(output=(f.read(20_000) + note) or "Finished with no output. Use print().")
    finally:
        slots.release()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
