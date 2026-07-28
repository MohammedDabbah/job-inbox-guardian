import hmac

from flask import (
    Blueprint,
    current_app,
    jsonify,
    request,
)

from controllers.guardian_controller import (
    add_review,
    classify,
    health,
    record_error,
    search_rag,
    send_notification,
)


guardian_routes = Blueprint(
    "guardian",
    __name__,
)


@guardian_routes.before_request
def authenticate():
    if request.endpoint == "guardian.health_route":
        return None

    supplied = request.headers.get(
        "Authorization",
        "",
    )

    expected = (
        f"Bearer "
        f"{current_app.config['API_TOKEN']}"
    )

    if not hmac.compare_digest(
        supplied,
        expected,
    ):
        return jsonify({
            "error": "unauthorized",
        }), 401

    return None


@guardian_routes.get("/health")
def health_route():
    return health()


@guardian_routes.post("/classify")
def classify_route():
    return classify()


@guardian_routes.get("/rag/search")
def search_rag_route():
    return search_rag()


@guardian_routes.post("/rag/review")
def add_review_route():
    return add_review()


@guardian_routes.post("/notifications")
def notification_route():
    return send_notification()


@guardian_routes.post("/errors")
def error_route():
    return record_error()