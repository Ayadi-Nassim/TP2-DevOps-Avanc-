from flask import Flask, jsonify, request
from prometheus_client import Counter, Histogram, generate_latest, REGISTRY
import time
import logging

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Métriques Prometheus
REQUEST_COUNT = Counter('app_requests_total', 'Total requests', ['method', 'endpoint', 'status'])
REQUEST_DURATION = Histogram('app_request_duration_seconds', 'Request duration', ['endpoint'])

@app.before_request
def before_request():
    app.current_request_start = time.time()

@app.after_request
def after_request(response):
    if hasattr(app, 'current_request_start'):
        duration = time.time() - app.current_request_start
        REQUEST_DURATION.labels(endpoint=request.endpoint or 'unknown').observe(duration)
        REQUEST_COUNT.labels(
            method=request.method,
            endpoint=request.endpoint or 'unknown',
            status=response.status_code
        ).inc()
    return response

@app.route('/status', methods=['GET'])
def status():
    logger.info("Status endpoint called 1 ")
    return jsonify({
        "status": "ok",
        "message": "Serveur fonctionne",
        "timestamp": time.time()
    }), 200

@app.route('/metrics', methods=['GET'])
def metrics():
    from flask import Response
    return Response(generate_latest(REGISTRY), mimetype='text/plain; version=0.0.4')

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"health": "healthy"}), 200

if __name__ == '__main__':
    logger.info("Starting Flask application...")
    app.run(host='0.0.0.0', port=5000)