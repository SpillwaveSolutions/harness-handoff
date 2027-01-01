#!/usr/bin/env python3
"""Run the two merge checks, invariants and coverage.

.github/workflows/worklog.yml calls this, one check per job. It is also the
way to run both on your machine, before a push or while that workflow is
turned off on GitHub:

    python3 bin/wiki-ticket/ci_local.py          # check the current commit
    python3 bin/wiki-ticket/ci_local.py --post   # ...and report it to GitHub

It tests a commit, not the working tree: the commit is cloned into a scratch
directory, so uncommitted edits can neither break the result nor pass it.

  invariants  the log, the plugin copies, merge integrity, commit messages
  coverage    every test file, once, under coverage, and the coverage floor

A failing suite fails `coverage`. main requires both checks. (The commit hook
also runs tests/test_fold.py, so `invariants` does too.)

The commit must contain the base, so this refuses a branch that is behind main.

--post writes the commit statuses `invariants` and `coverage`, the two names
the ruleset on main requires. The commit must already be on GitHub, and `gh`
must be signed in with permission to write statuses. Both are set to pending
before the run, so an older pass never outlives a run that broke off, and a
commit or a login that GitHub refuses shows at once.

Exit codes: 0 both passed, 1 a check failed, 2 the checks could not run.
"""
import argparse
import concurrent.futures
import glob
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = "bin/wiki-ticket"
SELF = f"{HERE}/ci_local.py"
MAIN = "origin/main"
CHECKS = ("invariants", "coverage")
FLOOR = 80
# Test files outside tests/.
EXTRA_TESTS = ["plugin/tests/test_three_host_hooks.py"]
# A runner has none of this machine's tokens or session variables, and the
# suites must not see them either. HOME is an empty directory for the same
# reason: ~/.gitconfig and the stored gh login stay out of reach.
KEEP_ENV = ("PATH", "USER", "LOGNAME", "LANG", "LC_ALL", "TMPDIR", "SHELL")
# Three suites parse the workflow files and skip that part without PyYAML.
PACKAGES = ("coverage", "pyyaml")
COVERAGE_HOOK = "import coverage; coverage.process_startup()\n"


class CannotRun(Exception):
    """The checks did not run, so there is no result to report."""


def git(repo, *args):
    p = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if p.returncode:
        raise CannotRun(f"git {' '.join(args)}: {p.stderr.strip()}")
    return p.stdout.strip()


def resolve(root, ref, base):
    """(sha, base sha). Refuses a commit that does not contain base: the
    ruleset wants an up-to-date branch, and only then is the commit's own
    content what main will hold after the merge."""
    sha = git(root, "rev-parse", "--verify", ref + "^{commit}")
    base_sha = git(root, "rev-parse", "--verify", base + "^{commit}")
    if subprocess.run(["git", "-C", root, "merge-base", "--is-ancestor",
                       base_sha, sha]).returncode:
        raise CannotRun(f"{sha[:12]} does not contain {base} ({base_sha[:12]}). "
                        f"Merge {base} into the branch first.")
    return sha, base_sha


def check_postable(root, sha, base, script=os.path.abspath(__file__)):
    """Refuse to report a run that main's rule could not rely on."""
    if base != MAIN:
        raise CannotRun(f"--post needs --base {MAIN}: another base can skip "
                        "the commit message check")
    p = subprocess.run(["git", "-C", root, "show", f"{sha}:{SELF}"], capture_output=True)
    with open(script, "rb") as f:
        if p.returncode or p.stdout != f.read():
            raise CannotRun(f"--post needs the {SELF} of the tested commit, "
                            f"and this one differs from the one in {sha[:12]}")


def checkout(root, sha, base_sha, dest):
    """A clean clone of root at sha, with origin/main at base_sha."""
    git(root, "clone", "-q", "--shared", "--no-checkout", root, dest)
    git(dest, "update-ref", "refs/remotes/origin/main", base_sha)
    git(dest, "checkout", "-q", "--detach", sha)


def coverage_python(cache):
    """Python of a private venv that has PACKAGES and coverage's subprocess
    hook. Its name lists the packages, so a change to them builds a new one."""
    venv = os.path.join(cache, "-".join(["venv", "%d.%d" % sys.version_info[:2], *PACKAGES]))
    py = os.path.join(venv, "bin", "python3")
    ready = os.path.join(venv, "ready")
    if os.path.exists(ready):
        return py
    shutil.rmtree(venv, ignore_errors=True)
    for cmd in ([sys.executable, "-m", "venv", venv],
                [py, "-m", "pip", "install", "-q", *PACKAGES]):
        p = subprocess.run(cmd, capture_output=True, text=True)
        if p.returncode:
            raise CannotRun("cannot set up coverage: " + (p.stderr or p.stdout).strip())
    site = subprocess.run([py, "-c", "import sysconfig; print(sysconfig.get_path('purelib'))"],
                          capture_output=True, text=True, check=True).stdout.strip()
    with open(os.path.join(site, "worklog_cov.pth"), "w") as f:
        f.write(COVERAGE_HOOK)
    open(ready, "w").close()
    return py


def clean_env(py, home, extra=None):
    env = {k: os.environ[k] for k in KEEP_ENV if k in os.environ}
    env["HOME"] = home
    env["PATH"] = os.path.dirname(py) + os.pathsep + env.get("PATH", os.defpath)
    # The suites run at once in one checkout, and most copy bin/. A .pyc that
    # another suite is writing there can vanish in the middle of the copy.
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env.update(extra or {})
    return env


def run(cmd, cwd, env):
    """(exit code, combined output)"""
    p = subprocess.run(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, text=True, errors="replace")
    return p.returncode, p.stdout


def log_checks(work, py, base_sha):
    """The invariants steps, as (name, cmd, env)."""
    logs = [".work/todo.jsonl", ".work/done.jsonl"]
    out = [
        ("log invariants", ["bash", "hooks/pre-commit"], {"WORKLOG_SKIP_BRANCH_GUARD": "1"}),
        ("plugin copies", [py, f"{HERE}/plugin_sync.py", "--check"], None),
        ("merge integrity", [py, f"{HERE}/compact.py", "--merge-check", *logs], None),
    ]
    for sha in git(work, "rev-list", "--no-merges", f"{base_sha}..HEAD").split():
        out.append((f"commit message {sha[:12]}", ["bash", "hooks/commit-msg", "--commit", sha], None))
    return out


def test_files(work):
    """Largest file first: the slow suites are the big ones, and one that
    starts last would leave the other jobs idle while it finishes."""
    found = glob.glob(os.path.join(work, "tests", "test_*.py"))
    found.sort(key=lambda p: (-os.path.getsize(p), p))
    return [os.path.relpath(p, work) for p in found] + EXTRA_TESTS


def report(say, name, code, out, secs):
    say(f"{'ok  ' if code == 0 else 'FAIL'} {name} ({secs:.0f}s)")
    if code:
        say(out.rstrip())
    return code == 0


def run_invariants(work, py, home, base_sha, say=print):
    ok = True
    for name, cmd, extra in log_checks(work, py, base_sha):
        start = time.time()
        code, out = run(cmd, work, clean_env(py, home, extra))
        ok = report(say, name, code, out, time.time() - start) and ok
    return ok


def run_coverage(work, py, home, jobs, say=print):
    """(passed, total coverage as text)"""
    rc = os.path.join(work, ".coveragerc")
    data = os.path.join(work, ".coverage")
    cov_env = clean_env(py, home, {"COVERAGE_FILE": data, "COVERAGE_PROCESS_START": rc})

    def one(path):
        start = time.time()
        return (path, *run([py, "-m", "coverage", "run", path], work, cov_env),
                time.time() - start)

    tests_ok = True
    with concurrent.futures.ThreadPoolExecutor(jobs) as pool:
        for fut in concurrent.futures.as_completed([pool.submit(one, t) for t in test_files(work)]):
            tests_ok = report(say, *fut.result()) and tests_ok

    env = clean_env(py, home, {"COVERAGE_FILE": data})
    code, out = run([py, "-m", "coverage", "combine", "-q"], work, env)
    if code == 0:
        code, out = run([py, "-m", "coverage", "report", f"--include=*/{HERE}/*.py",
                         f"--fail-under={FLOOR}", "-m"], work, env)
    say(out.rstrip())
    total = next((ln.split()[-1] for ln in out.splitlines() if ln.startswith("TOTAL")), "unknown")
    return code == 0 and tests_ok, total


def run_checks(work, py, home, base_sha, jobs, checks, say=print):
    """({check: passed} for each name in checks, coverage total or None)."""
    results, total = {}, None
    if "invariants" in checks:
        results["invariants"] = run_invariants(work, py, home, base_sha, say)
    if "coverage" in checks:
        results["coverage"], total = run_coverage(work, py, home, jobs, say)
    return results, total


def post_status(root, sha, context, state, note):
    """{owner}/{repo} is filled in by gh from the clone's remote."""
    p = subprocess.run(
        ["gh", "api", "-X", "POST", f"repos/{{owner}}/{{repo}}/statuses/{sha}",
         "-f", f"state={state}", "-f", f"context={context}", "-f", f"description={note}"],
        cwd=root, capture_output=True, text=True)
    if p.returncode:
        raise CannotRun(f"could not post {context} on {sha[:12]}: {p.stderr.strip()}")
    print(f"posted {context}: {state} on {sha[:12]}")


def post_pending(root, sha):
    for context in CHECKS:
        post_status(root, sha, context, "pending", "ci_local.py is running")


def post_results(root, sha, results, total):
    """Failures first: if a later call is refused, what is missing is a pass."""
    notes = {"invariants": "ran locally with ci_local.py",
             "coverage": f"ran locally with ci_local.py, total {total}"}
    for context, passed in sorted(results.items(), key=lambda kv: kv[1]):
        post_status(root, sha, context, "success" if passed else "failure", notes[context])


def main(argv=None, root=ROOT):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("ref", nargs="?", default="HEAD", help="commit to check (default: HEAD)")
    ap.add_argument("--base", default=MAIN, help="branch it will merge into")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 2,
                    help="test files to run at once")
    ap.add_argument("--post", action="store_true",
                    help="report the results on the commit as GitHub statuses")
    ap.add_argument("--only", choices=CHECKS, help="run one of the two checks")
    args = ap.parse_args(argv)
    if args.post and args.only:
        ap.error("--post reports both checks, so it cannot go with --only")
    checks = (args.only,) if args.only else CHECKS
    cache = os.path.join(os.path.expanduser("~"), ".cache", "harness-handoff-ci")
    scratch = tempfile.mkdtemp(prefix="ci-local-")
    try:
        if args.base.startswith("origin/"):
            git(root, "fetch", "-q", "origin", args.base[len("origin/"):])
        sha, base_sha = resolve(root, args.ref, args.base)
        if args.post:
            check_postable(root, sha, args.base)
        work = os.path.join(scratch, "repo")
        home = os.path.join(scratch, "home")
        os.mkdir(home)
        checkout(root, sha, base_sha, work)
        py = coverage_python(cache) if "coverage" in checks else sys.executable
        print(f"checking {sha[:12]} against {args.base} {base_sha[:12]}")
        if args.post:
            post_pending(root, sha)
        results, total = run_checks(work, py, home, base_sha, max(1, args.jobs), checks)
        for name, passed in results.items():
            print(f"{name}: {'PASS' if passed else 'FAIL'}")
        if args.post:
            post_results(root, sha, results, total)
    except CannotRun as e:
        print(f"ci_local: {e}", file=sys.stderr)
        return 2
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    return 0 if all(results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
