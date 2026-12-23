# Part 3 Controller
from flask import Blueprint, render_template
from utils.auth import login_required

part3_bp = Blueprint('part3', __name__)


@part3_bp.before_request
@login_required
def require_login():
    """Login required for all routes"""
    return None


@part3_bp.route("/part3.html", methods=['GET'])
def part3():
    """Render the part3 page"""
    return render_template("part3.html")


@part3_bp.route("/part3_vulnerable", methods=['GET', 'POST'])
def part3_vulnerable():
    """Handle part3 vulnerable endpoint"""
    return render_template("part3.html", books=[], raw=True)


@part3_bp.route("/part3_correct", methods=['GET', 'POST'])
def part3_correct():
    """Handle part3 correct endpoint"""
    return render_template("part3.html", books=[])
