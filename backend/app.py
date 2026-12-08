
import os
from contextlib import closing
from flask import Flask, jsonify, request
from psycopg2.extras import RealDictCursor
from database import get_db_connection


app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 32 * 1024

APP_VERSION = os.environ.get("APP_VERSION", "development")


# Health check endpoint
@app.route("/api/health", methods=["GET"])
def health_check():
    try:
        with closing(get_db_connection()) as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()

        return jsonify({
            "status": "healthy",
            "database": "connected",
            "version": APP_VERSION
        }), 200

    except Exception:
        app.logger.exception("Database health check failed")

        return jsonify({
            "status": "unhealthy",
            "database": "disconnected",
            "version": APP_VERSION
        }), 503


# Version endpoint
@app.route("/api/version", methods=["GET"])
def get_version():
    return jsonify({
        "application": "FormFlow",
        "version": APP_VERSION
    }), 200


# Retrieve saved feedback
@app.route("/api/feedback", methods=["GET"])
def get_feedback():
    try:
        with closing(get_db_connection()) as conn:
            with conn.cursor(
                cursor_factory=RealDictCursor
            ) as cursor:

                cursor.execute("""
                    SELECT id, name, feedback, created_at
                    FROM feedback
                    ORDER BY created_at DESC
                    LIMIT 50
                """)

                records = cursor.fetchall()

        for record in records:
            record["created_at"] = (
                record["created_at"].isoformat()
            )

        return jsonify(records), 200

    except Exception:
        app.logger.exception("Unable to retrieve feedback")

        return jsonify({
            "error": "Unable to retrieve feedback"
        }), 500


# Receive and save new feedback
@app.route("/api/feedback", methods=["POST"])
def submit_feedback():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid request"
        }), 400

    fields = ["name", "email", "feedback"]

    if not all(
        isinstance(data.get(field), str)
        for field in fields
    ):
        return jsonify({
            "error": "All fields are required"
        }), 400

    name = data["name"].strip()
    email = data["email"].strip()
    feedback = data["feedback"].strip()

    if not name or not email or not feedback:
        return jsonify({
            "error": "All fields are required"
        }), 400

    if (
        len(name) > 100
        or len(email) > 254
        or len(feedback) > 2000
    ):
        return jsonify({
            "error": "Input exceeds allowed length"
        }), 400

    if (
        email.count("@") != 1
        or not all(email.split("@"))
        or any(char.isspace() for char in email)
    ):
        return jsonify({
            "error": "Invalid email address"
        }), 400

    try:
        with closing(get_db_connection()) as conn:
            with conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        INSERT INTO feedback
                            (name, email, feedback)
                        VALUES (%s, %s, %s)
                        RETURNING id
                    """, (name, email, feedback))

                    feedback_id = cursor.fetchone()[0]

        return jsonify({
            "message": "Feedback submitted successfully",
            "id": feedback_id
        }), 201

    except Exception:
        app.logger.exception("Unable to save feedback")

        return jsonify({
            "error": "Unable to save feedback"
        }), 500


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
