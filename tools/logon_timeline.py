"""Build a UTC timeline from Windows Security events in a local JSONL file."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

OUTCOMES = {"4624": "success", "4625": "failure"}


def read_event(entry):
    if not isinstance(entry, dict):
        raise ValueError("expected a JSON object")

    alert_id = entry.get("id")
    data = entry if "win" in entry else entry.get("data")
    win = data.get("win") if isinstance(data, dict) else None
    if not isinstance(win, dict):
        return None

    system = win.get("system", {})
    if not isinstance(system, dict):
        raise ValueError("win.system must be an object")
    event_id = str(system.get("eventID"))
    if event_id not in OUTCOMES:
        return None

    raw_time = system.get("systemTime")
    if not isinstance(raw_time, str):
        raise ValueError("expected win.system.systemTime")
    timestamp = datetime.fromisoformat(raw_time)
    if timestamp.tzinfo is None:
        raise ValueError("systemTime must include a timezone")

    event_data = win.get("eventdata", {})
    if not isinstance(event_data, dict):
        raise ValueError("win.eventdata must be an object")

    return {
        "timestamp_utc": timestamp.astimezone(timezone.utc).isoformat(timespec="microseconds"),
        "computer": system.get("computer"),
        "record_id": system.get("eventRecordID"),
        "event_id": int(event_id),
        "result": OUTCOMES[event_id],
        "target_domain": event_data.get("targetDomainName"),
        "target_user": event_data.get("targetUserName"),
        "logon_type": event_data.get("logonType"),
        "source_ip": event_data.get("ipAddress"),
        "status": event_data.get("status"),
        "sub_status": event_data.get("subStatus"),
        "wazuh_alert_id": alert_id,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("events", type=Path, help="Input file with one JSON event per line")
    args = parser.parse_args()
    events = []

    try:
        with args.events.open(encoding="utf-8-sig") as source:
            for number, line in enumerate(source, start=1):
                if not line.strip():
                    continue
                try:
                    event = read_event(json.loads(line))
                except ValueError as error:
                    parser.exit(2, f"Line {number}: {error}\n")
                if event is not None:
                    events.append(event)
    except (OSError, UnicodeError) as error:
        parser.exit(1, f"Could not read input: {error}\n")

    events.sort(key=lambda event: event["timestamp_utc"])
    print(json.dumps(events, indent=2))


if __name__ == "__main__":
    main()
