import unittest

import numpy as np

from services.classification_service import (
    ClassificationService,
)


class FakeEmbeddingService:
    def __init__(self):
        self.calls = []

    def encode(self, value):
        self.calls.append(value)

        if isinstance(value, list):
            return np.ones((len(value), 3))

        return np.ones(3)


class ClassificationServiceTests(unittest.TestCase):
    def setUp(self):
        self.embeddings = FakeEmbeddingService()
        self.service = ClassificationService(
            embedding_service=self.embeddings
        )

    def classify(self, subject, body=""):
        return self.service.classify({
            "message_id": "message-1",
            "subject": subject,
            "body": body,
            "gmail_labels": ["INBOX"],
        })

    def assert_rule_category(
        self,
        expected_category,
        subject,
        body="",
    ):
        result = self.classify(subject, body)

        self.assertEqual(
            expected_category,
            result["sentence_transformer"][
                "suggested_category"
            ],
        )
        self.assertEqual(
            "deterministic_rules",
            result["sentence_transformer"]["source"],
        )
        self.assertEqual([], self.embeddings.calls)

    def test_english_interview_is_decisive(self):
        self.assert_rule_category(
            "INTERVIEW_OR_OFFER",
            "Interview invitation",
            "Please choose a time.",
        )

    def test_hebrew_interview_is_decisive(self):
        self.assert_rule_category(
            "INTERVIEW_OR_OFFER",
            "הזמנה לראיון עבודה",
            "נשמח להזמין אותך לשיחה.",
        )

    def test_english_rejection_is_decisive(self):
        self.assert_rule_category(
            "REJECTION",
            "Application update",
            "We decided not to move forward.",
        )

    def test_hebrew_rejection_is_decisive(self):
        self.assert_rule_category(
            "REJECTION",
            "עדכון לגבי המועמדות",
            "החלטנו שלא להתקדם עם המועמדות שלך.",
        )

    def test_hebrew_action_is_decisive(self):
        self.assert_rule_category(
            "ACTION_REQUIRED",
            "נדרשת פעולה",
            "נא להשלים את מבחן הבית עד יום ראשון.",
        )

    def test_suspicious_email_is_decisive(self):
        self.assert_rule_category(
            "SPAM",
            "Immediate job offer",
            "Purchase equipment with a gift card.",
        )

    def test_action_wins_over_rejection(self):
        self.assert_rule_category(
            "ACTION_REQUIRED",
            "Application update",
            (
                "We decided not to move forward for one role. "
                "Please respond about another position."
            ),
        )

    def test_normal_email_uses_shared_embeddings(self):
        result = self.classify(
            "Monthly account update",
            "Here is general information.",
        )

        self.assertTrue(
            result["sentence_transformer"]["evaluated"]
        )
        self.assertEqual(
            "sentence_transformer",
            result["sentence_transformer"]["source"],
        )
        self.assertGreater(
            len(self.embeddings.calls),
            0,
        )

    def test_message_id_is_required(self):
        with self.assertRaisesRegex(
            ValueError,
            "message_id is required",
        ):
            self.service.classify({
                "subject": "Hello",
                "body": "World",
            })


if __name__ == "__main__":
    unittest.main()
