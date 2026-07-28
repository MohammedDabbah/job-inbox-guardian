import re

import numpy as np


CATEGORY_PROTOTYPES = {
    "INTERVIEW_OR_OFFER": [
        "We would like to invite you to an interview.",
        "Please choose a time for your interview.",
        "We are pleased to offer you the position.",
        "A recruiter would like to speak with you.",
        "נשמח להזמין אותך לראיון עבודה.",
        "ברצוננו להציע לך את התפקיד.",
    ],
    "ACTION_REQUIRED": [
        "Please complete the assessment.",
        "Reply with your availability.",
        "Please provide the requested documents.",
        "Complete this task before the deadline.",
        "נא להשלים את המבחן עד למועד האחרון.",
        "נשמח לקבל את זמינותך לראיון.",
    ],
    "REJECTION": [
        "We decided not to move forward with your application.",
        "You were not selected for this position.",
        "We selected another candidate.",
        "Your application will not continue.",
        "החלטנו שלא להתקדם עם המועמדות שלך.",
        "בחרנו להמשיך עם מועמד אחר.",
    ],
    "SPAM": [
        "Unsolicited mass marketing message.",
        "Suspicious job offer asking for money.",
        "Irrelevant promotional recruiting email.",
        "Fraudulent employment opportunity.",
        "הצעת עבודה חשודה המבקשת תשלום.",
    ],
    "NORMAL": [
        "A normal legitimate email with no required action.",
        "General information without a deadline.",
        "A regular newsletter or account notification.",
        "הודעת מידע כללית ללא פעולה נדרשת.",
    ],
}


REJECTION_PATTERNS = [
    r"decided not to (?:move|proceed) forward",
    r"will not be moving forward",
    r"not selected for (?:the|this) (?:role|position)",
    r"other candidates whose .* more closely",
    r"selected another candidate",
    r"לא (?:נוכל|נמשיך|מתקדמים) להתקדם",
    r"החלטנו שלא להתקדם",
    r"מועמד(?:ים)? אחר(?:ים)?",
    r"המועמדות שלך לא (?:תמשיך|התקבלה)",
    r"לצערנו.{0,80}(?:לא|אינך)",
]

INTERVIEW_PATTERNS = [
    r"interview invitation",
    r"schedule (?:an|your) interview",
    r"invite you (?:to|for) (?:an )?interview",
    r"job offer",
    r"offer you the (?:role|position)",
    r"ראיון (?:עבודה|מקצועי|אישי)?",
    r"נשמח להזמין אותך",
    r"הצעת עבודה",
    r"להציע לך את התפקיד",
]

ACTION_PATTERNS = [
    r"your availability",
    r"complete (?:the|this|an) assessment",
    r"reply by",
    r"action required",
    r"please respond",
    r"next steps",
    r"נא (?:להשלים|להשיב|לשלוח|לצרף)",
    r"נדרשת (?:פעולה|תגובה)",
    r"נבקש(?:ך)? (?:להשלים|להשיב|לשלוח)",
    r"זמינות(?:ך)?",
    r"מבחן (?:בית|מקצועי|מיון)",
    r"עד (?:לתאריך|יום)",
]

SUSPICIOUS_PATTERNS = [
    r"pay (?:a|the) fee",
    r"purchase equipment",
    r"send (?:us )?money",
    r"gift card",
    r"telegram interview",
    r"whatsapp interview",
    r"העבר(?:ת|ה) (?:כסף|תשלום)",
    r"כרטיס(?:י)? מתנה",
    r"רכישת ציוד",
]


RULE_CATEGORY_PRIORITY = (
    ("suspicious_language", "SPAM"),
    ("interview_or_offer_language", "INTERVIEW_OR_OFFER"),
    ("action_language", "ACTION_REQUIRED"),
    ("rejection_language", "REJECTION"),
)


class ClassificationService:
    def __init__(
        self,
        embedding_service,
        body_limit=12000,
    ):
        self.embedding_service = embedding_service
        self.body_limit = body_limit

        self._prototype_embeddings = None

    def _ensure_prototypes_loaded(self):
        if self._prototype_embeddings is None:
            self._prototype_embeddings = {}

            for category, examples in (
                CATEGORY_PROTOTYPES.items()
            ):
                self._prototype_embeddings[
                    category
                ] = self.embedding_service.encode(
                    examples
                )

    def clean_email(self, subject, body):
        text = f"Subject: {subject}\n\n{body}"

        text = re.sub(
            r"<script.*?>.*?</script>",
            " ",
            text,
            flags=re.I | re.S,
        )

        text = re.sub(
            r"<style.*?>.*?</style>",
            " ",
            text,
            flags=re.I | re.S,
        )

        text = re.sub(
            r"<[^>]+>",
            " ",
            text,
        )

        text = re.split(
            r"\nOn .+ wrote:\s*\n",
            text,
            maxsplit=1,
        )[0]

        text = re.sub(
            r"\s+",
            " ",
            text,
        ).strip()

        return text[:self.body_limit]

    def detect_rules(self, text):
        lowered = text.lower()
        signals = []

        if any(
            re.search(pattern, lowered)
            for pattern in INTERVIEW_PATTERNS
        ):
            signals.append(
                "interview_or_offer_language"
            )

        if any(
            re.search(pattern, lowered)
            for pattern in ACTION_PATTERNS
        ):
            signals.append("action_language")

        if any(
            re.search(pattern, lowered)
            for pattern in REJECTION_PATTERNS
        ):
            signals.append("rejection_language")

        if any(
            re.search(pattern, lowered)
            for pattern in SUSPICIOUS_PATTERNS
        ):
            signals.append("suspicious_language")

        return signals

    def rule_decision(self, signals):
        for signal, category in RULE_CATEGORY_PRIORITY:
            if signal in signals:
                return category

        return None

    @staticmethod
    def deterministic_result(category):
        scores = {
            name: 0.0
            for name in CATEGORY_PROTOTYPES
        }
        scores[category] = 1.0

        second_category = (
            "NORMAL"
            if category != "NORMAL"
            else "ACTION_REQUIRED"
        )

        return {
            "scores": scores,
            "suggested_category": category,
            "suggested_confidence": 1.0,
            "second_category": second_category,
            "second_confidence": 0.0,
            "confidence_margin": 1.0,
            "evaluated": False,
            "source": "deterministic_rules",
        }

    def calculate_similarity(self, text):
        self._ensure_prototypes_loaded()

        email_embedding = self.embedding_service.encode(
            text
        )

        scores = {}

        for category, prototype_vectors in (
            self._prototype_embeddings.items()
        ):
            similarities = np.dot(
                prototype_vectors,
                email_embedding,
            )

            scores[category] = round(
                float(np.max(similarities)),
                4,
            )

        ordered = sorted(
            scores.items(),
            key=lambda item: item[1],
            reverse=True,
        )

        return {
            "scores": scores,
            "suggested_category": ordered[0][0],
            "suggested_confidence": ordered[0][1],
            "second_category": ordered[1][0],
            "second_confidence": ordered[1][1],
            "confidence_margin": round(
                ordered[0][1] - ordered[1][1],
                4,
            ),
            "evaluated": True,
            "source": "sentence_transformer",
        }

    def classify(self, payload):
        message_id = str(
            payload.get("message_id", "")
        ).strip()

        if not message_id:
            raise ValueError(
                "message_id is required"
            )

        sender = str(
            payload.get("sender", "")
        )[:1000]

        subject = str(
            payload.get("subject", "")
        )[:2000]

        body = str(
            payload.get("body", "")
        )[:100_000]

        gmail_labels = payload.get(
            "gmail_labels",
            [],
        )

        if not isinstance(gmail_labels, list):
            gmail_labels = []

        cleaned_email = self.clean_email(
            subject,
            body,
        )

        rule_signals = self.detect_rules(
            cleaned_email
        )

        rule_category = self.rule_decision(
            rule_signals
        )

        if rule_category:
            similarity = self.deterministic_result(
                rule_category
            )
        else:
            similarity = self.calculate_similarity(
                cleaned_email
            )

        warning = None

        if (
            "action_language" in rule_signals
            and similarity["suggested_category"]
            == "REJECTION"
        ):
            warning = (
                "Rule and sentence model disagree. "
                "Treat as possible action required."
            )

        return {
            "schema_version": "1.0",
            "message_id": message_id,
            "sender": sender,
            "subject": subject,
            "cleaned_email": cleaned_email,
            "gmail_signals": {
                "labels": gmail_labels,
                "gmail_spam": (
                    "SPAM" in gmail_labels
                ),
            },
            "rule_signals": rule_signals,
            "sentence_transformer": similarity,
            "warning": warning,
        }
