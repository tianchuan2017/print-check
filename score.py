"""Score saved Patram Playground decisions against the original labels, offline."""
import csv
import hashlib
import json
import statistics
from pathlib import Path

here = Path(__file__).resolve().parent
labels = {
    "expected": "bb39dce29a1bd6195f6fce15b76a0b970729bd9563abcf3b84f653ac6b7866ed",
    "challenge": "6ce0a739ffb41ba873c22124181febe9a9f2e63d4d5d386741499a18cebb9ff9",
    "unseen": "cbabec439ddd18666a2afd6a9d5f72cc283aed9bffa82a8dc5c042bdc5a59e9f",
}
workflows = {"before": ("proof", "results"), "after": ("masthead", "checked")}
with (here / "timings.csv").open() as f:
    timing = {r["sheet"]: r for r in csv.DictReader(f)}
rows = []
for group, digest in labels.items():
    path = here / (group + ".csv")
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, path
    for source in csv.DictReader(path.read_text().splitlines()):
        sheet = source["sheet"]
        assert sheet == f"{len(rows) + 1:02d}.pdf"
        assert hashlib.sha256((here / "checks" / sheet).read_bytes()).hexdigest() == source["sha256"]
        row = dict(group=group, sheet=sheet, expected=source["expected"], reason=source["reason"])
        for version, (workflow, folder) in workflows.items():
            spec = json.loads((here / (workflow + ".json")).read_text())
            response = json.loads((here / folder / (sheet[:-4] + ".json")).read_text())
            assert response["workflow"] == spec["name"]
            assert all(b["status"] == "done" for b in response["blocks"])
            facts = response["blocks"][1]["facts"]
            # A unique order code ties each result to its source page.
            assert facts["ordered_code"] == source["booking_code"], sheet
            rules = response["decision"]["rules"]
            assert [r["id"] for r in rules] == [r["id"] for r in spec["blocks"][2]["rules"]]
            flags = [r["id"] for r in rules if r["status"] == "flag"]
            status = response["decision"]["outcome"]["status"]
            row[version] = {"approve": "match", "refer": "review"}[status]
            assert bool(flags) == (row[version] == "review")
            row[version + "_flags"] = " ".join(flags)
            row[version + "_seconds"] = timing[sheet][version + "_seconds"]
        rows.append(row)

assert len(rows) == 30
with (here / "runs.csv").open("w", newline="") as f:
    out = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
for name, batch in [("Development", rows[:24]), ("Unseen", rows[24:]), ("All", rows)]:
    print(name)
    for version in workflows:
        matches = [r for r in batch if r["expected"] == "match"]
        issues = [r for r in batch if r["expected"] == "review"]
        clean = sum(r[version] == "match" for r in matches)
        caught = sum(r[version] == "review" for r in issues)
        slow = statistics.median(float(r[version + "_seconds"]) for r in batch)
        misses = [r["sheet"] for r in batch if r[version] != r["expected"]]
        print(f"  {version:6}  {clean+caught}/{len(batch)} correct   clean {clean}/{len(matches)}"
              f"   flagged {caught}/{len(issues)}   median {slow:g}s   errors {misses}")
