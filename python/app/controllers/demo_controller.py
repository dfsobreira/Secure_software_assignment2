# Demo Controller
from flask import Blueprint
from app import logger
from app.utils.database import get_db

demo_bp = Blueprint('demo', __name__)


@demo_bp.route("/demo", methods=['GET', 'POST'])
def demo():
    """Demo endpoint to show database contents"""
    logger.info("\n DEMO \n")

    conn = get_db()
    cur = conn.cursor()

    logger.info("---- users  ----")
    cur.execute("SELECT * FROM users")
    rows = cur.fetchall()

    for row in rows:
        logger.info(row)

    logger.info("---- messages ----")
    cur.execute("SELECT * FROM messages")
    rows = cur.fetchall()

    for row in rows:
        logger.info(row)

    logger.info("---- books ----")
    cur.execute("SELECT * FROM books")
    rows = cur.fetchall()

    for row in rows:
        logger.info(row)

    conn.close()
    logger.info("\n---------------------\n\n")

    return "/demo"
