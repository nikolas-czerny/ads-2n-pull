from flask import Blueprint

saved_lists = Blueprint("saved_lists", __name__, url_prefix="/saved-lists")

from . import main