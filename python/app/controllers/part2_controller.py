# Part 2 Controller - Form that stores and displays text (Part 1.2)
from flask import Blueprint, render_template, request, current_app, session
from utils.database import get_db
from utils.auth import login_required

part2_bp = Blueprint('part2', __name__)

# Number of submissions shown in the output box.
OUTPUT_BOX_SIZE = 4


def get_last_messages(conn, author):
    """Fetch this user's last submitted texts, newest first."""
    cur = conn.cursor()
    cur.execute(
        "SELECT message FROM messages WHERE author = %s ORDER BY message_id DESC LIMIT %s",
        (author, OUTPUT_BOX_SIZE),
    )
    return [row[0] for row in cur.fetchall()]


@part2_bp.route("/vulnerable_form", methods=['GET'])
@login_required
def vulnerable_form():
    """Render the Part 1.2 page (only for logged-in users)"""
    author = session['user']
    conn = get_db()
    try:
        messages = get_last_messages(conn, author)
    finally:
        conn.close()
    return render_template("part2.html", messages=messages)


@part2_bp.route("/part2_vulnerable", methods=['GET', 'POST'])
@login_required
def part2_vulnerable():
    """Part 1.2 - VULNERABLE form. Insecure on purpose; every weakness is marked VULN."""
    # VULN: the form uses GET, so the submitted text ends up in the URL, browser history and access logs.
    data = request.args if request.method == 'GET' else request.form
    text = data.get('v_text', '')
    author = session['user']

    # VULN: submitted text written to the log in plaintext.
    current_app.logger.info("v_text -> " + text)

    # VULN: no CSRF token.

    # VULN: SQL injection - user input is concatenated into the INSERT.
    # e.g. text = "x'), ('attacker', (SELECT string_agg(message, ' | ') FROM messages)) --"
    # lets the submission query the whole output table (WHERE/LIMIT also work in the subquery).
    query = "INSERT INTO messages (author, message) VALUES ('" + author + "', '" + text + "')"

    conn = get_db()
    try:
        cur = conn.cursor()
        try:
            cur.execute(query)
            conn.commit()
            error = None
        except Exception as e:
            conn.rollback()
            # VULN: database error and query shown to the user (helps error-based SQL injection).
            error = "Database error: " + str(e) + "<br>Query: " + query
        messages = get_last_messages(conn, author)
    finally:
        conn.close()

    return render_template("part2.html", messages=messages, v_message=error)


@part2_bp.route("/part2_correct", methods=['GET', 'POST'])
@login_required
def part2_correct():
    """Handle part2 correct endpoint"""
    return "/part2_correct"
