import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock

from docs.examples.repeat_report import repeat_report


def sample():
    """Read a fresh copy of the example's synthetic input and known answer."""
    path = Path(repeat_report.__file__).with_name("case.json")
    return json.loads(path.read_text(encoding="utf-8"))


class TestRepeatReport(TestCase):
    def test_expand_approved(self):
        """Request repeats with the parent and fail if the response is partial."""
        client = Mock()
        table = sample()["input"]
        table["@odata.count"] = 3
        client.submissions.get_table.return_value = table
        self.assertIs(repeat_report.read_approved(client), table)
        client.submissions.get_table.assert_called_once_with(
            form_id="simple_repeat",
            filter="__system/reviewState eq 'approved'",
            expand="*",
            top=100,
            count=True,
        )
        table["@odata.count"] = 101
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            repeat_report.read_approved(client)

    def test_known_report(self):
        """Group duplicates, preserve zero and retain empty approved sessions."""
        case = sample()
        report = repeat_report.calculate(case["input"])
        self.assertEqual(report, case["expected"])
        html = repeat_report.render(report)
        self.assertEqual(html.count("<section>"), 2)
        self.assertNotIn("A2", html)
        self.assertIn("Frogs</td><td>0", html)
        self.assertIn("No observations recorded", html)

    def test_no_approved_submissions(self):
        """Skip unreviewed records even if they have observations."""
        record = sample()["input"]["value"][0]
        record["__system"]["reviewState"] = None
        report = repeat_report.calculate({"value": [record]})
        self.assertIn("No approved submissions", repeat_report.render(report))

    def test_same_session_number(self):
        """Do not merge two submissions with the same session number."""
        batch = sample()["input"]
        batch["value"][2]["session_num"] = "A1"
        sessions = repeat_report.calculate(batch)["sessions"]
        self.assertEqual([s["session"] for s in sessions], ["A1", "A1"])
        self.assertEqual(sessions[1]["totals"], {})

    def test_print_fields(self):
        """Escape user text and omit notes and names."""
        batch = sample()["input"]
        record = batch["value"][0]
        record.update(session_num="<b>A</b>", name="private")
        record["observation"][0].update(thing="A&B", notes="private")
        html = repeat_report.render(repeat_report.calculate(batch))
        self.assertIn("&lt;b&gt;A&lt;/b&gt;", html)
        self.assertIn("A&amp;B", html)
        self.assertNotIn("private", html)

    def test_invalid_observations(self):
        """Do not silently turn incomplete observations into zeros."""
        batch = sample()["input"]
        row = batch["value"][0]["observation"][0]
        for invalid in (None, True, -1, 1.5, "2"):
            row["count"] = invalid
            with self.subTest(invalid=invalid):
                with self.assertRaisesRegex(ValueError, "count"):
                    repeat_report.calculate(batch)
        row.update(count=1, thing=" ")
        with self.assertRaisesRegex(ValueError, "label"):
            repeat_report.calculate(batch)
