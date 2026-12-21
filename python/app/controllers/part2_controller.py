# Part 2 Controller
from flask import Blueprint, render_template

part2_bp = Blueprint('part2', __name__)


@part2_bp.route("/part2.html", methods=['GET'])
def part2():
    """Render the part2 page"""
    return render_template("part2.html")


@part2_bp.route("/part2_vulnerable", methods=['GET', 'POST'])
def part2_vulnerable():
    """Handle part2 vulnerable endpoint"""
    return "/part2_vulnerable"


@part2_bp.route("/part2_correct", methods=['GET', 'POST'])
def part2_correct():
    """Handle part2 correct endpoint"""
    return "/part2_correct"
