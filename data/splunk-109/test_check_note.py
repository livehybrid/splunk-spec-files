"""Tests for check_note.py and for the 10.9 spec review note itself.

Run: python3 -m unittest discover -s data/splunk-109 -p 'test_*.py'
"""
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

import check_note  # noqa: E402

SECTIONS = "\n".join([
    "## 1. New .conf files and new settings",
    "## 2. Removed or deprecated settings",
    "## 3. Changed defaults and behaviour",
    "## 4. Security-relevant changes",
    "## 5. The 10 most interesting changes for app developers",
    "## 6. Re-test checklist when upgrading",
])

SPEC = """\
[general]
* General stanza.

alpha = <boolean>
* Alpha does a thing.
  Continued text.
* Default: true

beta = <integer>
* Beta. Unlike 'alpha', beta counts.
* Default: 3
"""


class FakeRepoMixin:
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "demo.conf.spec").write_text(SPEC)
        self.repo = check_note.Repo(self.root)

    def tearDown(self):
        self.tmp.cleanup()

    def run_note(self, body, strict=True):
        return check_note.check(SECTIONS + "\n" + body + "\n", self.repo, strict)


class RealNoteTest(unittest.TestCase):
    def test_spec_review_note_is_clean(self):
        note = (HERE / "spec-review.md").read_text(encoding="utf-8")
        errors, warnings, count = check_note.check(note, check_note.Repo(ROOT), strict=False)
        self.assertEqual(errors, [], "\n".join(errors))
        self.assertGreater(count, 200)


class CitationGuardTest(FakeRepoMixin, unittest.TestCase):
    def test_good_row_passes(self):
        errors, _, count = self.run_note("| `alpha` | Does a thing | true | `demo.conf.spec:7` |")
        self.assertEqual(errors, [])
        self.assertEqual(count, 1)

    def test_row_citation_in_wrong_block_fails(self):
        errors, _, _ = self.run_note("| `alpha` | Does a thing | true | `demo.conf.spec:11` |")
        self.assertTrue(any("does not belong to 'alpha'" in e for e in errors), errors)

    def test_mention_in_other_block_fails(self):
        # Line 10 mentions 'alpha' but belongs to beta's block.
        errors, _, _ = self.run_note("| `alpha` | Does a thing | true | `demo.conf.spec:10` |")
        self.assertTrue(any("does not belong to 'alpha'" in e for e in errors), errors)

    def test_stanza_needle(self):
        errors, _, _ = self.run_note("| `[general]` | Stanza | n/a | `demo.conf.spec:1` |")
        self.assertEqual(errors, [])

    def test_out_of_range_fails(self):
        errors, _, _ = self.run_note("See `demo.conf.spec:999`.")
        self.assertTrue(any("out of range" in e for e in errors), errors)

    def test_missing_file_fails(self):
        errors, _, _ = self.run_note("See `nosuch.conf.spec:1`.")
        self.assertTrue(any("not found" in e for e in errors), errors)

    def test_unknown_ref_is_error_when_strict(self):
        errors, _, _ = self.run_note("See `demo.conf.spec@no-such-ref:1`.", strict=True)
        self.assertTrue(any("not found" in e for e in errors), errors)

    def test_unknown_ref_is_warning_when_lenient(self):
        errors, warnings, _ = self.run_note("See `demo.conf.spec@no-such-ref:1`.", strict=False)
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 1)

    def test_missing_section_fails(self):
        errors, _, _ = check_note.check("See `demo.conf.spec:1`.\n", self.repo)
        self.assertTrue(any("missing section" in e for e in errors), errors)


class StyleGuardTest(FakeRepoMixin, unittest.TestCase):
    def body(self, text):
        return text + " `demo.conf.spec:1`"

    def test_em_dash_fails(self):
        errors, _, _ = self.run_note(self.body("This — that."))
        self.assertTrue(any("em dash" in e for e in errors), errors)

    def test_oxford_comma_fails(self):
        errors, _, _ = self.run_note(self.body("Red, green, and blue."))
        self.assertTrue(any("Oxford comma" in e for e in errors), errors)

    def test_no_oxford_comma_passes(self):
        errors, _, _ = self.run_note(self.body("Red, green and blue."))
        self.assertEqual(errors, [])

    def test_american_spelling_fails(self):
        errors, _, _ = self.run_note(self.body("Default behavior changed. We optimize it."))
        self.assertEqual(len([e for e in errors if "American" in e]), 2, errors)

    def test_code_spans_are_exempt(self):
        errors, _, _ = self.run_note(self.body("Setting `behavior, x, and y` here."))
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
