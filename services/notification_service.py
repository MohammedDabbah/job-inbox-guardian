import subprocess


APPLE_SCRIPT = """
on run argv
    set notificationTitle to item 1 of argv
    set notificationMessage to item 2 of argv

    display notification notificationMessage with title notificationTitle
end run
"""


class NotificationService:
    def __init__(self, enabled=True):
        self.enabled = enabled

    def send(self, title, message):
        if not self.enabled:
            return {
                "delivered": False,
                "reason": "notifications_disabled",
            }

        subprocess.run(
            [
                "/usr/bin/osascript",
                "-e",
                APPLE_SCRIPT,
                "--",
                title[:100],
                message[:500],
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=5,
        )

        return {
            "delivered": True,
        }