"""Print a summary of each approved simple_repeat submission.

Run python repeat_report.py sample.html for the offline example. Open the
file and choose Print to save a PDF. Use a new file in a private directory.
For a Central test project with the notebook's simple_repeat.xlsx form,
configure pyODK and run python repeat_report.py report.html --project-id 123
with your project ID. The example rejects more than 100 submissions. Each
observation needs a label and a nonnegative integer count. The report can
contain sensitive data. Check it before sharing.

See the working-with-repeats notebook for the form and expanded response,
and the mail_merge example for using only approved submissions.
"""

import argparse
import json
from collections import Counter
from html import escape
from pathlib import Path


def read_approved(client):
    """Fetch a small set of submissions, keeping observations with their parent."""
    table = client.submissions.get_table(
        form_id="simple_repeat",
        filter="__system/reviewState eq 'approved'",
        expand="*",
        top=100,
        count=True,
    )
    if int(table["@odata.count"]) != len(table["value"]):
        raise ValueError("Incomplete report. Narrow the filter or handle pagination.")
    return table


def calculate(batch):
    """Sum counts within each approved submission, even with repeated labels."""
    sessions = []
    for record in batch["value"]:
        if record["__system"]["reviewState"] != "approved":
            continue

        observations = record["observation"]
        totals = Counter()
        for row in observations:
            thing, count = row["thing"], row["count"]
            if not isinstance(thing, str) or not thing.strip():
                raise ValueError("Missing observation label.")
            if isinstance(count, bool) or not isinstance(count, int) or count < 0:
                raise ValueError("Each observation needs a nonnegative integer count.")
            totals[thing] += count

        sessions.append(
            {
                "session": str(record["session_num"] or "(unnumbered)"),
                "rows": len(observations),
                "totals": dict(totals),
            }
        )
    return {"sessions": sessions}


def render(report):
    """Start each submission on a fresh printed page, including empty repeats."""
    parts = [
        '<!doctype html><html lang="en"><meta charset="utf-8">',
        "<title>Approved observations</title>",
        "<style>section + section { break-before: page }"
        " th, td { text-align: left; padding: 0.3em }</style><body>",
    ]
    if not report["sessions"]:
        parts.append("<p>No approved submissions.</p>")
    for number, session in enumerate(report["sessions"], start=1):
        parts.append(
            f"<section><h1>Session {escape(session['session'])}</h1>"
            f"<p>Approved submission {number} · Repeat rows: {session['rows']}</p>"
        )
        if session["rows"]:
            parts.append(
                "<table><thead><tr><th>Observation</th><th>Total</th></tr></thead><tbody>"
            )
            parts.extend(
                f"<tr><td>{escape(thing)}</td><td>{count}</td></tr>"
                for thing, count in sorted(session["totals"].items())
            )
            parts.append("</tbody></table>")
        else:
            parts.append("<p>No observations recorded.</p>")
        parts.append("</section>")
    return "\n".join([*parts, "</body></html>"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New HTML file")
    parser.add_argument(
        "--project-id", type=int, help="Read from Central instead of the sample"
    )
    args = parser.parse_args()
    if args.project_id is None:
        fixture = Path(__file__).with_name("case.json")
        sample = json.loads(fixture.read_text(encoding="utf-8"))
        result = calculate(sample["input"])
        if result != sample["expected"]:
            raise SystemExit("The sample totals changed.")
    else:
        from pyodk.client import Client

        with Client(project_id=args.project_id) as central:
            result = calculate(read_approved(central))

    with args.output.open("x", encoding="utf-8") as output:
        output.write(render(result))
