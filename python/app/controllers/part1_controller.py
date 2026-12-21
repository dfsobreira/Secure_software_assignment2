# Part 1 Controller
from flask import Blueprint, render_template, request, current_app

part1_bp = Blueprint('part1', __name__)


@part1_bp.route("/sign_in", methods=['GET'])
def login():
    """Render the login page"""
    return render_template("part1.html")


@part1_bp.route("/part1.html", methods=['GET'])
def part1_html():
    """Render the part1/login page (legacy route)"""
    return render_template("part1.html")


@part1_bp.route("/part1_vulnerable", methods=['GET', 'POST'])
def part1_vulnerable():
    """Handle part1 vulnerable endpoint"""
    current_app.logger.info("---- part1_vulnerable ----")

    if request.method == 'GET':
        password = request.args.get('v_password')
        username = request.args.get('v_username')
        remember = request.args.get('v_remember')
    else:
        password = request.form['v_password']
        username = request.form['v_username']
        remember = request.form['v_remember']

    current_app.logger.info("v_password  -> " + password)
    current_app.logger.info("v_username  -> " + username)
    current_app.logger.info("v_remember  -> " + remember)

    return "/part1_vulnerable "


@part1_bp.route("/part1_correct", methods=['GET', 'POST'])
def part1_correct():
    """Handle part1 correct endpoint"""
    return "/part1_correct"
