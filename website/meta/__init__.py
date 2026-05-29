from flask import Blueprint

meta = Blueprint("meta", __name__, url_prefix="/meta")

from . import main
