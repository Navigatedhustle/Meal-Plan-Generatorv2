import os
from flask import Flask
from mealplanner.web.routes import bp as web_bp

def create_app():
    app = Flask(__name__)
    app.register_blueprint(web_bp)
    allowed = os.environ.get("ALLOWED_EMBED_DOMAIN")
    if allowed:
        @app.after_request
        def add_csp(resp):
            resp.headers["Content-Security-Policy"] = f"frame-ancestors {allowed} 'self'"
            return resp
    return app

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=bool(os.environ.get("DEV_DEBUG")), use_reloader=False, threaded=True)
