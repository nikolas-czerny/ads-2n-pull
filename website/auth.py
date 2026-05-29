from flask import Flask

app = Flask(
    __name__,
    static_folder="static",
    static_url_path=""
)

# Blueprints
from .google_pull import google_auth
from .meta import meta
from .linkedIn import linkedin_blueprint
from .saved_list import saved_lists

app.register_blueprint(google_auth)
app.register_blueprint(meta)
app.register_blueprint(linkedin_blueprint)
app.register_blueprint(saved_lists)

@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.get("/health")
def health():
    return {"ok": True}
