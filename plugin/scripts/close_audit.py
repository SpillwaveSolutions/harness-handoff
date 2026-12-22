#!/usr/bin/env python3
"""
close_audit.py -- does each close cite evidence for the revision it covers?

Objective O-004 and the Release 2 exit: 100% of at least 20 closures cite
current evidence.

`worklog` judges a close when it happens and writes the result on the item,
under `close_results`. Evidence added later cannot repair it, a reopen cannot
hide it, and compaction keeps it. The audit reads those results and writes
nothing. It works out one thing itself: whether each approval of a parent still
covers the subtasks as they are now. The log cannot always show whether a
change came before or after a reopen, because branches merge and compaction
drops events, so any difference fails that close, also after a reopen.

A result is a small object, because it shares one 4096-byte event:
  ev       the close event. Its time is the time of the close.
  kind     "task", "parent", or "none" for a task with no acceptance criteria.
           "unrecorded" is the fold's word for a close that wrote no result.
  rev      the revision a task's close covered
  digest   the subtasks a parent's approval covered (readiness.subtask_digest)
  why      what the close rests on, when nothing is against it
  against  why it fails, or an empty list
  undone   the item was reopened or canceled later. The fold sets it.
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


def _texts(value):
    return isinstance(value, list) and all(isinstance(t, str) for t in value)


def _readable(result):
    """False for a result that `judge` and the fold cannot have written. A
    missing field must not read as nothing against the close."""
    if not isinstance(result, dict) or not all(
            isinstance(result.get(name, ""), str)
            for name in ("ev", "kind", "rev", "digest", "why")):
        return False
    if not ULID_RE.match(result.get("ev", "")):
        return False
    kind = result.get("kind")
    if kind == UNRECORDED:
        return _texts(result.get("against", []))
    if kind not in ("task", "parent", "none") or not _texts(
            result.get("against")):
        return False
    need = {"task": "rev", "parent": "digest"}.get(kind)
    return bool(result["against"] or not need
                or (result.get(need) and result.get("why")))


def _results(item):
    return [r for r in item.get("close_results") or [] if _readable(r)]


def _changed(items, item, result):
    """What differs now from the subtasks a parent's approval covered, or an
    empty list. An approval needs a sponsor, so it was always made under the
    strict rules."""
    if not result.get("digest") or result["digest"] == \
            readiness.subtask_digest(items, item["id"], True):
        return []
    return [readiness.CHANGED + ". Start a new audit after the parent is "
            "closed again"] + readiness.close_problems(
        items, item["id"], True)


def note(items, item, event):
    """Add to `event`, before it is appended, the result of a close as done.
    An item that is already done keeps its result: closing it twice is one
    close, and `again` says so to the fold. Returns the event."""
    if (event.get("set") or {}).get("status") == "done":
        if item.get("status") == "done":
            event["again"] = True
        else:
            event.setdefault("add", {})["close_results"] = [
                judge(items, item, event)]
    return event


def _at(ev):
    return ulid.timestamp_ms(ev)


def closes(items):
    """[(item, result, why it fails)] for every recorded close, oldest
    first."""
    out = []
    for item in items.values():
        for result in _results(item):
            why = list(result.get("against") or [])
            out.append((item, result, why + _changed(items, item, result)))
    return sorted(out, key=lambda c: c[1]["ev"])


def audit(found, since=0, first=None):
    """(counted, left_out, unrecorded, later): the closes since the start of
    the first `first` tickets to close. Closing one ticket twice is two closes
    to judge, and one toward the target: a later close of a counted ticket
    still counts. `later` is how many closes of other tickets came after those.

    An older version's snapshot has the date of the last event it folded, and
    the close it may hide came at any time before. It is never `later`."""
    counted, left_out, unrecorded, tickets, later = [], [], [], set(), 0
    for close in found:
        item, result, why = close
        if _at(result["ev"]) < since:
            continue
        if first and len(tickets) == first and item["id"] not in tickets \
                and not result.get("snapshot"):
            later += 1
            continue
        if result["kind"] == UNRECORDED:
            unrecorded.append((item, result))
            continue
        if result["kind"] == "none" and not why:
            left_out.append((item, "no acceptance criteria"))
            continue
        counted.append(close)
        tickets.add(item["id"])
    return counted, left_out, unrecorded, later


def _day(result):
    return time.strftime("%Y-%m-%d", time.gmtime(_at(result["ev"]) / 1000))


def _after(result):
    """The first whole second after a result, as `--since` takes it."""
    return time.strftime("%Y-%m-%dT%H:%M:%SZ",
                         time.gmtime(_at(result["ev"]) // 1000 + 1))


def _name(item):
    return "%s  %s" % (item["id"], item.get("title") or "")


PASSED, FAILED, BAD_INPUT, NOT_FINISHED = 0, 1, 2, 3


def words(counted, left_out, unrecorded, later, target, errors=()):
    """(the report as plain lines that read top to bottom, the exit code)."""
    tickets = len({item["id"] for item, _r, _w in counted})
    lines = ["Audit of closes: %d counted on %d ticket%s, target %d tickets" % (
        len(counted), tickets, "" if tickets == 1 else "s", target)]
    for item, result, why in counted:
        lines.append("%s: %s" % ("fail" if why else "pass", _name(item)))
        closed = "  closed " + _day(result)
        if result["kind"] == "task":
            closed += ", revision " + (result.get("rev") or "none recorded")
        lines.append(closed + (", no longer done" if result.get("undone")
                               else ""))
        lines += ["  " + w for w in why or [result.get("why") or ""]]
    if left_out:
        lines.append("Not counted:")
        lines += ["  %s: %s" % (_name(item), why) for item, why in left_out]
    if unrecorded:
        lines.append("No result to judge:")
        lines += ["  %s: %s %s" % (
            _name(item), "an older version compacted it, which can hide a "
            "close. Its last event then was on" if result.get("snapshot")
            else "closed", _day(result)) for item, result in unrecorded]
    if later:
        lines.append("Not judged: %d later close%s, past the target" % (
            later, "" if later == 1 else "s"))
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
        return lines + ["Result: not finished, %d without a result. Start the "
                        "audit after the last of them: --since %s" % (
                            len(unrecorded), _after(unrecorded[-1][1]))], NOT_FINISHED
    if more > 0:
        return lines + ["Result: not finished, %d more ticket%s needed" % (
            more, "" if more == 1 else "s")], NOT_FINISHED
    return lines + ["Result: passed, every counted close rests on current "
                    "evidence or a sponsor's approval"], PASSED


def run(paths, since=None, target=20):
    """(lines, exit code)."""
    start = 0 if since is None else start_ms(since)
    folded = fold(paths)
    bad = ["%s: close result %r" % (_name(item), result)
           for item in folded.items.values()
           for result in item.get("close_results") or []
           if not _readable(result)]
    return words(*audit(closes(folded.items), start, target), target,
                 errors=folded.errors + bad)
