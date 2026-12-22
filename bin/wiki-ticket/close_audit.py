#!/usr/bin/env python3
"""
close_audit.py -- does each close cite evidence for the revision it covers?

Objective O-004 and the Release 2 exit: 100% of at least 20 closures cite
current evidence.

`worklog` judges a close when it happens and writes the result on the item,
under `close_results`. Evidence added later cannot repair it, a reopen cannot
hide it, and compaction keeps it. The audit reads those results and writes
nothing. It works out one thing itself: whether a subtask changed under a
parent that is still closed. Each approval is compared with the subtasks it
covered, so one branch's approval does not settle another's. A write that
reopens such a parent, or closes it again, records the change first.

A result is a small object, because it shares one 4096-byte event:
  ev       the close event. Its time is the time of the close.
  kind     "task", "parent", or "none" for a task with no acceptance criteria.
           "unrecorded" is the fold's word for a close that wrote no result.
  rev      the revision a task's close covered
  digest   the subtasks a parent's approval covered (readiness.subtask_digest)
  why      what the close rests on, when nothing is against it
  against  why it fails, or an empty list
  undone   the item was reopened later. The fold sets it.
A later change is {"of": <that close's ev>, "against": [...]}.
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
from fold import UNRECORDED, fold  # noqa: E402

ULID_RE = re.compile(r"^[0-7][0-9A-HJKMNP-TV-Z]{25}$")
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


TEXT_BYTES = 150


def _clip(text):
    """The start of the text that fits in TEXT_BYTES of JSON."""
    if len(json.dumps(text)) <= TEXT_BYTES:
        return text
    while len(json.dumps(text + "...")) > TEXT_BYTES:
        text = text[:-1]
    return text + "..."


def _task_against(facts):
    """The plan's line: every check passed on this revision, and somebody who
    did not do the work accepted it."""
    verdict = facts["verdict"]
    out = []
    if facts["evidence"] != "current":
        out.append("evidence " + readiness.evidence_phrase(facts))
    if not verdict or not facts["covers"] or facts["own_work"] \
            or verdict["no_holder"] \
            or not readiness.accepts(verdict.get("result")):
        out.append(readiness.verdict_phrase(facts))
    return out


def judge(items, item, event):
    """The result of the close `event` makes of `item`, as it was before."""
    sets = event.get("set") or {}
    out = {"ev": event["ev"], "kind": "none", "against": []}
    if readiness.subtasks(items, item["id"]):
        approval = sets.get("close_approval")
        out["kind"] = "parent"
        if approval:
            out["digest"] = approval["digest"]
            out["why"] = _clip("approved by the sponsor %s at %s" % (
                approval["by"], approval["at"]))
        else:
            out["against"].append(readiness.NO_APPROVAL)
    elif str(item.get("acceptance_criteria") or "").strip():
        facts = readiness.assess(item)
        out.update(kind="task", rev=facts["revision"],
                   against=[_clip(t) for t in _task_against(facts)])
        if not out["against"]:
            out["why"] = _clip(readiness.verdict_phrase(facts))
    forced = sets.get("close_forced")
    if forced:
        out["against"].insert(0, _clip("forced by %s" % forced["by"]))
    return out


def _readable(result):
    return isinstance(result, dict) and bool(
        ULID_RE.match(str(result.get("of") or result.get("ev"))))


def _results(item):
    return [r for r in item.get("close_results") or [] if _readable(r)]


def _standing(item):
    """The results of the close the item is under now. Two branches that
    each closed it leave two."""
    if item.get("status") != "done":
        return []
    return [r for r in _results(item) if "of" not in r and not r.get("undone")]


def _changed(items, item, result):
    """What changed under a closed parent since the approval this result
    records, or an empty list. An approval needs a sponsor, so it was always
    made under the strict rules."""
    if not result.get("digest") or result["digest"] == \
            readiness.subtask_digest(items, item["id"], True):
        return []
    return [readiness.CHANGED] + readiness.close_problems(
        items, item["id"], True)


def note(items, item, event):
    """Add to `event` what the audit must know, before it is appended: the
    result of a close as done, or what changed under a parent that this event
    reopens or closes again. An item that is already done keeps its result:
    closing it twice is one close. Returns the event."""
    status = (event.get("set") or {}).get("status")
    if event["op"] == "reopen":
        status = "todo"
    if status is None:
        return event
    new = []
    if item.get("status") != "done":
        if status == "done":
            new = [judge(items, item, event)]
    else:
        for result in _standing(item):
            over = _changed(items, item, result)[:2]
            if over:
                new.append({"of": result["ev"],
                            "against": [_clip(t) for t in over]})
    if new:
        event.setdefault("add", {})["close_results"] = new
    return event


def _at(ev):
    return ulid.timestamp_ms(ev)


def closes(items):
    """[(item, result, why it fails)] for every recorded close, oldest
    first."""
    out = []
    for item in items.values():
        found = _results(item)
        standing = _standing(item)
        for result in found:
            if "of" in result:
                continue
            why = list(result.get("against") or [])
            for later in found:
                if later.get("of") == result["ev"]:
                    why += later.get("against") or []
            if result in standing and not why:
                why += _changed(items, item, result)
            out.append((item, result, why))
    return sorted(out, key=lambda c: c[1]["ev"])


def audit(found, since=0, first=None):
    """(counted, left_out, unrecorded): the closes since the start of the first `first`
    tickets to close. Closing one ticket twice is two closes to judge, and
    one toward the target: a later close of a counted ticket still counts."""
    counted, left_out, unrecorded, tickets = [], [], [], set()
    for close in found:
        item, result, _why = close
        if _at(result["ev"]) < since:
            continue
        if first and len(tickets) == first and item["id"] not in tickets:
            continue
        if result.get("kind") == UNRECORDED:
            unrecorded.append(item)
            continue
        if result.get("kind") == "none":
            left_out.append((item, "; ".join(
                ["no acceptance criteria"] + (result.get("against") or []))))
            continue
        counted.append(close)
        tickets.add(item["id"])
    return counted, left_out, unrecorded


def _name(item):
    return "%s  %s" % (item["id"], item.get("title") or "")


PASSED, FAILED, BAD_INPUT, NOT_FINISHED = 0, 1, 2, 3


def words(counted, left_out, unrecorded, target, errors=()):
    """(the report as plain lines that read top to bottom, the exit code)."""
    tickets = len({item["id"] for item, _r, _w in counted})
    lines = ["Audit of closes: %d counted on %d ticket%s, target %d tickets" % (
        len(counted), tickets, "" if tickets == 1 else "s", target)]
    for item, result, why in counted:
        lines.append("%s: %s" % ("fail" if why else "pass", _name(item)))
        closed = "  closed " + time.strftime(
            "%Y-%m-%d", time.gmtime(_at(result["ev"]) / 1000))
        if result.get("kind") == "task":
            closed += ", revision " + (result.get("rev") or "none recorded")
        lines.append(closed + (", reopened later" if result.get("undone")
                               else ""))
        lines += ["  " + w for w in why or [result.get("why") or ""]]
    if left_out:
        lines.append("Not counted:")
        lines += ["  %s: %s" % (_name(item), why) for item, why in left_out]
    if unrecorded:
        lines.append("Closed with no result to judge:")
        lines += ["  " + _name(item) for item in unrecorded]
    if errors:
        lines.append("Could not read:")
        lines += ["  " + e for e in errors]
    failed = sum(1 for _i, _r, why in counted if why)
    more = target - tickets
    if failed:  # before `errors`: what cannot be read does not undo a failure
        return lines + ["Result: failed, %d of %d closes failed"
                        % (failed, len(counted))], FAILED
    if errors:
        return lines + ["Result: no result, part of the log cannot be read"], \
            BAD_INPUT
    if unrecorded:
        return lines + ["Result: not finished, %d close%s recorded no result. "
                        "Start the audit after the last of them" % (
                            len(unrecorded), "" if len(unrecorded) == 1
                            else "s")], NOT_FINISHED
    if more > 0:
        return lines + ["Result: not finished, %d more ticket%s needed" % (
            more, "" if more == 1 else "s")], NOT_FINISHED
    return lines + ["Result: passed, every close cites current evidence"], PASSED


def run(paths, since=None, target=20):
    """(lines, exit code)."""
    start = start_ms(since) if since else 0
    folded = fold(paths)
    bad = ["%s: close result %r" % (_name(item), result)
           for item in folded.items.values()
           for result in item.get("close_results") or []
           if not _readable(result)]
    return words(*audit(closes(folded.items), start, target), target,
                 errors=folded.errors + bad)
