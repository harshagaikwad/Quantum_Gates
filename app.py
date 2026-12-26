import base64, glob, os, subprocess, sys, tempfile, threading
from flask import Flask, jsonify, request, send_from_directory

from safe import rebuild

app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 20_000
slots = threading.Semaphore(1)          # one run at a time, to fit free hosting

def limits():                           # Linux/macOS only
    import resource
    resource.setrlimit(resource.RLIMIT_CPU, (20, 20))
    resource.setrlimit(resource.RLIMIT_FSIZE, (5_000_000, 5_000_000))

@app.get("/")
def home():
    return send_from_directory(app.root_path, "index.html")

@app.get("/lab")
def lab():
    return send_from_directory(app.root_path, "lab.html")

@app.get("/runner.js")
def runner():
    return send_from_directory(app.root_path, "runner.js")

@app.post("/run")
def run():
    code = (request.get_json(silent=True) or {}).get("code", "")
    if not isinstance(code, str) or not code.strip():
        return jsonify(output="Write some code first."), 400
    code = rebuild(code)
    if code is None:
        return jsonify(output="This public site runs only the gates and algorithms on the page. Reload and try again."), 400
    if not slots.acquire(timeout=45):
        return jsonify(output="Server is busy. Try again in a few seconds."), 429
    try:
        with tempfile.TemporaryDirectory() as d:
            script, log = os.path.join(d, "main.py"), os.path.join(d, "out.txt")
            with open(script, "w", encoding="utf-8") as f:
                f.write(code)
            env = {k: v for k, v in os.environ.items()
                   if not any(w in k for w in ("TOKEN", "SECRET", "KEY"))}
            env.update(MPLBACKEND="Agg", PYTHONIOENCODING="utf-8", OMP_NUM_THREADS="1")
            with open(log, "wb") as out:
                try:
                    subprocess.run([sys.executable, script], cwd=d, env=env, stdout=out,
                                   stderr=subprocess.STDOUT, timeout=60,
                                   preexec_fn=limits if os.name == "posix" else None)
                    note = ""
                except subprocess.TimeoutExpired:
                    note = "\nStopped: the run took more than 60 seconds."
            images = []
            for png in sorted(glob.glob(os.path.join(d, "*.png")))[:4]:
                with open(png, "rb") as f:
                    images.append(base64.b64encode(f.read()).decode())
            with open(log, encoding="utf-8", errors="replace") as f:
                return jsonify(output=(f.read(20_000) + note) or "Finished.", images=images)
    finally:
        slots.release()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
