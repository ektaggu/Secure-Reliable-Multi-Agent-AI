
import json
import hashlib
import sys


def verify_audit_log(log_file, run_id):
    previous_hash = "0" * 64
    expected_sequence = 0
    events_checked = 0

    try:
        with open(log_file, "r", encoding="utf-8") as file:
            for line in file:
                if not line.lstrip().startswith("{"):
                    continue

                record = json.loads(line)

                if record.get("run_id") != run_id:
                    continue

                details = record.get("details", {})
                expected_sequence += 1
                events_checked += 1

                if record.get("sequence") != expected_sequence:
                    return False, events_checked, "Sequence mismatch"

                if details.get("previous_hash") != previous_hash:
                    return False, events_checked, "Previous hash mismatch"

                chain_payload = {
                    "run_id": record["run_id"],
                    "sequence": record["sequence"],
                    "event": record["event"],
                    "details": {
                        key: value
                        for key, value in details.items()
                        if key not in ("previous_hash", "event_hash")
                    },
                    "previous_hash": details["previous_hash"]
                }

                canonical_data = json.dumps(
                    chain_payload,
                    sort_keys=True,
                    ensure_ascii=False,
                    separators=(",", ":")
                )

                calculated_hash = hashlib.sha256(
                    canonical_data.encode("utf-8")
                ).hexdigest()

                if calculated_hash != details.get("event_hash"):
                    return False, events_checked, "Event hash mismatch"

                previous_hash = calculated_hash

        if events_checked == 0:
            return False, 0, "No matching events found"

        return True, events_checked, "Audit chain verified"

    except Exception as error:
        return False, events_checked, str(error)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python verify_audit.py LOG_FILE RUN_ID")
        sys.exit(1)

    valid, count, message = verify_audit_log(
        sys.argv[1],
        sys.argv[2]
    )

    print("EVENTS CHECKED:", count)
    print("RESULT:", "PASS" if valid else "FAIL")
    print("MESSAGE:", message)
