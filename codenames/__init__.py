import os

from flask import Flask
from flask_compress import Compress
from flask_socketio import SocketIO
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
Compress(app)

# Limit to bilingual mode only (other modes disabled)
DEFAULT_GAME_MODES = 'classic_en-he'

app.config['GAME_MODES'] = os.getenv('GAME_MODES', DEFAULT_GAME_MODES).lower().split(',')
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', os.urandom(24).hex())
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = os.getenv('SESSION_COOKIE_SAMESITE', 'LAX').upper()
# Default to False for local/dev so cookies also work over http://localhost
app.config['SESSION_COOKIE_SECURE'] = os.getenv('SESSION_COOKIE_SECURE', 'false').lower() == 'true'
# Use file-based SQLite to ensure state is shared across workers
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:////app/codenames.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['TEMPLATES_AUTO_RELOAD'] = True

app.game_modes = []

for mode in app.config['GAME_MODES']:
    if mode == 'classic_en-he':
        DISPLAY_NAME = 'Classic (English-Hebrew)'
        app.game_modes.append((mode, DISPLAY_NAME))

socketio = SocketIO(app)
with app.app_context():
    db = SQLAlchemy(app)

    from . import models, routes, helper, websocket  # noqa: F401

    #: create database if not exists
    db.create_all()

if __name__ == '__main__':
    #: start flask
    app.run()

    #: start websocket
    socketio.run(app)
