import logging
from datetime import datetime, timezone


class ErrorLogService:
    ALLOWED_FIELDS = {
        "message_id",
        "workflow",
        "node",
        "stage",
        "error_code",
        "error_message",
        "execution_id",
    }

    def __init__(self):
        self.logger = logging.getLogger(
            "job_inbox_guardian"
        )

    def record(self, payload):
        sanitized = {
            key: str(value)[:500]
            for key, value in payload.items()
            if key in self.ALLOWED_FIELDS
        }

        sanitized["timestamp"] = (
            datetime.now(timezone.utc)
            .isoformat()
        )

        # Do not log the email body, OAuth tokens,
        # API token, or complete n8n payload.
        self.logger.error(
            "guardian_error=%s",
            sanitized,
        )

        return sanitized