"""Summarize a half-open shift [start, end) using periodic machine heartbeats."""
import argparse
import csv
from datetime import datetime, timedelta, timezone


def timestamp(value):
    result = datetime.fromisoformat(value)
    if result.tzinfo is None:
        raise ValueError("Each timestamp must include a UTC offset")
    return result.astimezone(timezone.utc)


def summarize(samples, start, end, ttl_seconds):
    """Samples must be strictly ordered. Each expires after ttl_seconds."""
    if end <= start or ttl_seconds <= 0:
        raise ValueError("Expected a positive shift duration and timeout")
    totals = {"RUN": 0.0, "STOP": 0.0}
    previous = None
    for sample in samples:
        at = timestamp(sample["at"])
        state = sample["state"]
        if state not in ("RUN", "STOP", "UNKNOWN"):
            raise ValueError("Unexpected state")
        if previous is not None:
            if at <= previous:
                raise ValueError("Timestamps must be strictly increasing")
            if last_state in totals:
                until = min(end, at, previous + timedelta(seconds=ttl_seconds))
                totals[last_state] += max(0.0, (until - max(previous, start)).total_seconds())
        previous, last_state = at, state
    if previous is not None and last_state in totals:
        until = min(end, previous + timedelta(seconds=ttl_seconds))
        totals[last_state] += max(0.0, (until - max(previous, start)).total_seconds())
    totals["UNKNOWN"] = max(0.0, (end - start).total_seconds() - sum(totals.values()))
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--start", type=timestamp, required=True)
    parser.add_argument("--end", type=timestamp, required=True)
    parser.add_argument("--timeout", type=int, required=True, help="seconds")
    args = parser.parse_args()
    with open(args.csv, encoding="utf-8-sig", newline="") as stream:
        totals = summarize(csv.DictReader(stream), args.start, args.end, args.timeout)
    for name, seconds in totals.items():
        print(f"{name:8} {seconds:9.2f} s")
