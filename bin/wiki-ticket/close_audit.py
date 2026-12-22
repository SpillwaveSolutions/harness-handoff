#!/usr/bin/env python3
"""
close_audit.py -- does each close cite evidence for the revision it covers?

Objective O-004 and the Release 2 exit: 100% of at least 20 closures cite
current evidence.

`worklog` judges a close when it happens and writes the result on the item,
under `close_results`. Evidence added later cannot repair it, a reopen cannot
hide it, and compaction keeps it. The audit reads those results and writes
nothing. It works out one thing itself: whether a subtask changed under a
parent that is still closed. A write that reopens such a parent, or closes it
again, records that first, because the parent then forgets what it covered.

A result is a small object, because it shares one 4096-byte event:
  ev       the close event. Its time is the time of the close.
  kind     "task", "parent", or "none" for a task with no acceptance criteria
  rev      the revision a task's close covered
  by       the sponsor who approved a parent's close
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
from fold import FoldResult, fold, position, read_lines  # noqa: E402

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
            out["by"] = approval["by"]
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


def _results(item):
    return [r for r in item.get("close_results") or [] if isinstance(r, dict)]


def _standing(item):
    """The results of the close the item is under now. Two branches that
    each closed it leave two."""
    if item.get("status") != "done":
        return []
    return [r for r in _results(item) if "of" not in r and not r.get("undone")]


def _changed(items, item, sponsors):
    """What changed under a closed parent, or an empty list."""
    over = readiness.passed_over(items, item, sponsors)
    return over if readiness.CHANGED in over else []


def note(items, item, event, sponsors):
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
        over = [_clip(t) for t in _changed(items, item, sponsors)[:2]]
        new = [{"of": r["ev"], "against": over}
               for r in _standing(item) if over]
    if new:
        event.setdefault("add", {})["close_results"] = new
    return event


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


def _at(ev):
    return ulid.timestamp_ms(ev)


def closes(items, sponsors):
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
                why += _changed(items, item, sponsors)
            by = result.get("by")
            if by and not readiness.is_sponsor(by, sponsors):
                why.append("approved by %s, who is not a sponsor" % by)
            out.append((item, result, why))
    return sorted(out, key=lambda c: c[1]["ev"])


def audit(found, since=0, first=None):
    """(counted, left_out): the closes since the start, up to the one that
    makes `first` different tickets. Closing one ticket twice is two closes
    to judge, and one toward the target."""
    counted, left_out, tickets = [], [], set()
    for close in found:
        item, result, _why = close
        if _at(result["ev"]) < since:
            continue
        if first and len(tickets) == first:
            break
        if result.get("kind") == "none":
            left_out.append((item, "no acceptance criteria"))
            continue
        counted.append(close)
        tickets.add(item["id"])
    return counted, left_out


def unrecorded(items, events, since=0):
    """The done items whose close has no result: closed before 0.25.3, or by
    a tool that is not this one. The log may not say when, so the start is
    compared with the item's last event, and the target is not."""
    last = {}
    for event in events:
        if event["op"] != "compact":
            last[event["item"]] = max(last.get(event["item"], ""),
                                      position(event)[0])
    return [(item, "its close recorded no result")
            for iid, item in sorted(items.items())
            if item.get("status") == "done" and not _standing(item)
            and _at(last[iid]) >= since]


def _name(item):
    return "%s  %s" % (item["id"], item.get("title") or "")


PASSED, FAILED, BAD_INPUT, NOT_FINISHED = 0, 1, 2, 3


def words(counted, left_out, target, errors=()):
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
    if errors:
        lines.append("Could not read:")
        lines += ["  " + e for e in errors]
    failed = sum(1 for _i, _r, why in counted if why)
    more = target - tickets
    if failed:
        return lines + ["Result: failed, %d of %d closes lack current evidence"
                        % (failed, len(counted))], FAILED
    if errors:
        return lines + ["Result: no result, part of the log cannot be read"], \
            BAD_INPUT
    if more > 0:
        return lines + ["Result: not finished, %d more ticket%s needed" % (
            more, "" if more == 1 else "s")], NOT_FINISHED
    return lines + ["Result: passed, every close cites current evidence"], PASSED


def run(paths, sponsors, since=None, target=20):
    """(lines, exit code)."""
    start = start_ms(since) if since else 0
    folded = fold(paths)
    counted, left_out = audit(closes(folded.items, sponsors), start, target)
    left_out += unrecorded(folded.items, read_lines(paths, FoldResult()), start)
    return words(counted, left_out, target, folded.errors)
