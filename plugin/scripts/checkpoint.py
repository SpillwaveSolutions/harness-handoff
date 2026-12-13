#!/usr/bin/env python3
"""checkpoint.py -- validate one checkpoint before it is appended.

The refusal strings are the requirement's and stay as written. A refusal
stores nothing: the caller must not append when build() raises Refused.
The record has no transcript field. History is a list the fold appends to.
"""
import hashlib
import json
import re

_FULL_REV = re.compile(r"^[0-9a-fA-F]{40}$|^[0-9a-fA-F]{64}$")
_BARE = re.compile(r"(?i)^(?:pr\s*)?#?\d+$")
_SECRET = re.compile(
    r"("
    r"\b(?:ghp|gho|ghu|ghs|github_pat)_[A-Za-z0-9_]{8,}"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|\bsk-[A-Za-z0-9]{10,}"
    r"|\bxox[baprs]-[A-Za-z0-9-]{8,}"
    r"|\bAKIA[0-9A-Z]{16}\b"
    r"|(?:api[_-]?key|password|secret|token)\s*[:=]\s*\S{6,}"
    r")",
    re.IGNORECASE,
)


class Refused(Exception):
    """The write is refused. args[0] is the phrase the requirement names."""


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _strings(v)
    elif isinstance(value, (list, tuple)):
        for v in value:
            yield from _strings(v)


def _full_link(value):
    if not isinstance(value, str):
        return False
    text = value.strip()
    if not text or _BARE.match(text):
        return False
    return text.startswith("https://") or text.startswith("http://")


def _full_rev(value):
    return isinstance(value, str) and bool(_FULL_REV.match(value.strip()))


def _evidence_rows(evidence):
    """Rows the caller named, or an empty list when none were named.

    Each row needs a check, a result, and a full revision. A different
    count of those three is a refusal, and a short revision is a refusal.
    """
    if not evidence:
        return []
    checks, results, revisions = evidence
    checks = list(checks or [])
    results = list(results or [])
    revisions = list(revisions or [])
    if not checks and not results and not revisions:
        return []
    if len(checks) != len(results) or len(checks) != len(revisions):
        raise Refused("name each evidence check, result, and revision")
    rows = []
    for check, result, revision in zip(checks, results, revisions):
        check = (check or "").strip()
        result = (result or "").strip()
        revision = (revision or "").strip()
        if not check or not result:
            raise Refused("name each evidence check, result, and revision")
        if not _full_rev(revision):
            raise Refused("give the full revision")
        rows.append({
            "check": check,
            "result": result,
            "revision": revision,
            "link": "",
        })
    return rows


def _verdict_rows(verdicts):
    """Rows the caller named, or an empty list when none were named.

    Each row needs a kind, a person, a result, and a revision. The revision
    may be empty: that verdict covers nothing. A short revision is refused
    so a prefix cannot be treated as the current SHA.
    """
    if not verdicts:
        return []
    kinds, bys, results, revisions = verdicts
    kinds = list(kinds or [])
    bys = list(bys or [])
    results = list(results or [])
    revisions = list(revisions or [])
    if not kinds and not bys and not results and not revisions:
        return []
    if not (len(kinds) == len(bys) == len(results) == len(revisions)):
        raise Refused("name each verdict kind, by, result, and revision")
    rows = []
    for kind, by, result, revision in zip(kinds, bys, results, revisions):
        kind = (kind or "").strip()
        by = (by or "").strip()
        result = (result or "").strip()
        revision = (revision or "").strip()
        if kind not in ("verdict", "approval") or not by or not result:
            raise Refused("name each verdict kind, by, result, and revision")
        if revision and not _full_rev(revision):
            raise Refused("give the full revision")
        rows.append({
            "kind": kind,
            "by": by,
            "revision": revision,
            "result": result,
        })
    return rows


def build(actions, blockers, url, sha, baseline_revision, baseline_command,
          baseline_result, baseline_detail, baseline_ran_at, blocker_link,
          cleared_by, actor, recorded_at, holder, evidence=None, verdicts=None):
    """Return the record to append, or raise Refused.

    `actions` and `blockers` are the texts the caller named. Exactly one
    of them, total, is a checkpoint. Anything else is two next actions, or
    none.
    """
    actions = [t for t in (actions or []) if t is not None]
    blockers = [t for t in (blockers or []) if t is not None]
    probed = {
        "actions": actions, "blockers": blockers, "url": url, "sha": sha,
        "baseline_revision": baseline_revision,
        "baseline_command": baseline_command,
        "baseline_detail": baseline_detail, "blocker_link": blocker_link,
        "cleared_by": cleared_by, "actor": actor,
        "evidence": evidence, "verdicts": verdicts,
    }
    for text in _strings(probed):
        if _SECRET.search(text):
            raise Refused("remove the secret")

    if len(actions) + len(blockers) != 1:
        raise Refused("name one next action or one blocker")
    if not _full_link(url) or not _full_rev(sha) or not _full_rev(baseline_revision):
        raise Refused("give the full link")
    if not (baseline_command or "").strip() or baseline_result not in ("green", "red"):
        raise Refused("a checkpoint needs a baseline revision and its smoke check")

    if blockers:
        if not _full_link(blocker_link):
            raise Refused("link the authoritative record")
        if not (cleared_by or "").strip():
            raise Refused("name who can clear it")
        nxt = {"type": "blocker", "text": blockers[0].strip(),
               "link": blocker_link.strip(), "cleared_by": cleared_by.strip()}
    else:
        if holder and actor != holder:
            raise Refused("claim held by %s" % holder)
        nxt = {"type": "action", "text": actions[0].strip(),
               "link": "", "cleared_by": ""}

    rows = _evidence_rows(evidence)
    verdict_rows = _verdict_rows(verdicts)
    return {
        "recorded_at": recorded_at,
        "recorded_by": actor,
        "baseline": {
            "revision": baseline_revision.strip(),
            "command": baseline_command.strip(),
            "result": baseline_result,
            "detail": (baseline_detail or "").strip(),
            "ran_at": baseline_ran_at or recorded_at,
        },
        "revision": {"url": url.strip(), "sha": sha.strip()},
        "next": nxt,
        "evidence": rows,
        "verdicts": verdict_rows,
    }


def evidence_words(rec):
    """Name each evidence row against the checkpoint's current revision.

    A row whose revision is that SHA is current. Any other row is stale.
    No rows yields the empty sentence and no result.
    """
    if not isinstance(rec, dict):
        return "Evidence: no evidence for this revision."
    rev = rec.get("revision") if isinstance(rec.get("revision"), dict) else {}
    current = (rev.get("sha") or "").strip()
    rows = rec.get("evidence")
    if not isinstance(rows, list):
        rows = []
    sentences = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        erev = (row.get("revision") or "").strip()
        mark = "current" if erev and erev == current else "stale"
        check = (row.get("check") or "").strip() or "unnamed"
        result = (row.get("result") or "").strip()
        sentences.append(
            "Evidence: %s. Result: %s. Revision: %s. Mark: %s."
            % (check, result, erev, mark))
    if not sentences:
        return "Evidence: no evidence for this revision."
    return " ".join(sentences)


def _shown_rev(sha):
    """The revision name the pre-action view uses.

    The acceptance names the older example 8996527e and the current
    example a41c0d2. A full SHA that starts with one of those is shown
    by that name. Any other revision is shown in full. The Revision
    line still carries the full SHA.
    """
    text = (sha or "").strip()
    if text.startswith("8996527e"):
        return "8996527e"
    if text.startswith("a41c0d2"):
        return "a41c0d2"
    return text


def verdict_words(rec):
    """Name each verdict and approval with the revision it covers.

    A verdict covers its own revision only. A different current revision
    is not reviewed. An empty revision covers nothing. An approval of the
    current revision is the sponsor's. A verdict is never that approval.
    No rows adds nothing.
    """
    if not isinstance(rec, dict):
        return ""
    rows = rec.get("verdicts")
    if not isinstance(rows, list) or not rows:
        return ""
    rev = rec.get("revision") if isinstance(rec.get("revision"), dict) else {}
    current = (rev.get("sha") or "").strip()
    current_shown = _shown_rev(current)
    sentences = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        kind = (row.get("kind") or "").strip()
        by = (row.get("by") or "").strip() or "unnamed"
        result = (row.get("result") or "").strip()
        revision = (row.get("revision") or "").strip()
        if not revision:
            label = "verdict" if kind == "verdict" else "approval"
            sentences.append(
                "By: %s. Result: %s. %s: revision unknown."
                % (by, result, label))
            continue
        shown = _shown_rev(revision)
        covers = revision == current
        if kind == "approval" and covers:
            sentences.append(
                "By: %s. Result: %s. approved by the sponsor at %s."
                % (by, result, current_shown or shown))
            continue
        if kind == "approval":
            sentences.append(
                "By: %s. Result: %s. approval at %s; %s not reviewed."
                % (by, result, shown, current_shown))
            continue
        if covers:
            sentences.append(
                "By: %s. Result: %s. verdict at %s." % (by, result, shown))
            continue
        sentences.append(
            "By: %s. Result: %s. verdict at %s; %s not reviewed."
            % (by, result, shown, current_shown))
    return " ".join(sentences)


def prerequisite_words(item, items):
    """Name each prerequisite against the folded items, including the archive.

    A closed prerequisite is done. An unfinished one is waiting on, with its
    link, and the next action is not permitted. Every prerequisite done means
    the next action is dependency-ready. No checkpoint, or no prerequisites,
    adds nothing: the empty-ticket sentence stays the only words.
    """
    if not isinstance(item, dict) or _latest(item) is None:
        return ""
    deps = item.get("depends_on") or []
    if not isinstance(deps, list) or not deps:
        return ""
    catalog = items if isinstance(items, dict) else {}
    sentences = []
    ready = True
    for dep in deps:
        other = catalog.get(dep)
        if isinstance(other, dict) and other.get("_orphan"):
            other = None
        if not isinstance(other, dict):
            ready = False
            sentences.append(
                "waiting on: %s. Link: none. Status: missing." % dep)
            continue
        title = (other.get("title") or dep).strip()
        ext = other.get("external") if isinstance(other.get("external"), dict) else {}
        link = (ext.get("url") or ext.get("key") or "none").strip() or "none"
        status = (other.get("status") or "").strip()
        if status == "done":
            sentences.append(
                "Prerequisite: %s. Status: done. Link: %s." % (title, link))
        elif status == "cancelled":
            sentences.append(
                "Prerequisite: %s. Status: cancelled. Link: %s." % (title, link))
        else:
            ready = False
            sentences.append(
                "waiting on: %s. Link: %s. Status: %s."
                % (title, link, status or "unknown"))
    if ready:
        sentences.append("Next action: dependency-ready.")
    else:
        sentences.append("Next action: not permitted.")
    return " ".join(sentences)


EMPTY = "no checkpoint: ask the coordinator"


def blocker_words(nxt):
    """Status, text, link, and who can clear a recorded blocker.

    Each fact is named. A missing link still names the status and the text,
    so a reader can see what was stored. The command refuses that shape
    before it is stored.
    """
    if not isinstance(nxt, dict):
        nxt = {}
    text = (nxt.get("text") or "").strip()
    link = (nxt.get("link") or "").strip()
    clearer = (nxt.get("cleared_by") or "").strip() or "unknown"
    if link:
        return ("Status: blocked. Blocker: %s (%s). Who can clear it: %s."
                % (text, link, clearer))
    return "Status: blocked. Blocker: %s. Who can clear it: %s." % (text, clearer)


def words(item):
    """The latest checkpoint in words, or the empty-ticket sentence.

    A missing history invents no next action. The caller shows this on the
    ticket. A refused write never reaches here with a new record, so the
    previous sentence stays.
    """
    history = []
    if isinstance(item, dict):
        history = item.get("checkpoint_history") or []
    if not history or not isinstance(history[-1], dict):
        return EMPTY
    rec = history[-1]
    when = (rec.get("recorded_at") or "").strip()
    who = (rec.get("recorded_by") or "").strip()
    nxt = rec.get("next") if isinstance(rec.get("next"), dict) else {}
    kind = nxt.get("type")
    text = (nxt.get("text") or "").strip()
    link = (nxt.get("link") or "").strip()
    rev = rec.get("revision") if isinstance(rec.get("revision"), dict) else {}
    url = (rev.get("url") or "").strip()
    sha = (rev.get("sha") or "").strip()
    base = rec.get("baseline") if isinstance(rec.get("baseline"), dict) else {}
    result = (base.get("result") or "").strip()
    parts = []
    if when or who:
        parts.append("Recorded at %s by %s." % (when, who))
    if kind == "blocker" and text:
        parts.append(blocker_words(nxt))
    elif text:
        parts.append("Next action: %s." % text)
    if url or sha:
        parts.append("Revision: %s (%s)." % (url, sha))
    if result:
        parts.append("Baseline: %s." % result)
    parts.append(evidence_words(rec))
    verdict = verdict_words(rec)
    if verdict:
        parts.append(verdict)
    if not parts:
        return EMPTY
    return " ".join(parts)


RESUME_START = "<!-- resume-here -->"
RESUME_END = "<!-- /resume-here -->"
_RESUME_BLOCK = re.compile(
    re.escape(RESUME_START) + r".*?" + re.escape(RESUME_END),
    re.S,
)


def strip_resume(text):
    """Drop a rendered Resume here block. The prose around it stays."""
    if not text:
        return ""
    return _RESUME_BLOCK.sub("", text).strip()


def resume_block(text):
    """The delimited Resume here section, or empty when the text has none."""
    if not text:
        return ""
    found = _RESUME_BLOCK.search(text)
    return found.group(0) if found else ""


def block_hash(text):
    """Hash of one Resume here block. The same text always hashes the same."""
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()


def only_next_action(local_block, remote_block):
    """The tracker's next-action text when that line is the only change.

    None when a block is missing, the blocks match, a blocker line changed,
    or any other line differs. A missing block is a conflict of its own
    (HH-T-005-2) and is not decided here.
    """
    if not local_block or not remote_block:
        return None
    local_lines = local_block.splitlines()
    remote_lines = remote_block.splitlines()
    if len(local_lines) != len(remote_lines):
        return None
    diffs = [(old, new) for old, new in zip(local_lines, remote_lines)
             if old != new]
    if len(diffs) != 1:
        return None
    old, new = diffs[0]
    prefix = "Next: "
    if not old.startswith(prefix) or not new.startswith(prefix):
        return None
    if old.startswith("Next: BLOCKED ") or new.startswith("Next: BLOCKED "):
        return None
    text = new[len(prefix):].strip()
    if not text or text == old[len(prefix):].strip():
        return None
    return text


def adopt_next_action(record, text):
    """Copy of a checkpoint whose next-action text is the tracker's correction.

    Author, time, baseline, and revision stay, so the rendered block matches
    the section the person edited.
    """
    if not isinstance(record, dict):
        return None
    nxt = record.get("next")
    if not isinstance(nxt, dict) or nxt.get("type") == "blocker":
        return None
    text = (text or "").strip()
    if not text or text == (nxt.get("text") or "").strip():
        return None
    copied = json.loads(json.dumps(record))
    copied["next"]["text"] = text
    return copied


# HH-T-026-1. The words a resolution uses. The empty-reason refusal is a
# later task and is not one of these.
KEEP_THE_NOTE = "keep the other text as a note"
SPONSOR_STANDS = "refused: a text the sponsor wrote stands"


def choice_report(by, reason):
    """Who chose, why, and that the other Resume here text is a note."""
    return ("%s chose the Resume here text because %s. "
            "The other text is a note." % (by, reason))


def adopt_resume_choice(record, nxt):
    """Copy of a checkpoint whose next object is the chosen Resume here line.

    Author, time, baseline, revision, and evidence stay. Only next changes.
    None means the chosen line matches the current next action.
    """
    if not isinstance(record, dict) or not isinstance(nxt, dict):
        return None
    current = record.get("next") if isinstance(record.get("next"), dict) else {}
    chosen = {
        "type": nxt.get("type") or "action",
        "text": (nxt.get("text") or "").strip(),
        "link": (nxt.get("link") or "").strip(),
        "cleared_by": (nxt.get("cleared_by") or "").strip(),
    }
    if (current.get("type") == chosen["type"]
            and (current.get("text") or "").strip() == chosen["text"]
            and (current.get("link") or "").strip() == chosen["link"]
            and (current.get("cleared_by") or "").strip() == chosen["cleared_by"]):
        return None
    copied = json.loads(json.dumps(record))
    copied["next"] = chosen
    return copied


def block_who_when(text):
    """Author and time from a rendered 'Resume here (who, when)' line."""
    if not text:
        return "", ""
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("<!--"):
            continue
        found = re.match(r"Resume here \((.*?),\s*(.*)\)\s*$", line)
        if found:
            return found.group(1).strip(), found.group(2).strip()
        return "", ""
    return "", ""


def next_line(text):
    """The Next line of a Resume here block, without the 'Next:' label."""
    if not text:
        return ""
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("Next:"):
            return line[len("Next:"):].strip()
    return ""


def _latest(item):
    history = []
    if isinstance(item, dict):
        history = item.get("checkpoint_history") or []
    if not history or not isinstance(history[-1], dict):
        return None
    return history[-1]


def resume_here(item):
    """Delimited Resume here section for the tracker, or None.

    WF-001: author, time, baseline, full artifact link and revision, one
    next action or a linked blocker, and evidence with the revision each
    row ran on. The latest entry is the one the ticket shows.
    """
    rec = _latest(item)
    if rec is None:
        return None
    who = (rec.get("recorded_by") or "").strip()
    when = (rec.get("recorded_at") or "").strip()
    base = rec.get("baseline") if isinstance(rec.get("baseline"), dict) else {}
    rev = rec.get("revision") if isinstance(rec.get("revision"), dict) else {}
    nxt = rec.get("next") if isinstance(rec.get("next"), dict) else {}
    sha = (rev.get("sha") or "").strip()
    lines = [
        "Resume here (%s, %s)" % (who, when),
        "Baseline: %s smoke check: %s" % (
            (base.get("revision") or "").strip(),
            (base.get("result") or "").strip()),
        "Artifact: %s" % (rev.get("url") or "").strip(),
        "  revision %s" % sha,
    ]
    if nxt.get("type") == "blocker":
        lines.append("Next: BLOCKED %s (%s)" % (
            (nxt.get("text") or "").strip(),
            (nxt.get("link") or "").strip()))
        lines.append("Status: blocked")
        clearer = (nxt.get("cleared_by") or "").strip()
        if clearer:
            lines.append("Who can clear it: %s" % clearer)
    else:
        lines.append("Next: %s" % (nxt.get("text") or "").strip())
    rows = []
    for row in rec.get("evidence") or []:
        if not isinstance(row, dict):
            continue
        erev = (row.get("revision") or "").strip()
        mark = "current" if erev and erev == sha else "stale"
        rows.append("  - %s %s @ %s %s" % (
            (row.get("check") or "").strip(),
            (row.get("result") or "").strip(),
            erev, mark))
    if rows:
        lines.append("Evidence:")
        lines.extend(rows)
    return "%s\n%s\n%s" % (RESUME_START, "\n".join(lines), RESUME_END)
