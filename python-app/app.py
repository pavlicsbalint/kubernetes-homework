import os
import time
import socket
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from flask import Flask, jsonify, request
import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)
app = Flask(__name__)

def calculate_primes(duration_seconds):
    start_time = time.time()
    count = 0
    num = 2
    while (time.time() - start_time) < duration_seconds:
        is_prime = True
        for i in range(2, int(num ** 0.5) + 1):
            if num % i == 0:
                is_prime = False
                break
        if is_prime:
            count += 1
        num += 1
    return count, round(time.time() - start_time, 2)

@app.route("/api/message", methods=["GET"])
def get_message():
    return jsonify({"message": "Hello from Python!", "application": "Kubernetes homework"})

@app.route("/api/info", methods=["GET"])
def get_info():
    return jsonify({"hostname": socket.gethostname(), "version": os.getenv("APP_VERSION", "1.0")})

@app.route("/api/compute", methods=["GET"])
def compute():
    try:
        seconds = float(request.args.get("seconds", 5))
    except ValueError:
        seconds = 5.0
    seconds = max(0.1, min(seconds, 15.0))
    result, elapsed = calculate_primes(seconds)
    return jsonify({"hostname": socket.gethostname(), "execution_time": elapsed, "calculation": "prime numbers", "result": result})

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"}), 200

def run_load_generator():
    backend_url = os.getenv("BACKEND_URL", "http://python-backend:5055").rstrip("/")
    request_interval = float(os.getenv("REQUEST_INTERVAL", "1"))
    compute_duration = float(os.getenv("COMPUTE_DURATION", "5"))
    concurrent_requests = int(os.getenv("CONCURRENT_REQUESTS", "3"))
    target_url = f"{backend_url}/api/compute?seconds={compute_duration}"
    logger.info(f"Starting load generator -> URL: {target_url}, interval: {request_interval}s, concurrent: {concurrent_requests}")

    def send_request(i):
        try:
            resp = requests.get(target_url, timeout=compute_duration + 15)
            return f"Req #{i}: status={resp.status_code}, host={resp.json().get('hostname')}"
        except Exception as e:
            return f"Req #{i}: ERROR -> {e}"

    batch = 1
    with ThreadPoolExecutor(max_workers=concurrent_requests) as executor:
        while True:
            logger.info(f"--- Batch #{batch} ({concurrent_requests} requests) ---")
            futures = [executor.submit(send_request, i + 1) for i in range(concurrent_requests)]
            for f in as_completed(futures):
                logger.info(f.result())
            batch += 1
            time.sleep(request_interval)

if __name__ == "__main__":
    if os.getenv("APP_MODE", "server").lower() == "load-generator":
        run_load_generator()
    else:
        logger.info("Starting Flask server on port 5000...")
        app.run(host="0.0.0.0", port=5000)
