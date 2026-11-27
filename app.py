import os
from flask import Flask, jsonify
import redis

app = Flask(__name__)

redis_host = os.getenv("REDIS_HOST", "redis")
redis_port = int(os.getenv("REDIS_PORT", 6379))
redis_password = os.getenv("REDIS_PASSWORD", None)

r = redis.Redis(host=redis_host, port=redis_port, password=redis_password,
                decode_responses=True, socket_timeout=2, socket_connect_timeout=2)


@app.route("/")
def index():
    env_name = os.getenv("APP_ENV", "production")
    try:
        visits = r.incr("visit_count")
    except Exception as e:
        visits = f"Error connecting to Redis: {str(e)}"

    return jsonify({
        "message": "CENG413 HW-3 Kubernetes API is running",
        "environment": env_name,
        "visit_count": visits
    })


# Liveness: is the Flask process itself alive? (does not depend on Redis)
@app.route("/live")
def live():
    return jsonify({"status": "alive"}), 200


# Readiness: can this Pod serve real requests? (needs Redis)
@app.route("/health")
def health():
    try:
        r.ping()
        return jsonify({"status": "healthy", "redis": "connected"}), 200
    except Exception as e:
        return jsonify({"status": "unhealthy", "error": str(e)}), 503


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
