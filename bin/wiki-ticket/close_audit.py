#!/usr/bin/env python3
"""
close_audit.py -- does each close cite evidence for the revision it covers?

Objective O-004 and the Release 2 exit: 100% of at least 20 closures cite
current evidence. This reads the log and writes nothing.

An item counts when it closed as done and either has acceptance criteria or is
a parent. The rest are named with the reason they are left out, so an item
that skipped its criteria is seen. A forced close always fails: an override is
recorded, but it is not evidence.
"""
import calendar
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import readiness  # noqa: E402
import ulid  # noqa: E402
from fold import fold  # noqa: E402

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}:\d{2}Z)?$")


class BadDate(Exception):
    """The start of the audit is not a date. args[0] says why."""


def start_ms(text):
    if not DATE_RE.match(text or ""):
        raise BadDate("give the start as YYYY-MM-DD or YYYY-MM-DDTHH:MM:SSZ, "
                      "not %r" % (text or ""))
    whole = text if "T" in text else text + "T00:00:00Z"
    try:
        return calendar.timegm(
            time.strptime(whole, "%Y-%m-%dT%H:%M:%SZ")) * 1000
    except ValueError:
        raise BadDate("%s is not a real date" % text) from None


def close_times(paths):
    """{item: when it last closed, in ms}. Compaction folds a close into a
    snapshot, whose `through` is the item's last event: its close, or a
    ticket link that sync wrote just after it."""
    closes, folded = {}, {}
    for path in paths:
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    e = json.loads(line)
                    kind = {"close": closes, "snapshot": folded}.get(e.get("op"))
                    stamp = e.get("through") if kind is folded else e.get("ev")
                    if kind is not None and stamp:
                        at = ulid.timestamp_ms(stamp)
                        kind[e["item"]] = max(at, kind.get(e["item"], 0))
                except (ValueError, KeyError, AttributeError, TypeError):
                    continue  # the fold reports a line it cannot read
    return {**folded, **closes}


def _forced(item):
    record = item.get("close_forced")
    if not isinstance(record, dict):
        return []
    return ["forced by %s" % (record.get("by") or "somebody unnamed")]


def _task_reasons(item):
    facts = readiness.assess(item)
    verdict = facts["verdict"]
    out = []
    if facts["evidence"] != "current":
        out.append("evidence " + readiness.evidence_phrase(facts))
    if not verdict or not facts["covers"] or facts["own_work"] \
            or not readiness.accepts(verdict.get("result")):
        out.append(readiness.verdict_phrase(facts))
    return out


def _parent_reasons(items, item, sponsors):
    record = item.get("close_approval")
    if not isinstance(record, dict):
        return ["no sponsor's approval"]
    if not readiness.is_sponsor(record.get("by"), sponsors):
        return ["approved by %s, who is not a sponsor" % record.get("by")]
    return readiness.passed_over(items, item, sponsors)


def audit(items, times, sponsors, since=0, first=None):
    """(counted, left out), oldest close first. counted: [(item, [why it
    fails])], left out: [(item, why)]."""
    counted, out = [], []
    done = [i for i in items.values() if i.get("status") == "done"
            and times.get(i["id"], 0) >= since]
    for item in sorted(done, key=lambda i: (times.get(i["id"], 0), i["id"])):
        if first and len(counted) == first:
            break
        if readiness.subtasks(items, item["id"]):
            why = _parent_reasons(items, item, sponsors)
        elif str(item.get("acceptance_criteria") or "").strip():
            why = _task_reasons(item)
        else:
            out.append((item, "no acceptance criteria"))
            continue
        counted.append((item, _forced(item) + why))
    return counted, out


def words(counted, out, times, target):
    """The report, as plain lines that read top to bottom."""
    def name(item):
        return "%s  %s" % (item["id"], item.get("title") or "")

    def when(item):
        return time.strftime("%Y-%m-%d", time.gmtime(times[item["id"]] / 1000))
    lines = ["Audit of closes: %d counted, target %d" % (len(counted), target)]
    for item, why in counted:
        facts = readiness.assess(item)
        lines.append("%s: %s" % ("fail" if why else "pass", name(item)))
        lines.append("  closed %s, revision %s" % (
            when(item), facts["revision"] or "none recorded"))
        lines += ["  " + w for w in why]
        if not why and (facts["verdict"] or {}).get("by"):
            lines.append("  " + readiness.verdict_phrase(facts))
    if out:
        lines.append("Not counted:")
        lines += ["  %s: %s" % (name(item), why) for item, why in out]
    failed = sum(1 for _i, why in counted if why)
    if failed:
        result = "failed, %d of %d closes lack current evidence" % (
            failed, len(counted))
    elif len(counted) < target:
        result = "not finished, %d more close%s needed" % (
            target - len(counted), "" if target - len(counted) == 1 else "s")
    else:
        result = "passed, every close cites current evidence"
    return lines + ["Result: " + result]


def run(paths, sponsors, since=None, target=20):
    """(lines, exit code). 0 passed, 1 failed, 2 not finished."""
    start = start_ms(since) if since else 0
    times = close_times(paths)
    counted, out = audit(fold(paths).items, times, sponsors, start, target)
    lines = words(counted, out, times, target)
    code = 1 if any(why for _i, why in counted) else \
        2 if len(counted) < target else 0
    return lines, code
