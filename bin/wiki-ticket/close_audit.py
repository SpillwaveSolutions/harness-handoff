#!/usr/bin/env python3
"""
close_audit.py -- does each close cite evidence for the revision it covers?

Objective O-004 and the Release 2 exit: 100% of at least 20 closures cite
current evidence. This reads the log and writes nothing.

Every close as done is judged on the item as that close saw it, so a later
checkpoint does not repair it and a reopen does not hide it. It counts when
the item has acceptance criteria or is a parent. The rest are named with the
reason they are left out, so an item that skipped its criteria is seen. A
forced close always fails: an override is recorded, but it is not evidence.
"""
import calendar
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import readiness  # noqa: E402
import ulid  # noqa: E402
from fold import (FoldResult, fold_events, ordered_events,  # noqa: E402
                  position)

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


class Close:
    """One close of one item: when, and the item as it was then."""

    def __init__(self, item, at, stands):
        self.item, self.at, self.stands = item, at, stands


def _status(event):
    """The status an event writes, or None. A close with none means done."""
    status = (event.get("set") or {}).get("status")
    if event.get("op") == "close":
        return status or "done"
    return "todo" if event.get("op") == "reopen" else status


def _closes_of(events):
    """[(index of the event that closed the item, whether that close still
    stands)] over one item's events in fold order. Closing a closed item
    again replaces its close."""
    out, at = [], None
    for n, event in enumerate(events):
        status = _status(event)
        if status == "done":
            # A snapshot of a closed item carries its close; a later event
            # that says done again is the one that counts.
            at = n
        elif status is not None:
            if at is not None:
                out.append((at, False))
            at = None
    return out + ([(at, True)] if at is not None else [])


def closes(paths):
    """(every close as done, oldest first; the items now; the done items with
    no close in the log).

    Compaction folds a close into a snapshot. It is then dated by the last
    event the snapshot folded, or by the snapshot when it names none, and the
    item is as it was at that event."""
    result = FoldResult()
    events = {}
    for event in ordered_events(paths, result):
        events.setdefault(event["item"], []).append(event)
    items = fold_events(e for rows in events.values() for e in rows).items
    out, unknown = [], []
    for iid, rows in events.items():
        found = _closes_of(rows)
        for index, last in found:
            then = fold_events(rows[:index + 1]).items[iid]
            if then.get("status") == "done":
                stands = last and items[iid].get("status") == "done"
                out.append(Close(then, ulid.timestamp_ms(
                    position(rows[index])[0]), stands))
        if not found and items[iid].get("status") == "done":
            unknown.append(items[iid])
    return sorted(out, key=lambda c: (c.at, c.item["id"])), items, unknown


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


def _parent_reasons(items, close, sponsors):
    record = close.item.get("close_approval")
    if not isinstance(record, dict):
        return ["no sponsor's approval"]
    if not readiness.is_sponsor(record.get("by"), sponsors):
        return ["approved by %s, who is not a sponsor" % record.get("by")]
    # What changed later matters only while the close stands.
    return readiness.passed_over(items, items[close.item["id"]], sponsors) \
        if close.stands else []


def _is_parent(items, item):
    return bool(item.get("close_approval")
                or readiness.subtasks(items, item["id"]))


def audit(found, items, sponsors, since=0, first=None):
    """(counted, left_out), oldest close first, up to the `first` counted
    close. counted: [(close, [why it fails])]. left_out: [(item, why)]."""
    counted, left_out = [], []
    for close in found:
        if close.at < since:
            continue
        if first and len(counted) == first:
            break
        item = close.item
        if _is_parent(items, item):
            why = _parent_reasons(items, close, sponsors)
        elif str(item.get("acceptance_criteria") or "").strip():
            why = _task_reasons(item)
        else:
            left_out.append((item, "no acceptance criteria"))
            continue
        counted.append((close, _forced(item) + why))
    return counted, left_out


def _name(item):
    return "%s  %s" % (item["id"], item.get("title") or "")


def _basis(item):
    """What a passing close rests on."""
    approval = item.get("close_approval")
    if isinstance(approval, dict):
        return "approved by the sponsor %s at %s" % (
            approval.get("by"), approval.get("at"))
    return readiness.verdict_phrase(readiness.assess(item))


def words(counted, left_out, target):
    """The report, as plain lines that read top to bottom."""
    lines = ["Audit of closes: %d counted, target %d" % (len(counted), target)]
    for close, why in counted:
        item = close.item
        lines.append("%s: %s" % ("fail" if why else "pass", _name(item)))
        closed = "  closed " + time.strftime("%Y-%m-%d",
                                             time.gmtime(close.at / 1000))
        if not item.get("close_approval"):
            closed += ", revision " + (
                readiness.current_revision(item) or "none recorded")
        lines.append(closed + ("" if close.stands else ", reopened later"))
        lines += ["  " + w for w in why or [_basis(item)]]
    if left_out:
        lines.append("Not counted:")
        lines += ["  %s: %s" % (_name(item), why) for item, why in left_out]
    failed = sum(1 for _c, why in counted if why)
    more = target - len(counted)
    if failed:
        result = "failed, %d of %d closes lack current evidence" % (
            failed, len(counted))
    elif more > 0:
        result = "not finished, %d more close%s needed" % (
            more, "" if more == 1 else "s")
    else:
        result = "passed, every close cites current evidence"
    return lines + ["Result: " + result]


PASSED, FAILED, BAD_INPUT, NOT_FINISHED = 0, 1, 2, 3


def run(paths, sponsors, since=None, target=20):
    """(lines, exit code)."""
    start = start_ms(since) if since else 0
    found, items, unknown = closes(paths)
    counted, left_out = audit(found, items, sponsors, start, target)
    left_out += [(item, "no close recorded") for item in unknown]
    code = FAILED if any(why for _c, why in counted) else \
        NOT_FINISHED if len(counted) < target else PASSED
    return words(counted, left_out, target), code
