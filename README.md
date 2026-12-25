# HRG quantum lab

## Run on your computer (Python 3.10+)
    pip install flask qiskit qiskit-aer
    python app.py
Open http://127.0.0.1:5000 (gate explorer) or http://127.0.0.1:5000/lab

## Share with students
The server runs whatever Python a visitor types. Never expose `python app.py` to a network.
Use Docker on a separate machine that holds no personal or university data:

    docker build -t qlab .
    docker run -p 5000:5000 --memory 2g --cpus 2 --pids-limit 256 --read-only --tmpfs /tmp --cap-drop ALL qlab

This limits damage but is not a full sandbox: code can still use the network and interfere
with other runs. Before putting it on the public internet, add a login and block outbound traffic.
