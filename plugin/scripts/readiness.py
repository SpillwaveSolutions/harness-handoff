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
from fold import CLOSED_STATUSES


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


def _holders(item):
    """For each checkpoint, oldest first: (held, guessed, next holder).

    `held` is the set of who held the item up to that checkpoint, as it
    recorded. Its claim adds the recorder who claimed the item for
    themselves; a claim for anybody else names the next holder.

    A checkpoint from before `held_by` was recorded leaves the holder to be
    worked out. `guessed` is then the last claim, else the recorder who
    handed the item on, else the item's owner. It is not a recorded fact.
    """
    out, last_claim = [], ""
    for rec in _history(item):
        claim = rec.get("claim") if isinstance(rec.get("claim"), dict) else {}
        claimed_by = _norm(claim.get("holder"))
        recorder = _norm(rec.get("recorded_by"))
        held = {claimed_by} if claimed_by == recorder else set()
        guessed = ""
        if "held_by" in rec:
            held.add(_norm(rec["held_by"]))
        elif not claimed_by:
            guessed = last_claim or _norm(item.get("owner"))
        elif claimed_by != recorder:
            guessed = last_claim or recorder
        out.append((held - {""}, guessed, claimed_by))
        last_claim = claimed_by or last_claim
    return out


def _judged(row, known, guessed):
    """The verdict row with who did the work: `known` and `guessed` holders
    of the revision it covers, or of the item when it was recorded."""
    by, typed = _norm(row.get("by")), _norm(row.get("recorded_by"))
    own = by in known | guessed
    relayed = not own and typed in known | guessed
    decisive = by if own else typed
    return dict(row, own_work=own,
                relayed_by=row["recorded_by"].strip() if relayed else "",
                inferred=(own or relayed) and decisive not in known)


def verdicts(item):
    """Every verdict on the item, oldest first. An approval is not one.

    `own_work` is true when the reviewer held the work (C-002): up to the
    verdict's checkpoint, or at an earlier checkpoint of the revision it
    covers. Who holds the item later does not matter, and neither does a
    claim the same checkpoint hands to the reviewer.
    `relayed_by` names a holder who typed in somebody else's verdict. Only
    the holder may record a next action, so this is the usual way a review
    arrives; it counts, and every reader is told.
    `inferred` is true when either rests on a guessed holder.
    """
    out, worked, maybe = [], {}, {}
    for rec, (held, guessed, claimed_by) in zip(_history(item), _holders(item)):
        sha = _sha(rec)
        worked.setdefault(sha, set()).update(held)
        maybe.setdefault(sha, set()).update({guessed} - {""})
        for row in dict_rows(rec.get("verdicts")):
            if (row.get("kind") or "").strip() == "verdict":
                covered = _norm(row.get("revision"))
                out.append(_judged(
                    row, held | worked.get(covered, set()),
                    ({guessed} - {""}) | maybe.get(covered, set())))
        # The next holder may work on this revision from here on.
        worked[sha].update({claimed_by} - {""})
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
    known = recorded_revisions(item)
    # 40 characters may also be the start of a recorded 64-character id.
    if is_full_revision(want) and (len(want) > 40 or want in known):
        return want
    if len(want) < 7 or set(want) - set("0123456789abcdef"):
        raise BadRevision("give the revision: 7 or more characters of a "
                          "commit id, not %r" % (asked or ""))
    found = sorted(k for k in known if k.startswith(want))
    if len(found) > 1:
        raise BadRevision("%s names more than one revision: %s"
                          % (want, ", ".join(found)))
    if not found and len(want) > 40:
        raise BadRevision("%s is not a full commit id (40 or 64 characters), "
                          "and no recorded revision starts with it" % want)
    return found[0] if found else want


def _short(facts, sha):
    """The short name of a revision, long enough that no other revision of
    the item has the same one."""
    full = _norm(sha)
    name = shown_rev(full)
    others = [k for k in facts["known"] if k != full]
    while len(name) < len(full) and any(
            k.startswith(name) for k in others):
        name = full[:len(name) + 4]
    return name


def assess(item, revision=None):
    """The facts about one item at one revision, by default its current one.

    evidence: "current" when every check ran on the revision and passed,
    "partial" when some did and passed and others never ran on it, "failing" when one failed, "stale" when every check ran on
    another revision, "none" when there is no row at all.
    old_only: the newest row of each check that never ran on the revision.
    verdict: the last verdict on the revision, else the last verdict. One
    from somebody who did not hold the work goes before the holder's own.
    overruled: the holder's own later verdict on the same revision with
    another result, if any.
    """
    rev = _norm(revision) or current_revision(item)
    rows = evidence(item)
    mine = [r for r in rows if rev and _norm(r.get("revision")) == rev]
    if mine:
        state = ("current" if all(is_passing(r.get("result")) for r in mine)
                 else "failing")
    else:
        state = "stale" if rows else "none"
    ran = {(r.get("check") or "").strip() for r in mine}
    old_only = {(r.get("check") or "").strip(): r for r in rows
                if (r.get("check") or "").strip() not in ran}
    if state == "current" and old_only:
        state = "partial"
    given = verdicts(item)
    covering = [v for v in given if rev and _norm(v.get("revision")) == rev]
    pool = covering or given
    independent = [v for v in pool if not v["own_work"]]
    verdict = (independent or pool or [None])[-1]
    overruled = None
    if independent:
        # `is`, not equality: the same verdict may be recorded twice.
        at = next(i for i, v in enumerate(pool) if v is verdict)
        after = pool[at + 1:]
        own = [v for v in after
               if _norm(v.get("revision")) == _norm(verdict.get("revision"))]
        if own and _norm(own[-1].get("result")) != _norm(verdict.get("result")):
            overruled = own[-1]
    return {
        "revision": rev, "evidence": state, "rows": rows,
        "old_only": list(old_only.values()),
        "known": recorded_revisions(item) | ({rev} - {""}),
        "verdict": verdict, "covers": bool(covering),
        "own_work": bool(verdict and verdict["own_work"]),
        "overruled": overruled,
    }


def verdict_phrase(facts):
    """'no verdict', or the verdict with the revision it covers."""
    v = facts["verdict"]
    if not v:
        return "no verdict"
    text = "%s by %s at %s" % (
        (v.get("result") or "").strip() or "no result",
        (v.get("by") or "").strip() or "unnamed",
        _short(facts, v.get("revision")) or "an unknown revision")
    if not facts["covers"]:
        text += "; %s not reviewed" % (
            _short(facts, facts["revision"]) or "the current revision")
    # An older checkpoint did not record its holder: say it is a guess.
    note = " (inferred from an older checkpoint)"
    guess = note if v.get("inferred") else ""
    if facts["own_work"]:
        text += "; the reviewer held the work%s, so it is not a review" % guess
    elif v.get("relayed_by"):
        text += "; recorded by %s, who held the work%s" % (
            v["relayed_by"], guess)
    late = facts["overruled"]
    if late:
        text += "; %s, who held the work%s, later recorded %s" % (
            (late.get("by") or "").strip(),
            note if late.get("inferred") else "",
            (late.get("result") or "").strip())
    return text


def evidence_phrase(facts):
    rev = _short(facts, facts["revision"])
    old = ["%s at %s" % ((r.get("check") or "").strip() or "unnamed",
                         _short(facts, r.get("revision")))
           for r in facts["old_only"]]
    if facts["evidence"] == "none":
        return "none"
    if facts["evidence"] == "stale":
        return "stale: %s, not %s" % (
            ", ".join(old), rev or "a known revision")
    word = "failing" if facts["evidence"] == "failing" else "current"
    return "%s at %s" % (word, rev) + "".join(
        "; %s, stale" % o for o in old)


def review_words(item, revision=None):
    """FR-019. What a reviewer reads before a verdict, as lines."""
    asked = resolve_revision(item, revision) if revision is not None else ""
    facts = assess(item, asked)
    rev = facts["revision"]
    lines = ["%s  %s" % (item["id"], item.get("title") or "")]
    if not rev:
        return lines + ["No checkpoint names a revision, so there is nothing "
                        "to review yet."]
    name = _short(facts, rev)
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
            (r.get("result") or "").strip(),
            _short(facts, r.get("revision")), mark))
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
                below = [k for k in kids.get(it["id"], [])
                         if k["id"] not in seen]
                out.append((depth, it, bool(below)))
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
    made, or one that was right until a subtask changed. A sponsor's force
    settles only what it recorded as passed over, and a sponsor's approval
    only the subtask revisions it names."""
    if parent.get("status") != "done" or not subtasks(items, parent["id"]):
        return []
    problems = close_problems(items, parent["id"], bool(sponsors))
    forced, ok = parent.get("close_forced"), parent.get("close_approval")
    if isinstance(forced, dict) and is_sponsor(forced.get("by"), sponsors):
        return [p for p in problems if p not in (forced.get("over") or [])]
    if isinstance(ok, dict) and is_sponsor(ok.get("by"), sponsors):
        return _changed_since(items, parent, ok) + problems
    return problems + ([NO_APPROVAL] if sponsors else [])


def _changed_since(items, parent, approval):
    """The finished subtasks whose revision is not the approved one."""
    seen = {s.get("id"): _norm(s.get("revision"))
            for s in dict_rows(approval.get("subtasks"))}
    out = []
    for s in approved_subtasks(items, parent["id"]):
        if seen.get(s["id"]) != _norm(s["revision"]):
            was = ("approved at %s" % shown_rev(seen[s["id"]])
                   if s["id"] in seen else "not in the approval")
            out.append("%s  %s: %s, now at %s" % (
                s["id"], items[s["id"]].get("title") or "", was,
                shown_rev(s["revision"])))
    return out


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
    known = {it["id"]: assess(it) for _d, it, _k in rows
             if it.get("status") != "cancelled"}
    relayed = sum(1 for facts in known.values()
                  if (facts["verdict"] or {}).get("relayed_by"))
    if relayed:
        lines[1] += ", %d verdict%s recorded by the holder for the reviewer" % (
            relayed, "" if relayed == 1 else "s")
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
        facts = known[it["id"]]
        lines.append("%s  Verdict: %s" % (pad, verdict_phrase(facts)))
        lines.append("%s  Evidence: %s" % (pad, evidence_phrase(facts)))
    if not rows:
        return lines
    problems = close_problems(items, parent["id"], bool(sponsors))
    if (parent.get("status") or "") in CLOSED_STATUSES:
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
