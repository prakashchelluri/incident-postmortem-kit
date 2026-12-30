import csv
import io
import json

import pytest

from postmortem.cli import main


@pytest.mark.parametrize("fmt", ["csv", "json"])
def test_export_actions(tmp_path, capsys, fmt):
    source = tmp_path / "incident.yaml"
    source.write_text(
        """action_items:
  - action: |-
      Update "usage", examples
      and docs | portal
    owner: Zoë
    due: 2026-03-10
  - action: Check alerts
    status: done
""",
        encoding="utf-8",
    )
    assert main(["actions", str(source), "--format", fmt]) == 0
    out = capsys.readouterr().out
    rows = json.loads(out) if fmt == "json" else list(csv.DictReader(io.StringIO(out)))
    assert rows == [
        {
            "action": 'Update "usage", examples\nand docs | portal',
            "owner": "Zoë",
            "due": "2026-03-10",
            "status": "open",
        },
        {"action": "Check alerts", "owner": "", "due": "", "status": "done"},
    ]


def test_empty_actions(tmp_path, capsys):
    source = tmp_path / "empty.yaml"
    source.write_text("action_items: []", encoding="utf-8")
    assert main(["actions", str(source), "--format", "csv"]) == 0
    assert capsys.readouterr().out.splitlines() == ["action,owner,due,status"]
    assert main(["actions", str(source), "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out) == []


def test_malformed_action_does_not_leave_partial_output(tmp_path, capsys):
    source = tmp_path / "bad.yaml"
    source.write_text("action_items: [{action: first}, invalid]", encoding="utf-8")
    assert main(["actions", str(source), "--format", "csv"]) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "action_items" in captured.err
