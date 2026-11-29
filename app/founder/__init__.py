from flask import Blueprint

founder_bp = Blueprint('founder', __name__)

from app.founder import routes
