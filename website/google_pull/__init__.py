from flask import Blueprint

google_auth = Blueprint("google_pull", __name__, url_prefix="/google-pull")

from . import main
