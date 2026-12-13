"""Re-run a repository-defined smoke check at a baseline revision.

The checkpoint names the check. The command that runs is the argv
`.work/config.yml` lists under `handoff.checks`. Text from the checkpoint
is a lookup key, never a shell command (threat model T-02).

The check runs in a detached worktree at that revision. The worktree is
removed when the run finishes. A revision that is not already in this
clone is refused. This module does not fetch.
"""
import os
import re
import shlex
import shutil
import subprocess
import tempfile

_SHA = re.compile(r"^[0-9a-f]{40}$")


def load_checks(path):
    """Map a check name to an argv list.

    Only names under a top-level `handoff:` block's `checks:` key are
    defined. A `checks:` key anywhere else is ignored. The value is split
    with shlex and is not passed to a shell.
    """
    try:
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except OSError:
        return {}
    in_handoff = False
    in_checks = False
    checks_indent = None
    found = {}
    for raw in lines:
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        body = raw.strip()
        if indent == 0:
            in_handoff = body == "handoff:" or body.startswith("handoff:")
            in_checks = False
            checks_indent = None
            continue
        if not in_handoff:
            continue
        if body == "checks:" or body.startswith("checks:"):
            in_checks = True
            checks_indent = indent
            continue
        if not in_checks:
            continue
        if indent <= checks_indent:
            in_checks = False
            continue
        if ":" not in body:
            continue
        name, value = body.split(":", 1)
        name = _unquote(name.strip())
        argv = shlex.split(_unquote(value.strip()))
        if name and argv:
            found[name] = argv
    return found


def _unquote(value):
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def rerun(repo, revision, name, argv):
    """Run argv at revision. Return (exit code, report).

    Exit 0 and the words "baseline green" when the check exits 0.
    Exit 1 and the words "baseline red: stop new work" when it does not.
    A missing revision exits 1 and does not fetch.
    """
    repo = os.path.abspath(repo)
    if not _SHA.fullmatch(revision or ""):
        return 1, "revision is not in this clone: %s" % revision
    if not argv or not all(isinstance(part, str) and part for part in argv):
        return 1, "unknown check: %s" % name
    if not _have_revision(repo, revision):
        return 1, "revision is not in this clone: %s" % revision
    parent = tempfile.mkdtemp(prefix="worklog-smoke-")
    path = os.path.join(parent, "tree")
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    code = 1
    try:
        add = subprocess.run(
            ["git", "worktree", "add", "--detach", path, revision],
            cwd=repo, capture_output=True, text=True, env=env)
        if add.returncode != 0:
            return 1, "revision is not in this clone: %s" % revision
        try:
            proc = subprocess.run(
                list(argv), cwd=path, capture_output=True, text=True, env=env)
        except OSError:
            code = 1
        else:
            code = 0 if proc.returncode == 0 else 1
    finally:
        _remove_worktree(repo, parent, path, env)
    if code == 0:
        text = "baseline green\nRevision: %s\nCheck: %s" % (revision, name)
    else:
        text = ("baseline red: stop new work\nRevision: %s\n"
                "Failing check: %s" % (revision, name))
    return code, text


def _have_revision(repo, revision):
    proc = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", revision + "^{commit}"],
        cwd=repo, capture_output=True, text=True,
        env=dict(os.environ, GIT_TERMINAL_PROMPT="0"))
    return proc.returncode == 0 and proc.stdout.strip() == revision


def _remove_worktree(repo, parent, path, env):
    if os.path.abspath(path) != os.path.join(os.path.abspath(parent), "tree"):
        return
    subprocess.run(
        ["git", "worktree", "remove", "--force", path],
        cwd=repo, capture_output=True, text=True, env=env)
    subprocess.run(
        ["git", "worktree", "prune"],
        cwd=repo, capture_output=True, text=True, env=env)
    shutil.rmtree(parent, ignore_errors=True)
