from flask import Flask, request, redirect, url_for, render_template
from database import get_db_connection

app = Flask(__name__)


@app.route("/viikko4", methods=["GET", "POST"])
def viikko4():
    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT total FROM visits WHERE id = 1"
            )
            visits = cursor.fetchone()[0]

    finally:
        connection.close()

    return render_template(
        "viikko4.html",
        visits=visits,
    )

