from flask import Blueprint

linkedin_blueprint = Blueprint('linkedin', __name__, url_prefix='/linkedin')

from .main import *