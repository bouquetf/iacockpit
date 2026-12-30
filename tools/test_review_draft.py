"""Regression checks for the non-authoritative review draft."""

import unittest
from unittest.mock import patch

from tools import review_draft


class DraftTest(unittest.TestCase):
    def setUp(self):
        context = dict(attempt="one", requestedSha="head", testedSha="head", targetSha="base", packageSha256="pkg")
        self.proposal = dict(context=context)
        self.replay = dict(context=dict(context, timestampMs=1, installationSha256="host"), observations={"version": 1})

    def check(self):
        return review_draft.reconcile(self.proposal, self.replay, "head", "base", "one")

    @patch.object(review_draft, "inventory", return_value=("revision", {}))
    @patch.object(review_draft.review, "compare", return_value=("PASS", {}))
    def test_only_a_comparable_draft_is_returned(self, compare, inventory):
        draft, _ = self.check()
        self.assertEqual(self.replay["context"], draft["context"])
        self.assertEqual(self.replay["observations"], draft["observations"])
        self.assertNotIn("observations", self.proposal)
        self.assertEqual([("head",), ("base",)], [call.args for call in inventory.call_args_list])
        compare.return_value = ("FAIL", {})
        with self.assertRaisesRegex(ValueError, "Comparison failed"):
            self.check()

    @patch.object(review_draft.review, "compare")
    def test_reject_boolean_conflicts_before_replacing_evidence(self, compare):
        self.proposal["observations"] = {"samples": [{"value": True}]}
        self.replay["observations"] = {"samples": [{"value": 1}]}
        with self.assertRaisesRegex(ValueError, "Conflicting observations"):
            self.check()
        self.proposal["context"]["build"] = True
        self.replay["context"]["build"] = 1
        with self.assertRaisesRegex(ValueError, "Conflicting CI contexts"):
            self.check()
        compare.assert_not_called()

    def test_never_mix_attempts_or_packages_on_the_same_revision(self):
        for field in ("attempt", "requestedSha", "targetSha", "testedSha", "packageSha256"):
            with self.subTest(field=field), patch.dict(self.replay["context"], {field: "different"}):
                with self.assertRaises(ValueError):
                    self.check()
        self.proposal["observations"] = {"version": 2}
        with self.assertRaisesRegex(ValueError, "Conflicting observations"):
            self.check()
