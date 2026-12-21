#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask
import logging

# Initialize Flask app
app = Flask(__name__)
app.secret_key = 'your-secret-key-here-change-in-production'

# Initialize logger
handler = logging.StreamHandler()
handler.setLevel(logging.DEBUG)
formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(name)s:  %(message)s')
handler.setFormatter(formatter)

logger = logging.getLogger('logger')
logger.setLevel(logging.DEBUG)
logger.addHandler(handler)

# Register Blueprints (Controllers)
from controllers.home_controller import home_bp
from controllers.signup_controller import signup_bp
from controllers.part1_controller import part1_bp
from controllers.part2_controller import part2_bp
from controllers.part3_controller import part3_bp
from controllers.demo_controller import demo_bp

app.register_blueprint(home_bp)
app.register_blueprint(signup_bp)
app.register_blueprint(part1_bp)
app.register_blueprint(part2_bp)
app.register_blueprint(part3_bp)
app.register_blueprint(demo_bp)

# Make logger available to controllers
app.logger = logger

if __name__ == "__main__":
    logging.basicConfig(filename="log_file.log")
    logger.info("\n---------------------\n\n")
    app.run(host="0.0.0.0", debug=True, threaded=True)
