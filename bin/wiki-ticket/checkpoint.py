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


# Evidence results that count as a pass. Anything else (fail, red, error,
# skipped, an empty string) is not a pass, so the next action is not
# permitted even when the row ran on the current revision.
PASSING = ("green", "pass", "passed", "ok", "success")


def is_passing(result):
    """True when an evidence result names a pass."""
    return (result or "").strip().lower() in PASSING


_SECRET_KINDS = (
    (re.compile(r"(?i)^(?:ghp|gho|ghu|ghs|github_pat)_"), "a GitHub token"),
    (re.compile(r"(?i)^-----BEGIN"), "a private key block"),
    (re.compile(r"(?i)^sk-"), "an 'sk-' API key"),
    (re.compile(r"(?i)^xox"), "a Slack token"),
    (re.compile(r"(?i)^AKIA"), "an AWS access key id"),
)
_SECRET_WORD = re.compile(r"(?i)^(api[_-]?key|password|secret|token)\s*([:=])")


def _secret_words(matched):
    """The refusal for a secret match: which pattern hit and how to reword.

    The matched value itself is never echoed, only the keyword or kind.
    """
    word = _SECRET_WORD.match(matched)
    if word:
        keyword, sep = word.group(1).lower(), word.group(2)
        return ("remove the secret: the text has '%s' followed by '%s' and "
                "a value, which reads as a credential. If this is prose, "
                "reword it so '%s' is not followed by ':' or '=' (for "
                "example 'rotate the %s after merge')."
                % (keyword, sep, keyword, keyword))
    for pattern, kind in _SECRET_KINDS:
        if pattern.match(matched):
            return ("remove the secret: the text contains what looks like "
                    "%s. Leave it out of the checkpoint." % kind)
    return "remove the secret"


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


def _plain_http(value):
    """True when a link is plain http://. Claim and blocker links need https."""
    return isinstance(value, str) and value.strip().lower().startswith("http://")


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
        })
    return rows


def _claim_record(claim):
    """The copied claim, or None when the caller named none.

    A partial claim is a refusal. The product stores the identities and
    the link. It does not change who holds the claim.
    """
    if not claim:
        return None
    holder = (claim.get("holder") or "").strip()
    reader = (claim.get("reader") or "").strip()
    match = (claim.get("match") or "").strip()
    link = (claim.get("link") or "").strip()
    as_of = (claim.get("as_of") or "").strip()
    if not any((holder, reader, match, link, as_of)):
        return None
    if not holder or not reader:
        raise Refused("name both identities")
    # The match follows from the two identities. A flag that says otherwise
    # is refused instead of stored, so the record cannot claim a match the
    # identities do not show.
    computed = holder == reader
    if match and match not in ("true", "false"):
        raise Refused("say whether the claim matches")
    if match and (match == "true") != computed:
        raise Refused("the claim match does not agree with the identities")
    if not _full_link(link):
        raise Refused("give the full link")
    if _plain_http(link):
        raise Refused("give the full link: the claim link must start with https://")
    if not as_of:
        raise Refused("name when the claim was brought back")
    return {
        "holder": holder,
        "reader": reader,
        "match": computed,
        "link": link,
        "as_of": as_of,
    }


def _gate_rows(gates):
    """Gates the caller named, or an empty list when none were named.

    `gates` is (names, links, as_ofs) with optional states and revisions.
    A state is pending or passed; with no states named, every gate is
    pending. A passed gate needs the full revision it passed on. A
    revision is stored only when named, so no row carries an empty one.
    """
    if not gates:
        return []
    names, links, as_ofs = gates[0], gates[1], gates[2]
    states = list(gates[3] or []) if len(gates) > 3 else []
    revisions = list(gates[4] or []) if len(gates) > 4 else []
    names = list(names or [])
    links = list(links or [])
    as_ofs = list(as_ofs or [])
    if not names and not links and not as_ofs and not states and not revisions:
        return []
    if len(names) != len(links) or len(names) != len(as_ofs):
        raise Refused("name each gate, its link, and when it was brought back")
    if (states and len(states) != len(names)) or (
            revisions and len(revisions) != len(names)):
        raise Refused("name each gate's state and revision, once per gate")
    states = states or ["pending"] * len(names)
    revisions = revisions or [""] * len(names)
    rows = []
    for name, link, as_of, state, revision in zip(
            names, links, as_ofs, states, revisions):
        name = (name or "").strip()
        link = (link or "").strip()
        as_of = (as_of or "").strip()
        state = (state or "pending").strip()
        revision = (revision or "").strip()
        if not name or not as_of:
            raise Refused("name each gate, its link, and when it was brought back")
        if not _full_link(link):
            raise Refused("give the full link")
        if state not in ("pending", "passed"):
            raise Refused("a gate is pending or passed")
        if state == "passed" and not revision:
            raise Refused("a passed gate names the full revision it passed on")
        if revision and not _full_rev(revision):
            raise Refused("give the full revision")
        row = {"name": name, "state": state, "link": link, "as_of": as_of}
        if revision:
            row["revision"] = revision
        rows.append(row)
    return rows


def _gate_passed(gate, current):
    """A gate clears the next action only when it passed on the current
    revision. A row with no state is an older pending gate."""
    if (gate.get("state") or "pending").strip() != "passed":
        return False
    # Case is not part of a commit id: compare both sides lowercased.
    return (gate.get("revision") or "").strip().lower() == (current or "").strip().lower()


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


def _prereq_rows(prerequisites):
    """Prerequisites the caller named, or an empty list when none were named."""
    if not prerequisites:
        return []
    ids, states, links = prerequisites
    ids = list(ids or [])
    states = list(states or [])
    links = list(links or [])
    if not ids and not states and not links:
        return []
    if len(ids) != len(states) or len(ids) != len(links):
        raise Refused("name each prerequisite, its state, and its link")
    rows = []
    for ident, state, link in zip(ids, states, links):
        ident = (ident or "").strip()
        state = (state or "").strip()
        link = (link or "").strip()
        if not ident or not link:
            raise Refused("name each prerequisite, its state, and its link")
        if state not in ("done", "waiting"):
            raise Refused("a prerequisite is done or waiting")
        if not _full_link(link):
            raise Refused("give the full link")
        rows.append({"id": ident, "state": state, "link": link})
    return rows


def _dict_rows(value):
    if not isinstance(value, list):
        return []
    return [row for row in value if isinstance(row, dict)]


def parse_imports(pairs):
    """NAME=RESOLVED pairs into {name: resolved}, or raise Refused."""
    found = {}
    for pair in pairs or []:
        name, eq, resolved = (pair or "").partition("=")
        name, resolved = name.strip(), resolved.strip()
        if not eq or not name or not resolved:
            raise Refused("name each import as NAME=RESOLVED, where RESOLVED "
                          "is the version or digest it resolved to")
        found[name] = resolved
    return found


def _factory_ref(factory):
    """#156. The workflow reference, or None when the caller named none.

    spec, revision and stage name where in the workflow the work stopped.
    imports record what each imported worker or blueprint resolved to on
    this run, and gates_applied the gates that actually applied. Both are
    optional, so a checkpoint without workflow imports is unchanged.
    """
    if not factory:
        return None
    spec = (factory.get("spec") or "").strip()
    revision = (factory.get("revision") or "").strip()
    stage = (factory.get("stage") or "").strip()
    imports = parse_imports(factory.get("imports"))
    gates = [g.strip() for g in factory.get("gates_applied") or []
             if g and g.strip()]
    if not (spec or revision or stage or imports or gates):
        return None
    if not spec or not stage:
        raise Refused("name the workflow spec and stage")
    ref = {"spec": spec, "revision": revision, "stage": stage}
    if imports:
        ref["imports"] = [{"name": n, "resolved": imports[n]}
                          for n in sorted(imports)]
    if gates:
        ref["gates_applied"] = gates
    return ref


def import_drift(rec, imports_now):
    """#156. Imports that resolve differently now than when recorded.

    imports_now is {name: resolved} from the reader. Returns a list of
    (name, recorded, now) with recorded None when the checkpoint never
    recorded that import. Empty when the reader named nothing.
    """
    if not imports_now or not isinstance(rec, dict):
        return []
    ref = rec.get("factory_ref") if isinstance(rec.get("factory_ref"), dict) else {}
    recorded = {(r.get("name") or "").strip(): (r.get("resolved") or "").strip()
                for r in _dict_rows(ref.get("imports"))}
    drift = []
    for name in sorted(imports_now):
        now = imports_now[name]
        then = recorded.get(name)
        if then != now:
            drift.append((name, then, now))
    return drift


def factory_words(rec, imports_now=None):
    """The workflow reference in words, and any import that moved since.

    Empty for a checkpoint with no factory_ref and no reader imports.
    """
    if not isinstance(rec, dict):
        return ""
    ref = rec.get("factory_ref") if isinstance(rec.get("factory_ref"), dict) else {}
    drift = import_drift(rec, imports_now)
    if not ref and not drift:
        return ""
    parts = []
    if ref:
        head = "Workflow: %s" % (ref.get("spec") or "").strip()
        rev = (ref.get("revision") or "").strip()
        if rev:
            head += " at %s" % _shown_rev(rev)
        head += ", stage %s." % (ref.get("stage") or "").strip()
        parts.append(head)
        for row in _dict_rows(ref.get("imports")):
            parts.append("Import %s resolved to %s when recorded."
                         % (row.get("name"), row.get("resolved")))
        gates = ref.get("gates_applied") or []
        if gates:
            parts.append("Gates applied: %s." % ", ".join(gates))
    for name, then, now in drift:
        if then:
            parts.append(
                "Import %s now resolves to %s, not %s: evidence and verdicts "
                "recorded for %s do not cover %s." % (name, now, then, then, now))
        else:
            parts.append(
                "Import %s now resolves to %s and was not recorded on this "
                "checkpoint: its evidence and verdicts do not cover %s."
                % (name, now, now))
    return " ".join(parts)


def next_is_permitted(rec, deps_ready=None, imports_now=None):
    """True only when every pre-action fact the story names is clear.

    Green baseline, every evidence row current and passing, every
    prerequisite done, every gate passed on the current revision (no
    pending gate), and a matching claim. Anything else
    is not permitted. The as-of time is shown and is not turned into a
    maximum age.

    `deps_ready` is the state of the item's depends_on in the folded log
    (see deps_ready()). False makes the action not permitted whatever the
    checkpoint copied; None means the item has no depends_on.
    """
    if deps_ready is False:
        return False
    if not isinstance(rec, dict):
        return False
    if import_drift(rec, imports_now):
        return False
    base = rec.get("baseline") if isinstance(rec.get("baseline"), dict) else {}
    if (base.get("result") or "").strip() != "green":
        return False
    rev = rec.get("revision") if isinstance(rec.get("revision"), dict) else {}
    current = (rev.get("sha") or "").strip()
    rows = _dict_rows(rec.get("evidence"))
    if not rows:
        return False
    for row in rows:
        if (row.get("revision") or "").strip() != current:
            return False
        if not is_passing(row.get("result")):
            return False
    for pre in _dict_rows(rec.get("prerequisites")):
        if (pre.get("state") or "").strip() != "done":
            return False
    for gate in _dict_rows(rec.get("gates")):
        if not _gate_passed(gate, current):
            return False
    claim = rec.get("claim") if isinstance(rec.get("claim"), dict) else {}
    return claim.get("match") is True


def preaction_words(rec, deps_ready=None, imports_now=None):
    """Claim, each gate (pending or passed), and whether the next action
    is permitted.

    Empty when the record has no claim, no gate, and no prerequisite, so
    an older checkpoint keeps its sentence.
    """
    if not isinstance(rec, dict):
        return ""
    claim = rec.get("claim") if isinstance(rec.get("claim"), dict) else {}
    gates = _dict_rows(rec.get("gates"))
    prereqs = _dict_rows(rec.get("prerequisites"))
    if not claim and not gates and not prereqs and not imports_now:
        return ""
    parts = []
    if claim:
        bits = ["Claim:"]
        if claim.get("match") is False:
            bits.append("claim mismatch.")
        bits.append("Holder: %s." % (claim.get("holder") or "").strip())
        bits.append("Reader: %s." % (claim.get("reader") or "").strip())
        link = (claim.get("link") or "").strip()
        if link:
            bits.append("Link: %s." % link)
        as_of = (claim.get("as_of") or "").strip()
        if as_of:
            bits.append("as of %s." % as_of)
        parts.append(" ".join(bits))
    rev = rec.get("revision") if isinstance(rec.get("revision"), dict) else {}
    current = (rev.get("sha") or "").strip()
    for gate in gates:
        name = (gate.get("name") or "").strip()
        link = (gate.get("link") or "").strip()
        as_of = (gate.get("as_of") or "").strip()
        grev = (gate.get("revision") or "").strip()
        if (gate.get("state") or "pending").strip() != "passed":
            sentence = "Gate: gate pending: %s (%s)." % (name, link)
        elif grev == current:
            sentence = "Gate: gate passed: %s at %s (%s)." % (
                name, _shown_rev(grev), link)
        else:
            sentence = "Gate: gate passed: %s at %s; %s not checked (%s)." % (
                name, _shown_rev(grev), _shown_rev(current), link)
        if as_of:
            sentence += " as of %s." % as_of
        parts.append(sentence)
    parts.append(
        "Next action: %s."
        % ("permitted" if next_is_permitted(rec, deps_ready, imports_now)
           else "not permitted"))
    return " ".join(parts)


def build(actions, blockers, url, sha, baseline_revision, baseline_command,
          baseline_result, baseline_detail, baseline_ran_at, blocker_link,
          cleared_by, actor, recorded_at, holder, evidence=None, claim=None,
          gates=None, prerequisites=None, verdicts=None, factory=None):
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
        "evidence": evidence, "claim": claim, "gates": gates,
        "prerequisites": prerequisites, "verdicts": verdicts,
        "factory": factory,
    }
    for text in _strings(probed):
        found = _SECRET.search(text)
        if found:
            raise Refused(_secret_words(found.group(0)))

    if len(actions) + len(blockers) != 1:
        raise Refused("name one next action or one blocker")
    if not _full_link(url) or not _full_rev(sha) or not _full_rev(baseline_revision):
        raise Refused("give the full link")
    if not (baseline_command or "").strip() or baseline_result not in ("green", "red"):
        raise Refused("a checkpoint needs a baseline revision and its smoke check")

    if blockers:
        if not _full_link(blocker_link):
            raise Refused("link the authoritative record")
        if _plain_http(blocker_link):
            raise Refused("link the authoritative record: "
                          "the blocker link must start with https://")
        if not (cleared_by or "").strip():
            raise Refused("name who can clear it")
        nxt = {"type": "blocker", "text": blockers[0].strip(),
               "link": blocker_link.strip(), "cleared_by": cleared_by.strip()}
    else:
        if holder and actor != holder:
            raise Refused("claim held by %s\n"
                          "you may record a blocker instead" % holder)
        nxt = {"type": "action", "text": actions[0].strip(),
               "link": "", "cleared_by": ""}

    rows = _evidence_rows(evidence)
    claim_rec = _claim_record(claim)
    gate_rows = _gate_rows(gates)
    prereq_rows = _prereq_rows(prerequisites)
    verdict_rows = _verdict_rows(verdicts)
    for row in verdict_rows:
        # Council F1: who typed the row. `by` is whatever the writer typed;
        # an approval is the sponsor's only when a sponsor recorded it.
        row["recorded_by"] = (actor or "").strip()
    factory_ref = _factory_ref(factory)
    record = {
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
    if claim_rec:
        record["claim"] = claim_rec
    if gate_rows:
        record["gates"] = gate_rows
    if prereq_rows:
        record["prerequisites"] = prereq_rows
    if factory_ref:
        record["factory_ref"] = factory_ref
    return record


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


def is_full_revision(value):
    """The one revision rule (#169): a full 40 or 64 hex SHA, either case.

    smoke.py imports this, so a revision a checkpoint accepts is one
    `worklog smoke` accepts. Do not copy the rule into another module.
    """
    return _full_rev(value)


SHORT_REV = 8


def _shown_rev(sha):
    """The short revision name the pre-action view uses: its first 8
    characters. The Revision line still carries the full SHA."""
    text = (sha or "").strip()
    return text[:SHORT_REV] if _full_rev(text) else text


def verdict_words(rec, sponsors=None):
    """Name each verdict and approval with the revision it covers.

    A verdict covers its own revision only. A different current revision
    is not reviewed. An empty revision covers nothing. An approval of the
    current revision is the sponsor's only when its `by` is a configured
    sponsor (#182) and a configured sponsor recorded the row (council F1:
    `by` is typed by the writer); anyone else's is an approval by that
    person, and a sponsor's name typed by someone else is unverified. With no
    sponsors configured, nobody is the sponsor. A verdict is never that
    approval. No rows adds nothing.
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
        if kind == "approval" and covers and not is_sponsor(by, sponsors):
            sentences.append(
                "By: %s. Result: %s. approval by %s at %s; not the sponsor."
                % (by, result, by, current_shown or shown))
            continue
        writer = (row.get("recorded_by") or "").strip()
        if kind == "approval" and covers and not is_sponsor(writer, sponsors):
            # Council F1: the row names a sponsor, but a sponsor did not
            # record it (or it predates recorded_by), so it is a claim.
            sentences.append(
                "By: %s. Result: %s. approval naming %s at %s, recorded by "
                "%s; not verified as the sponsor's."
                % (by, result, by, current_shown or shown,
                   writer or "an unnamed writer"))
            continue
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


def deps_ready(item, items):
    """Whether every depends_on target is closed in the folded log.

    None when the item has no depends_on. A target that resolves nowhere
    is not ready. This is the one source the pre-action verdict uses.
    """
    if not isinstance(item, dict):
        return None
    deps = item.get("depends_on") or []
    if not isinstance(deps, list) or not deps:
        return None
    catalog = items if isinstance(items, dict) else {}
    for dep in deps:
        other = catalog.get(dep)
        if not isinstance(other, dict) or other.get("_orphan"):
            return False
        if (other.get("status") or "").strip() not in ("done", "cancelled"):
            return False
    return True


def prerequisite_words(item, items, verdict=True):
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
    if verdict:
        if ready:
            sentences.append("Next action: dependency-ready.")
        else:
            sentences.append("Next action: not permitted.")
    return " ".join(sentences)


EMPTY = "no checkpoint: ask the coordinator"


def load_workers(path):
    """HH-S-013. Names under a top-level `handoff:` block's `workers:` key.

    Either a block list (`- ada`) or an inline list (`[ada, bea]`). None
    when the key is absent, so the caller can fall back; an empty list
    when it is present and empty.
    """
    return handoff_list(path, "workers")


UNVERIFIED = "(unverified)"


def load_sponsors(path):
    """#181. Names under `handoff.sponsors`: every name a sponsor goes by
    (a tracker login, a worklog actor). An empty list when none is
    configured, and then nobody is the sponsor.

    An unreadable config also reads as no sponsors, so a read error makes
    nobody the sponsor instead of stopping `worklog show`.
    """
    try:
        return handoff_list(path, "sponsors") or []
    except SystemExit:
        return []


def bare_name(name):
    """The name without a trailing ' (unverified)' mark."""
    name = (name or "").strip()
    if name.lower().endswith(UNVERIFIED):
        name = name[:-len(UNVERIFIED)].strip()
    return name


TRACKER_FALLBACK = "tracker"


def is_sponsor(name, sponsors):
    """True when a verified name matches a configured sponsor, any case.

    A name marked unverified is never the sponsor, whatever it says.
    """
    name = (name or "").strip()
    if not name or name.lower().endswith(UNVERIFIED):
        return False
    if name.casefold() == TRACKER_FALLBACK:
        # The name used when the tracker reported no editor at all. It
        # names nobody, so it is never the sponsor, whatever the config.
        return False
    return name.casefold() in {
        str(s).strip().casefold() for s in sponsors or [] if str(s).strip()}


def names_sponsor(name, sponsors):
    """True when the name, unverified mark aside, matches a sponsor.

    For reporting only: it never grants sponsor status."""
    return is_sponsor(bare_name(name), sponsors)


def handoff_list(path, key):
    """Names under a top-level `handoff:` block's `<key>:` list.

    Either a block list (`- ada`) or an inline list (`[ada, bea]`). None
    when the key is absent; an empty list when it is present and empty.
    """
    try:
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except FileNotFoundError:
        return None
    except OSError as exc:
        # An unreadable config must not widen the roster to the log.
        raise SystemExit("worklog: cannot read %s: %s" % (path, exc))
    in_handoff = in_key = False
    label = key + ":"
    key_indent = child_indent = None
    found = None
    for raw in lines:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        body = raw.split(" #", 1)[0].strip()
        if indent == 0:
            in_handoff = body.startswith("handoff:")
            in_key = False
            child_indent = None
            continue
        if not in_handoff:
            continue
        if in_key and indent == key_indent and body.startswith("-"):
            # An indentless block list: `<key>:` then `- ada` at its indent.
            name = body[1:].strip().strip("'\"")
            if name:
                found.append(name)
            continue
        if child_indent is None:
            child_indent = indent
        if indent == child_indent and body.startswith(label):
            found = []
            rest = body[len(label):].strip()
            if rest.startswith("[") and rest.endswith("]"):
                found = [w.strip().strip("'\"") for w in rest[1:-1].split(",")
                         if w.strip()]
                in_key = False
            else:
                in_key = True
                key_indent = indent
            continue
        if in_key:
            if indent <= key_indent or not body.startswith("-"):
                in_key = False
                continue
            name = body[1:].strip().strip("'\"")
            if name:
                found.append(name)
    return found


def known_workers(items, config_path, actor=None):
    """Who may hold a subtask: `handoff.workers` when configured, and then
    only those names. Otherwise the owners and checkpoint authors the log
    has seen, plus the caller. The product records the holder the
    coordinator names; it never picks one (TR-008)."""
    listed = load_workers(config_path)
    if listed is not None:
        return set(listed)
    seen = {actor.strip()} if (actor or "").strip() else set()
    for item in (items or {}).values():
        if (item.get("owner") or "").strip():
            seen.add(item["owner"].strip())
        for rec in item.get("checkpoint_history") or []:
            if isinstance(rec, dict) and (rec.get("recorded_by") or "").strip():
                seen.add(rec["recorded_by"].strip())
    return seen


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


def words(item, deps=None, imports_now=None, sponsors=None):
    """The latest checkpoint in words, or the empty-ticket sentence.

    A missing history invents no next action. The caller shows this on the
    ticket. A refused write never reaches here with a new record, so the
    previous sentence stays.
    """
    history = []
    if isinstance(item, dict):
        history = item.get("checkpoint_history") or []
    missing = missing_words(item)
    if not history or not isinstance(history[-1], dict):
        return EMPTY + (" " + missing if missing else "")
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
        parts.append(baseline_source_words(base))
    parts.append(evidence_words(rec))
    factory = factory_words(rec, imports_now)
    if factory:
        parts.append(factory)
    preaction = preaction_words(rec, deps, imports_now)
    if preaction:
        parts.append(preaction)
    verdict = verdict_words(rec, sponsors)
    if verdict:
        parts.append(verdict)
    override = override_words(rec)
    if override:
        parts.append(override)
    if not parts:
        return EMPTY
    if missing:
        parts.insert(0, "no checkpoint from the last session: " + missing
                     + " The checkpoint below is older.")
    return " ".join(parts)


def baseline_source_words(base):
    """Say whether the baseline result was observed or typed (#172).

    `worklog smoke --record` writes source "smoke" and the time it ran.
    Anything else was typed on `worklog checkpoint` and is shown as typed.
    """
    if (base.get("source") or "").strip() == "smoke":
        return "Baseline source: worklog smoke at %s." % (
            (base.get("ran_at") or "").strip())
    return "Baseline source: typed by hand."


GATE_REFUSAL = ("the gate says not permitted: record a blocker, or pass "
                "--override-gate with a reason")


def gate_permits_write(item, items):
    """#149. Whether the read before this write let the next action go.

    The read is what `worklog show` printed for the latest checkpoint. A
    checkpoint with pre-action facts gives its own verdict, counting the
    folded depends_on. Without them only an unfinished depends_on says
    not permitted. No earlier checkpoint is nothing to have read, so the
    first write is allowed. Blockers and red baselines are not affected:
    the caller asks this only for a next-action write.
    """
    rec = _latest(item)
    if not rec:
        return True
    ready = deps_ready(item, items)
    if preaction_words(rec, ready):
        return next_is_permitted(rec, ready)
    return ready is not False


def override_words(rec):
    """The logged override, in words, or empty."""
    if not isinstance(rec, dict):
        return ""
    ov = rec.get("gate_override") if isinstance(rec.get("gate_override"), dict) else {}
    if not ov:
        return ""
    return ("Gate overridden by %s at %s: %s."
            % ((ov.get("by") or "").strip() or "unknown",
               (ov.get("at") or "").strip() or "an unknown time",
               (ov.get("reason") or "").strip()))


def show_words(item, items, imports_now=None, sponsors=None):
    """The words `worklog show` prints and whether the next action is
    permitted. Exactly one Next action verdict appears.

    When the checkpoint carries pre-action facts, that verdict also counts
    the folded depends_on. Otherwise the prerequisite sentence gives it.
    """
    ready = deps_ready(item, items)
    text = words(item, ready, imports_now, sponsors)
    rec = _latest(item)
    has_preaction = bool(rec and preaction_words(rec, ready, imports_now))
    extra = prerequisite_words(item, items, verdict=not has_preaction)
    if extra:
        text = text + " " + extra
    if has_preaction:
        permitted = next_is_permitted(rec, ready, imports_now)
    else:
        permitted = (ready is not False and bool(rec)
                     and next_is_permitted(rec, ready, imports_now))
    return text, permitted


MARKER = "checkpoint_missing"


def missing_words(item):
    """FR-032. The session-end check's mark, in words, or empty.

    The mark stays until the next checkpoint on the item, which the fold
    clears it with.
    """
    mark = item.get(MARKER) if isinstance(item, dict) else None
    if not isinstance(mark, dict):
        return ""
    when = str(mark.get("at") or "").strip() or "an unknown time"
    who = str(mark.get("by") or "").strip() or "an unknown worker"
    return ("The session that ended at %s (%s) changed this ticket while it "
            "was in progress and recorded no checkpoint." % (when, who))


def _only_marks(ev):
    """True for an event that only sets the session-end mark.

    The check writes those itself; they must not count as the session
    changing the ticket.
    """
    keys = set((ev.get("set") or {}).keys())
    return (ev.get("op") == "update" and keys == {MARKER}
            and not ev.get("add") and not ev.get("del"))


def session_check(new_events, items):
    """FR-032. Split the in-progress tickets a session changed.

    new_events are the events the session wrote. items is the folded log.
    Returns (with_checkpoint, without_checkpoint), each a list of items
    sorted by id. Only tickets whose folded status is in_progress count.
    """
    touched = {}
    for ev in new_events:
        if not isinstance(ev, dict) or "item" not in ev or _only_marks(ev):
            continue
        touched.setdefault(ev["item"], False)
        if ev.get("op") == "checkpoint" and ev.get("set"):
            touched[ev["item"]] = True
    with_cp, without = [], []
    for iid in sorted(touched):
        item = items.get(iid)
        if not item or item.get("status") != "in_progress":
            continue
        (with_cp if touched[iid] else without).append(item)
    return with_cp, without


def session_check_words(with_cp, without):
    """The session-end check in plain sentences, one ticket per line."""
    if not with_cp and not without:
        return ["Session check: this session changed no ticket that is "
                "still in progress."]
    lines = ["Session check: %d ticket(s) still in progress were changed in "
             "this session; %d have no checkpoint from it."
             % (len(with_cp) + len(without), len(without))]
    for item in without:
        lines.append("%s %s: no checkpoint. Record one with `worklog "
                     "checkpoint %s`." % (item["id"], item.get("title") or "",
                                         item["id"][:8]))
    for item in with_cp:
        lines.append("%s %s: has a checkpoint recorded in this session."
                     % (item["id"], item.get("title") or ""))
    return lines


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


def adopt_next_action(record, text, edited_by=""):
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
    if (edited_by or "").strip():
        copied["next"]["edited_by"] = edited_by.strip()
        copied["next"]["edited_via"] = "tracker"
    return copied


# HH-T-026-1. The words a resolution uses. The empty-reason refusal is a
# later task and is not one of these.
KEEP_THE_NOTE = "keep the other text as a note"
SPONSOR_STANDS = "refused: a text the sponsor wrote stands"


def not_sponsor_words(editor, sponsors):
    """#181. Why the tracker text does not stand over the worker's."""
    editor = (editor or "").strip() or "tracker"
    if names_sponsor(editor, sponsors):
        return ("The tracker text names %s, a sponsor, but the tracker did "
                "not report that editor, so it is not the sponsor's text. "
                "The worker may choose either text." % bare_name(editor))
    return ("The tracker text was edited by %s, who is not a configured "
            "sponsor. The worker may choose either text." % editor)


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


def latest(item):
    """The latest checkpoint record, or None."""
    return _latest(item)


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
