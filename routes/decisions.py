import secrets
import sqlite3

from flask import (Blueprint, abort, current_app, flash, redirect, render_template,
                   request, session, url_for)

from services.ai_service import AiServiceError
from services.decision_service import CRITERIA, STRATEGIES, DecisionService, compare, parse_weights
from services.decision_store import DecisionStore
from services.search_service import SearchService


decisions = Blueprint("decisions", __name__)


@decisions.before_request
def protect_forms():
    if "dss_csrf" not in session:
        session["dss_csrf"] = secrets.token_urlsafe(32)
    if request.method == "POST" and not secrets.compare_digest(
            session["dss_csrf"], request.form.get("csrf_token", "")):
        abort(400, description="The form expired. Reload the Decision Support page and try again.")


@decisions.route("/decisions", methods=["GET", "POST"])
@decisions.get("/decisions/<comparison_id>")
def workspace(comparison_id=None):
    store = DecisionStore(current_app.config["DSS_DB_PATH"])
    error, status, snapshot = None, 200, None
    threats, history, reviews = [], [], []
    metrics = None
    selected = request.form.get("threat_id", "")
    objective = request.form.get("objective", "").strip()
    weights = session.get("dss_weights", {key: 3 for key, _ in CRITERIA})
    try:
        threats = SearchService(current_app.config["DATA_DIR"]).load_threats()
        if comparison_id:
            snapshot = store.get(comparison_id)
            if snapshot is None:
                abort(404)
            reviews = store.reviews(comparison_id)
            selected = snapshot["threat"]["id"]
            objective = snapshot["objective"]
            weights = snapshot["weights"]
        if request.method == "POST":
            weights = parse_weights(request.form)
            if len(objective) > 600:
                raise ValueError("Keep the decision objective within 600 characters.")
            threat = next((record for record in threats if record["id"] == selected), None)
            if threat is None:
                raise ValueError("Select a threat from the bundled records.")
            feedback = store.feedback(selected)
            generated = DecisionService(current_app.config).generate(threat, objective, feedback)
            alternatives = compare(threat, weights)
            top_ids = [item["id"] for item in alternatives if item["total"] == alternatives[0]["total"]]
            identifier = store.save({"threat": threat, "objective": objective, "weights": weights,
                                     "generated": generated, "comparison": alternatives, "top_ids": top_ids,
                                     "model": current_app.config["OLLAMA_MODEL"], "policy": "ordinal-v1",
                                     "feedback_used": feedback})
            session["dss_weights"] = weights
            return redirect(url_for("decisions.workspace", comparison_id=identifier, _method="GET"))
        history, metrics = store.history(), store.metrics()
    except AiServiceError as exc:
        error, status = str(exc), 503
    except ValueError as exc:
        error, status = str(exc), 400
    except (OSError, sqlite3.Error):
        current_app.logger.exception("Unable to load decision workspace")
        error, status = "Local records or decision storage are unavailable. Check the app log and try again.", 503
    return render_template("decisions.html", threats=threats, selected=selected, objective=objective,
                           weights=weights, criteria=CRITERIA, strategies=STRATEGIES,
                           snapshot=snapshot, reviews=reviews, history=history, metrics=metrics,
                           error=error), status


@decisions.post("/decisions/<comparison_id>/review")
def review(comparison_id):
    store = DecisionStore(current_app.config["DSS_DB_PATH"])
    try:
        if store.get(comparison_id) is None:
            abort(404)
        store.review(comparison_id, request.form)
        flash("Decision and feedback saved locally. Future comparisons for this threat will include the latest reviewer concerns.", "success")
    except ValueError as exc:
        flash(str(exc), "error")
    except (OSError, sqlite3.Error):
        current_app.logger.exception("Unable to save decision review")
        flash("Feedback could not be saved. Please try again.", "error")
    return redirect(url_for("decisions.workspace", comparison_id=comparison_id, _method="GET") + "#review")
