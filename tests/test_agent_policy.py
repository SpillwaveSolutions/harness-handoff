"""The agent policy every harness reads: one file, with the decision card rule."""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def bullet(title):
    """One top-level policy bullet, sub-bullets included, whitespace folded."""
    with open(os.path.join(ROOT, "CLAUDE.md"), encoding="utf-8") as fh:
        text = fh.read()
    m = re.search(r"^- \*\*%s\*\*.*?(?=^- |^## )" % re.escape(title), text, re.M | re.S)
    return " ".join(m.group(0).split()) if m else ""


class AgentPolicy(unittest.TestCase):
    def test_agents_md_is_the_same_file(self):
        agents = os.path.join(ROOT, "AGENTS.md")
        self.assertTrue(os.path.islink(agents))
        self.assertEqual(os.readlink(agents), "CLAUDE.md")

    def test_every_ask_is_a_card_with_a_recommendation(self):
        rule = bullet("Every ask to the person is a decision card.")
        self.assertIn("never only in prose", rule)
        self.assertIn("Mark the one you recommend", rule)

    def test_an_approval_waits_for_the_person(self):
        """Council B1 on PR 229: "keep going on the recommended option" must
        not let an agent act on an approval nobody has given."""
        rule = bullet("Every ask to the person is a decision card.")
        self.assertIn("Do not take the action until the person approves it", rule)


if __name__ == "__main__":
    unittest.main()
