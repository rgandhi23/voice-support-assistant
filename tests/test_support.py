import os
import unittest
from unittest.mock import patch
from support import draft, retrieve


class SupportTests(unittest.TestCase):
    def test_retrieves_billing(self):
        self.assertEqual(retrieve("I was charged twice and need a refund")["id"], "billing-01")

    def test_unknown_escalates(self):
        self.assertIsNone(retrieve("Where is my dog?"))
        self.assertEqual(draft("Where is my dog?")["mode"], "handoff")

    def test_ambiguous_refund_does_not_get_duplicate_charge_article(self):
        self.assertIsNone(retrieve("What is the refund policy?"))
        self.assertEqual(draft("What is the refund policy?")["mode"], "handoff")

    def test_draft_is_grounded_without_key(self):
        with patch.dict(os.environ, {}, clear=True):
            result = draft("Forgot my password")
        self.assertEqual(result["mode"], "local")
        self.assertEqual(result["source"]["id"], "account-01")


if __name__ == "__main__":
    unittest.main()
