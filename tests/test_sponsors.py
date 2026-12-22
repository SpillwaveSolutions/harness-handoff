#!/usr/bin/env python3
"""#181 / #182. `handoff.sponsors` in .work/config.yml names every identity
the sponsor goes by. Matching ignores case. A name marked "(unverified)" is
never the sponsor; the mark is stripped only to report it. With no sponsors
configured, nobody is the sponsor."""
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bin", "wiki-ticket"))
import checkpoint  # noqa: E402


class LoadSponsors(unittest.TestCase):
    def parse(self, text):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        path = os.path.join(d, "config.yml")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(text)
        return checkpoint.load_sponsors(path)

    def test_inline_list(self):
        self.assertEqual(
            self.parse("handoff:\n  sponsors: [RichardHightower, 'rick']\n"),
            ["RichardHightower", "rick"])

    def test_block_list_beside_workers(self):
        self.assertEqual(
            self.parse("handoff:\n  workers: [ada]\n  sponsors:\n"
                       "    - rick\n  checks:\n    smoke: x\n"),
            ["rick"])

    def test_absent_key_or_file_is_empty(self):
        self.assertEqual(self.parse("handoff:\n  workers: [ada]\n"), [])
        self.assertEqual(checkpoint.load_sponsors("/nonexistent/c.yml"), [])

    def test_an_unreadable_config_reads_as_no_sponsors(self):
        # Council F4: a read error must not stop `worklog show`; it makes
        # nobody the sponsor. (A directory raises IsADirectoryError.)
        d = tempfile.mkdtemp()
        self.addCleanup(os.rmdir, d)
        self.assertEqual(checkpoint.load_sponsors(d), [])

    def test_sponsors_outside_handoff_are_ignored(self):
        self.assertEqual(self.parse("other:\n  sponsors: [rick]\n"), [])

    def test_this_repo_names_its_sponsor(self):
        self.assertEqual(
            checkpoint.load_sponsors(os.path.join(ROOT, ".work", "config.yml")),
            ["RichardHightower", "rick"])


class IsSponsor(unittest.TestCase):
    SPONSORS = ["RichardHightower", "rick"]

    def test_any_case_and_any_alias(self):
        self.assertTrue(checkpoint.is_sponsor("RICK", self.SPONSORS))
        self.assertTrue(checkpoint.is_sponsor(" richardhightower ", self.SPONSORS))

    def test_unverified_is_never_the_sponsor(self):
        self.assertFalse(checkpoint.is_sponsor("rick (unverified)", self.SPONSORS))
        self.assertFalse(checkpoint.is_sponsor("rick (UNVERIFIED)", self.SPONSORS))
        self.assertTrue(checkpoint.names_sponsor("rick (unverified)", self.SPONSORS))

    def test_others_and_empty(self):
        self.assertFalse(checkpoint.is_sponsor("bea", self.SPONSORS))
        self.assertFalse(checkpoint.is_sponsor("", self.SPONSORS))
        self.assertFalse(checkpoint.is_sponsor("rick", []))
        self.assertFalse(checkpoint.is_sponsor("rick", None))

    def test_bare_name(self):
        self.assertEqual(checkpoint.bare_name("Rick (unverified)"), "Rick")
        self.assertEqual(checkpoint.bare_name(" bea "), "bea")


class Words(unittest.TestCase):
    CURRENT = "a41c0d20" + "1" * 32

    def rec(self, by, recorded_by=None):
        return {"revision": {"sha": self.CURRENT},
                "verdicts": [{"kind": "approval", "by": by,
                              "result": "approved", "revision": self.CURRENT,
                              "recorded_by": by if recorded_by is None
                              else recorded_by}]}

    def test_an_approval_row_without_a_recorder_is_unverified(self):
        # Council F1: rows written before recorded_by existed are claims.
        rec = self.rec("Rick", recorded_by="")
        self.assertIn("recorded by an unnamed writer; not verified as the "
                      "sponsor's.", checkpoint.verdict_words(rec, ["rick"]))

    def test_the_tracker_fallback_is_never_the_sponsor(self):
        # Council F7: "tracker" names nobody, even if a config lists it.
        self.assertFalse(checkpoint.is_sponsor("tracker", ["tracker"]))
        self.assertFalse(checkpoint.is_sponsor("Tracker", ["tracker"]))

    def test_approval_words(self):
        self.assertIn("approved by the sponsor at a41c0d20",
                      checkpoint.verdict_words(self.rec("Rick"), ["rick"]))
        self.assertIn("approval by bea at a41c0d20; not the sponsor.",
                      checkpoint.verdict_words(self.rec("bea"), ["rick"]))
        self.assertIn("not the sponsor.",
                      checkpoint.verdict_words(self.rec("rick")))

    def test_not_sponsor_words(self):
        self.assertIn("edited by bea, who is not a configured sponsor",
                      checkpoint.not_sponsor_words("bea", ["rick"]))
        self.assertIn("edited by tracker",
                      checkpoint.not_sponsor_words("", ["rick"]))
        self.assertIn("names rick, a sponsor, but the tracker did not report",
                      checkpoint.not_sponsor_words("rick (unverified)", ["rick"]))


if __name__ == "__main__":
    unittest.main()
