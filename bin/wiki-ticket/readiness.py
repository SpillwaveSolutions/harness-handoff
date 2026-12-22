"""readiness.py -- is this revision reviewed, is this parent ready to close?

HH-S-019 (FR-019): the evidence and verdicts for the revision a review
request names, each marked current or stale. HH-S-020 (FR-020): every
subtask's state, its verdict and the revision that verdict covers, and
whether its evidence is current. HH-S-028 (FR-028): why a parent may not
close yet.

Read-only. Everything comes from the item's checkpoint history in the folded
log, so a verdict recorded in an earlier checkpoint still counts for the
revision it names, and for no other (C-002, TR-005).
"""
from checkpoint_model import (dict_rows, is_full_revision, is_passing,
                              is_sponsor, latest)
from checkpoint_words import shown_rev


CLOSED = ("done", "cancelled")
# A verdict's result is free text. These accept the work, beside the words
# that count as a pass for a check.
ACCEPTS = ("accept", "accepted", "approve", "approved")
NO_APPROVAL = "no sponsor's approval"


class BadRevision(Exception):
    """The requested revision cannot be looked up. args[0] says why."""


def _norm(sha):
    return str(sha or "").strip().lower()


def accepts(result):
    return is_passing(result) or _norm(result) in ACCEPTS


def _history(item):
    return dict_rows((item or {}).get("checkpoint_history"))


def _sha(rec):
    rev = (rec or {}).get("revision")
    return _norm(rev.get("sha")) if isinstance(rev, dict) else ""


def current_revision(item):
    """The full revision of the latest checkpoint, or an empty string."""
    return _sha(latest(item))


def evidence(item):
    """The newest row of each check at each revision, oldest first."""
    rows = {}
    for rec in _history(item):
        for row in dict_rows(rec.get("evidence")):
            key = ((row.get("check") or "").strip(), _norm(row.get("revision")))
            rows.pop(key, None)
            rows[key] = row
    return list(rows.values())


def verdicts(item):
    """Every verdict on the item, oldest first. An approval is not one.

    `own_work` is true when the reviewer held the work (C-002): at the time
    of the verdict, or at an earlier checkpoint of the revision it covers.
    Who holds the item now does not matter. The holder is on the verdict; a
    log written before that was recorded falls back to the last claim, then
    to the item's owner.
    """
    out, claimed, worked = [], "", {}
    for rec in _history(item):
        claim = rec.get("claim") if isinstance(rec.get("claim"), dict) else {}
        here = _norm(claim.get("holder"))
        # A checkpoint that hands the item on names the new holder, but the
        # one before did the work it records.
        worked.setdefault(_sha(rec), set()).update({here, claimed} - {""})
        claimed = here or claimed
        for row in dict_rows(rec.get("verdicts")):
            if (row.get("kind") or "").strip() != "verdict":
                continue
            held = _norm(row.get("holder")) or claimed or _norm(item.get("owner"))
            by = _norm(row.get("by"))
            own = bool(by) and (
                by == held or by in worked.get(_norm(row.get("revision")), ()))
            out.append(dict(row, own_work=own))
    return out


def recorded_revisions(item):
    """Every revision a checkpoint, a check, or a verdict names."""
    found = {_sha(rec) for rec in _history(item)}
    found |= {_norm(r.get("revision")) for r in evidence(item) + verdicts(item)}
    return found - {""}


def resolve_revision(item, asked):
    """The full revision a request names. A short name of 7 characters or
    more stands for the one recorded revision that starts with it. A name
    nothing recorded matches is kept as typed: there is no evidence for it.
    """
    want = _norm(asked)
    if is_full_revision(want):
        return want
    if len(want) < 7 or set(want) - set("0123456789abcdef"):
        raise BadRevision("give the revision: 7 or more characters of a "
                          "commit id, not %r" % (asked or ""))
    found = sorted(k for k in recorded_revisions(item) if k.startswith(want))
    if len(found) > 1:
        raise BadRevision("%s names more than one revision: %s"
                          % (want, ", ".join(found)))
    return found[0] if found else want


def assess(item, revision=None):
    """The facts about one item at one revision, by default its current one.

    evidence: "current" when a check ran on the revision and none that did
    failed, "failing" when one failed, "stale" when every check ran on
    another revision, "none" when there is no row at all.
    verdict: the last verdict on the revision, else the last verdict. One
    from somebody who did not hold the work goes before the holder's own.
    """
    rev = _norm(revision) or current_revision(item)
    rows = evidence(item)
    mine = [r for r in rows if rev and _norm(r.get("revision")) == rev]
    if mine:
        state = ("current" if all(is_passing(r.get("result")) for r in mine)
                 else "failing")
    else:
        state = "stale" if rows else "none"
    given = verdicts(item)
    covering = [v for v in given if rev and _norm(v.get("revision")) == rev]
    pool = covering or given
    independent = [v for v in pool if not v["own_work"]]
    verdict = (independent or pool or [None])[-1]
    return {
        "revision": rev, "evidence": state, "rows": rows,
        "verdict": verdict, "covers": bool(covering),
        "own_work": bool(verdict and verdict["own_work"]),
    }


def verdict_phrase(facts):
    """'no verdict', or the verdict with the revision it covers."""
    v = facts["verdict"]
    if not v:
        return "no verdict"
    text = "%s by %s at %s" % (
        (v.get("result") or "").strip() or "no result",
        (v.get("by") or "").strip() or "unnamed",
        shown_rev(v.get("revision")) or "an unknown revision")
    if not facts["covers"]:
        text += "; %s not reviewed" % (
            shown_rev(facts["revision"]) or "the current revision")
    if facts["own_work"]:
        text += "; the reviewer held the work, so it is not a review"
    return text


def evidence_phrase(facts):
    rev = shown_rev(facts["revision"])
    if facts["evidence"] == "none":
        return "none"
    if facts["evidence"] == "stale":
        ran = sorted({shown_rev(r.get("revision")) for r in facts["rows"]})
        return "stale (ran at %s, not %s)" % (
            ", ".join(ran), rev or "a known revision")
    if facts["evidence"] == "failing":
        return "failing at %s" % rev
    return "current at %s" % rev


def review_words(item, revision=None):
    """FR-019. What a reviewer reads before a verdict, as lines."""
    asked = resolve_revision(item, revision) if revision is not None else ""
    facts = assess(item, asked)
    rev = facts["revision"]
    lines = ["%s  %s" % (item["id"], item.get("title") or "")]
    if not rev:
        return lines + ["No checkpoint names a revision, so there is nothing "
                        "to review yet."]
    name = shown_rev(rev)
    now = current_revision(item)
    lines.append("Revision under review: %s%s" % (
        rev, "" if asked else " (the latest checkpoint's)"))
    if rev not in recorded_revisions(item):
        lines.append("No checkpoint, check, or verdict names this revision.")
    if now and now != rev:
        lines.append("The latest checkpoint is at another revision: %s" % now)
    if facts["evidence"] in ("none", "stale"):
        lines.append("Evidence: no evidence for %s" % name)
    else:
        lines.append("Evidence:")
    for r in facts["rows"]:
        if _norm(r.get("revision")) != rev:
            mark = "stale"
        else:
            mark = "current" if is_passing(r.get("result")) else "failing"
        lines.append("  %s: %s at %s, %s" % (
            (r.get("check") or "").strip() or "unnamed",
            (r.get("result") or "").strip(), shown_rev(r.get("revision")), mark))
    lines.append("Verdict: %s" % verdict_phrase(facts))
    return lines


def subtasks(items, root):
    """[(depth, item, has children)] under `root`, parents first.

    `seen` guards against a parent cycle, which the fold does not reject.
    """
    kids = {}
    for it in items.values():
        if it.get("parent") and not it.get("_orphan"):
            kids.setdefault(it["parent"], []).append(it)
    out, seen = [], {root}

    def walk(parent, depth):
        for it in sorted(kids.get(parent, []), key=lambda i: i["id"]):
            if it["id"] not in seen:
                seen.add(it["id"])
                out.append((depth, it, bool(kids.get(it["id"]))))
                walk(it["id"], depth + 1)
    walk(root, 0)
    return out


def close_problems(items, root, strict):
    """FR-028. Why the parent `root` may not close, one line per reason,
    each naming its subtask. Empty when nothing is in the way.

    An open subtask, a verdict or evidence for another revision, and a
    failing check or verdict always refuse. `strict`, which is on when the
    repository names its sponsors, also refuses what is missing: a finished
    subtask with no verdict, no evidence, or only its own holder's verdict.
    Without it, a repository that keeps no checkpoints closes parents as
    before. A cancelled subtask needs no evidence.
    """
    out = []
    for _depth, it, has_kids in subtasks(items, root):
        name = "%s  %s: " % (it["id"], it.get("title") or "")
        status = it.get("status") or "unknown"
        if status == "cancelled":
            continue
        if status != "done":
            out.append(name + "open (%s)" % status.replace("_", " "))
            continue
        if has_kids and not _history(it):
            continue
        facts = assess(it)
        verdict = facts["verdict"]
        if verdict and not facts["covers"]:
            out.append(name + "stale, " + verdict_phrase(facts))
        elif verdict and not accepts(verdict.get("result")):
            out.append(name + "not accepted, " + verdict_phrase(facts))
        elif strict and (not verdict or facts["own_work"]):
            out.append(name + verdict_phrase(facts))
        if facts["evidence"] in ("stale", "failing") or (
                strict and facts["evidence"] == "none"):
            out.append(name + "evidence " + evidence_phrase(facts))
    return out


def passed_over(items, parent, sponsors):
    """Why this closed parent should not have closed, or an empty list.

    For a close no guard on this log saw: one the tracker or a worker's log
    made. A sponsor's own approval or force on the close settles it."""
    said = [parent.get(k) for k in ("close_approval", "close_forced")]
    if parent.get("status") != "done" or not subtasks(items, parent["id"]) \
            or any(isinstance(s, dict) and is_sponsor(s.get("by"), sponsors)
                   for s in said):
        return []
    return close_problems(items, parent["id"], bool(sponsors)) + (
        [NO_APPROVAL] if sponsors else [])


def approved_subtasks(items, root):
    """What a sponsor's approval covered: each finished subtask's revision
    and who reviewed it."""
    out = []
    for _depth, it, _has_kids in subtasks(items, root):
        facts = assess(it)
        if it.get("status") == "done" and facts["revision"]:
            out.append({"id": it["id"], "revision": facts["revision"],
                        "verdict_by": (facts["verdict"] or {}).get("by") or ""})
    return out


def close_words(items, parent, sponsors):
    """FR-020. Each subtask before a parent's close, as lines."""
    rows = subtasks(items, parent["id"])
    lines = ["%s  %s" % (parent["id"], parent.get("title") or ""),
             "%d subtask%s" % (len(rows), "" if len(rows) == 1 else "s")]
    for depth, it, has_kids in rows:
        pad = "  " * (depth + 1)
        status = it.get("status") or "unknown"
        lines.append("%s%s  %s" % (pad, it["id"], it.get("title") or ""))
        lines.append("%s  State: %s" % (pad, status.replace("_", " ")))
        if status == "cancelled":
            lines.append("%s  Verdict: not needed (cancelled)" % pad)
            continue
        if has_kids and not _history(it):
            lines.append("%s  Judged by its own subtasks, below" % pad)
            continue
        facts = assess(it)
        lines.append("%s  Verdict: %s" % (pad, verdict_phrase(facts)))
        lines.append("%s  Evidence: %s" % (pad, evidence_phrase(facts)))
    if not rows:
        return lines
    problems = close_problems(items, parent["id"], bool(sponsors))
    if (parent.get("status") or "") in CLOSED:
        lines.append("Close: already closed (%s)%s" % (
            parent["status"], approval_phrase(parent)))
        lines += ["  passed over: " + p
                  for p in passed_over(items, parent, sponsors)]
    elif problems:
        lines.append("Close: refused")
        lines += ["  " + p for p in problems]
    elif sponsors:
        lines.append("Close: ready, waits for the sponsor's approval (%s)"
                     % ", ".join(sponsors))
    else:
        lines.append("Close: ready")
    return lines


def approval_phrase(parent):
    """Who approved the close and when, or who forced it, or nothing."""
    ok, forced = parent.get("close_approval"), parent.get("close_forced")
    if isinstance(ok, dict):
        return ", approved by the sponsor %s at %s" % (ok.get("by"), ok.get("at"))
    if isinstance(forced, dict):
        via = ", recorded by %s" % forced["via"] if forced.get("via") else ""
        return ", forced by %s at %s%s" % (
            forced.get("by"), forced.get("at"), via)
    return ""
