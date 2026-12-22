#!/usr/bin/env python3
"""Tests for plugin/scripts/merge-when-green.sh.

A fake `gh` on PATH scripts the check states per invocation; the real script
must merge only on green, refuse on red, and never bypass. Interval 0 keeps
the polls instant.
"""
import os
import json
import stat
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "plugin", "scripts", "merge-when-green.sh")

FAKE_GH = """#!/usr/bin/env bash
# scripted fake: state file holds one line per `checks` call; merge is recorded
D="$FAKE_DIR"
case "$1" in
  pr)
    case "$2" in
      view)  echo '{"state": "'"$(cat "$D/prstate")"'"}' | python3 -c "import json,sys; print(json.load(sys.stdin)['state'])" ;;
      checks)
        n=$(cat "$D/call" 2>/dev/null || echo 0); echo $((n+1)) > "$D/call"
        sed -n "$((n+1))p" "$D/buckets" | tr -d '\\n'
        ;;
      merge)
        for a in "$@"; do
          if [ "$a" = "--auto" ]; then
            echo "$@" >> "$D/armed"
            exit 0
          fi
        done
        echo "$@" >> "$D/merged"
        exit 0
        ;;
    esac ;;
esac
"""


class Sandbox:
    def __init__(self, tc, buckets, prstate="OPEN", config=None):
        self.dir = tempfile.mkdtemp(prefix="mwg-")
        tc.addCleanup(lambda: subprocess.run(["rm", "-rf", self.dir]))
        gh = os.path.join(self.dir, "gh")
        with open(gh, "w") as fh:
            fh.write(FAKE_GH)
        os.chmod(gh, os.stat(gh).st_mode | stat.S_IEXEC)
        with open(os.path.join(self.dir, "buckets"), "w") as fh:
            fh.write("\n".join(buckets) + "\n")
        with open(os.path.join(self.dir, "prstate"), "w") as fh:
            fh.write(prstate)
        if config is not None:
            os.makedirs(os.path.join(self.dir, ".work"))
            with open(os.path.join(self.dir, ".work", "config.yml"), "w") as fh:
                fh.write(config)

    def run(self, max_attempts=5, args=(), env_extra=None):
        env = dict(os.environ, PATH=f"{self.dir}:{os.environ['PATH']}",
                   FAKE_DIR=self.dir)
        if env_extra:
            env.update(env_extra)
        # cwd=self.dir: the script reads ./.work/config.yml relative to cwd
        return subprocess.run(
            ["bash", SCRIPT, *args, "7", "0", str(max_attempts)],
            capture_output=True, text=True, env=env, cwd=self.dir)

    def merged(self):
        return os.path.exists(os.path.join(self.dir, "merged"))

    def armed(self):
        return os.path.exists(os.path.join(self.dir, "armed"))


class TestMergeWhenGreen(unittest.TestCase):
    def test_pending_then_green_merges(self):
        sb = Sandbox(self, ["pending,pass", "pending,pass", "pass,pass"])
        r = sb.run()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(sb.merged())
        self.assertIn("all checks green", r.stdout)

    def test_failing_check_refuses(self):
        sb = Sandbox(self, ["pass,fail"])
        r = sb.run()
        self.assertEqual(r.returncode, 1)
        self.assertFalse(sb.merged())
        self.assertIn("NOT merging", r.stderr)

    def test_cancelled_counts_as_red(self):
        sb = Sandbox(self, ["cancel,pass"])
        r = sb.run()
        self.assertEqual(r.returncode, 1)
        self.assertFalse(sb.merged())

    def test_already_merged_pr_is_success(self):
        sb = Sandbox(self, ["pass"], prstate="MERGED")
        r = sb.run()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(sb.merged())
        self.assertIn("already MERGED", r.stderr)

    def test_closed_pr_is_not_merged(self):
        sb = Sandbox(self, ["pass"], prstate="CLOSED")
        r = sb.run()
        self.assertEqual(r.returncode, 3)
        self.assertFalse(sb.merged())

    def test_never_green_times_out(self):
        sb = Sandbox(self, ["pending"] * 10)
        r = sb.run(max_attempts=3)
        self.assertEqual(r.returncode, 4)
        self.assertFalse(sb.merged())
        self.assertIn("timed out", r.stderr)

    def test_advisory_config_green_reports_but_does_not_merge(self):
        sb = Sandbox(self, ["pass,pass"],
                     config="features:\n  auto_merge_on_green: false\n")
        r = sb.run()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(sb.merged())
        self.assertIn("advisory mode", r.stdout)

    def test_auto_flag_overrides_advisory_config(self):
        sb = Sandbox(self, ["pass"],
                     config="features:\n  auto_merge_on_green: false\n")
        r = sb.run(args=["--auto"])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(sb.merged())

    def test_env_override_forces_advisory(self):
        sb = Sandbox(self, ["pass"])   # no config -> default true; env wins
        r = sb.run(env_extra={"WORKLOG_AUTO_MERGE": "0"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(sb.merged())
        self.assertIn("advisory mode", r.stdout)

    def test_no_checks_reported_waits_not_merges(self):
        sb = Sandbox(self, ["", "", ""])
        r = sb.run(max_attempts=2)
        self.assertEqual(r.returncode, 4)   # no gates reporting != gates passing
        self.assertFalse(sb.merged())

    def test_auto_merge_is_armed_before_checks_complete(self):
        sb = Sandbox(self, ["pending,pass", "pass,pass"])
        r = sb.run()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(sb.armed(), r.stderr)
        self.assertTrue(sb.merged())
        with open(os.path.join(sb.dir, "armed")) as fh:
            armed = fh.read()
        self.assertIn("--auto", armed)
        self.assertIn("--merge", armed)

    def test_advisory_does_not_arm_auto_merge(self):
        sb = Sandbox(self, ["pass,pass"],
                     config="features:\n  auto_merge_on_green: false\n")
        r = sb.run()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(sb.armed())
        self.assertFalse(sb.merged())


class TestPostMergeWorkflow(unittest.TestCase):
    """ADR-0011: bot PRs land through the gate with a PAT; the invariants
    workflow is read-only and no longer listens on workflow_run."""

    def test_invariants_is_read_only_and_event_native(self):
        with open(os.path.join(ROOT, ".github", "workflows", "worklog.yml"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("permissions:\n  contents: read", text)
        self.assertNotIn("workflow_run", text.split("jobs:", 1)[1])
        self.assertNotIn("workflows: [", text)
        # #413 opt-in dedupe gate: present, skipped without config or token.
        self.assertIn("dedupe --dry-run --check", text)
        self.assertIn("skipped: no token", text)

    def test_derived_docs_workflow_contract(self):
        """#190: derived-docs.yml regenerates derived docs on demand and at
        release, never on a merged PR."""
        with open(os.path.join(ROOT, ".github", "workflows", "derived-docs.yml"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("name: worklog-derived-docs", text)
        on = text.split("\non:\n", 1)[1].split("\n\n", 1)[0]
        self.assertIn("workflow_dispatch:", on)
        self.assertIn("release:\n    types: [published]", on)
        self.assertNotIn("pull_request", on)
        self.assertNotIn("push:", on)
        self.assertNotIn("github.event.pull_request", text)
        self.assertIn("triggers release", text)
        self.assertIn("bin/wiki-ticket/worklog roadmap-render", text)
        self.assertIn("bin/wiki-ticket/worklog ia-inventory", text)
        self.assertIn("bin/wiki-ticket/worklog ia-manifest", text)
        self.assertIn("bin/wiki-ticket/worklog sync --report", text)
        self.assertIn("GITHUB_STEP_SUMMARY", text)
        self.assertIn("concurrency:", text)
        self.assertIn("--merge-check", text)
        self.assertIn("gh pr merge --auto --merge --delete-branch", text)
        # ADR-0011: PAT identity, supersede-not-rebase, no status bridge,
        # no write permission for the workflow itself.
        self.assertIn("secrets.WORKLOG_BOT_PAT", text)
        self.assertIn("require WORKLOG_BOT_PAT", text)
        self.assertIn("close superseded bot PRs", text)
        # Council F11/F12: one branch prefix and group name with the template.
        self.assertIn('branch="chore/derived-docs-', text)
        self.assertIn("concurrency:\n  group: worklog-derived-docs", text)
        self.assertIn("permissions:\n  contents: read", text)
        self.assertNotIn("gh workflow run", text)
        self.assertNotIn("actions: write", text)
        self.assertNotIn("statuses: write", text)
        self.assertNotIn("associate-pr-checks", text)
        self.assertNotIn("continue-on-error", text)
        self.assertNotIn("--squash", text)
        # #413: CI-owned sync runs before the render, with the adapter named
        # (a runner cannot discover it), push-only, state cached, log staged.
        self.assertIn("WORKLOG_TICKET_ADAPTER: adapters/github/adapter", text)
        self.assertIn("sync --push-only --force", text)
        self.assertIn("actions/cache@v4", text)
        self.assertIn("git add docs .work/todo.jsonl", text)
        self.assertIn('git status --porcelain docs .work/todo.jsonl', text)
        self.assertLess(text.index("ci-owned ticket sync"),
                        text.index("name: regenerate derived docs"))
        self.assertNotIn("\\\\n", text)
        # GITHUB_TOKEN cannot push main (GH013 on compact run 33299168867).
        self.assertNotRegex(text, r"(?m)^\s+git push\s*$",
                            "bare git push would target main")

    def test_compact_runs_on_every_merge_without_looping(self):
        """#190: every push to main compacts; the nightly clock and manual
        runs stay; merging a bot PR does not re-trigger compaction."""
        with open(os.path.join(ROOT, ".github", "workflows", "compact.yml"), encoding="utf-8") as fh:
            text = fh.read()
        on = text.split("\non:\n", 1)[1].split("\n\n", 1)[0]
        self.assertIn("push:\n    branches: [main]", on)
        self.assertIn("schedule:", on)
        self.assertIn("workflow_dispatch:", on)
        self.assertNotIn("pull_request", on)
        self.assertIn("concurrency:\n  group: worklog-compact", text)
        self._assert_guard(text)
        # Per-merge CI-owned ticket sync moved here, before compaction.
        self.assertIn("WORKLOG_TICKET_ADAPTER: adapters/github/adapter", text)
        self.assertLess(text.index("name: ci-owned ticket sync"),
                        text.index("name: compact\n"))

    def _assert_guard(self, text):
        """Wiring only: the decision itself is compact_guard.py, tested with
        a stubbed gh in tests/test_compact_guard.py (council F5)."""
        guard = text.split("\n  guard:\n", 1)[1].split("\n  compact:\n", 1)[0]
        self.assertNotIn("head_commit.message", text)
        self.assertIn("run: python3 bin/wiki-ticket/compact_guard.py", guard)
        self.assertIn("compact: ${{ steps.decide.outputs.compact }}", guard)
        self.assertIn("worklog-bot@users.noreply.github.com", guard)
        job = text.split("\n  compact:\n", 1)[1]
        self.assertTrue(job.startswith("    needs: guard\n    if: needs.guard.outputs.run == 'true'\n"))
        # Council B1: only the compaction step waits on the compact trigger;
        # ticket sync runs on every non-bot merge.
        sync = job.split("- name: ci-owned ticket sync", 1)[1].split("- name:", 1)[0]
        self.assertNotIn("needs.guard.outputs.compact", sync)
        step = job.split("- name: compact\n", 1)[1].split("- name:", 1)[0]
        self.assertIn("if: needs.guard.outputs.compact == 'true'", step)
        self.assertIn("COMPACTED: ${{ needs.guard.outputs.compact }}", job)
        self.assertIn('title="chore(worklog): record ticket links"', job)
        # Since #201 compaction never closes a derived-docs PR.
        sup = job.split("name: close superseded bot PRs", 1)[1].split("done\n", 1)[0]
        # Council round 3 F2: a sync-only run never closes the open
        # compaction PR without opening a new one.
        self.assertIn("if: needs.guard.outputs.compact == 'true'", sup)
        # Council round 3 F9: the guard reads the commit it judges.
        self.assertIn("ref: ${{ github.sha }}", guard)
        self.assertNotIn("ref: main", guard)
        self.assertIn("still runs\n  # ticket sync but skips compaction", text)
        self.assertIn('startswith("chore/compact-")', sup)
        self.assertNotIn("derived-docs", sup)
        self.assertNotIn("post-merge", sup)

    def test_plugin_compact_template_has_the_same_guard(self):
        with open(os.path.join(ROOT, "plugin", "templates", "github",
                               "worklog-compact.yml"), encoding="utf-8") as fh:
            self._assert_guard(fh.read())

    def _post_merge_steps(self):
        """Step name -> run body, parsed by indentation (no PyYAML in CI)."""
        import re
        with open(os.path.join(ROOT, ".github", "workflows", "derived-docs.yml"), encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        steps, name, i = {}, None, 0
        while i < len(lines):
            m = re.match(r"^\s+- name: (.+)$", lines[i])
            if m:
                name = m.group(1).strip()
                steps[name] = {"name": name}
            elif name and lines[i].strip() == "run: |":
                indent = len(lines[i]) - len(lines[i].lstrip())
                body = []
                while i + 1 < len(lines) and (not lines[i + 1].strip() or
                        len(lines[i + 1]) - len(lines[i + 1].lstrip()) > indent):
                    i += 1
                    body.append(lines[i][indent + 2:])
                steps[name]["run"] = "\n".join(body).strip() + "\n"
            i += 1
        return steps

    def test_post_merge_renders_the_harness_roadmap(self):
        """#167: both roadmaps render in the post-merge job, so a feature PR
        needs no follow-up roadmap PR; the workflow states its token needs."""
        with open(os.path.join(ROOT, ".github", "workflows", "derived-docs.yml"), encoding="utf-8") as fh:
            text = fh.read()
        names = list(self._post_merge_steps())
        self.assertIn("regenerate harness roadmap", names)
        self.assertLess(names.index("regenerate derived docs"),
                        names.index("regenerate harness roadmap"))
        self.assertLess(names.index("regenerate harness roadmap"),
                        names.index("commit via PR"))
        self.assertIn("docs/harness-handoff/roadmap-work/todo.jsonl", text)
        self.assertIn("cp \"$scratch/docs/roadmap.md\" docs/harness-handoff/roadmap.md", text)
        # Token needs are documented: the render needs none, the PR needs the PAT.
        self.assertIn("Token needs:", text)
        self.assertIn("need no token", text)
        self.assertIn("secret is required", text)
        self.assertIn("ADR-0011", text)

    def test_harness_roadmap_step_renders_the_harness_log(self):
        """Run the step body against a copy of the repo: it writes the render
        of the harness log, identical to rendering that log as .work/todo.jsonl."""
        import shutil
        body = self._post_merge_steps()["regenerate harness roadmap"]["run"]
        with tempfile.TemporaryDirectory() as ws, tempfile.TemporaryDirectory() as ref:
            shutil.copytree(os.path.join(ROOT, "bin"), os.path.join(ws, "bin"))
            os.makedirs(os.path.join(ws, ".work"))
            shutil.copy(os.path.join(ROOT, ".work", "config.yml"), os.path.join(ws, ".work"))
            os.makedirs(os.path.join(ws, "docs", "harness-handoff", "roadmap-work"))
            log = os.path.join("docs", "harness-handoff", "roadmap-work", "todo.jsonl")
            shutil.copy(os.path.join(ROOT, log), os.path.join(ws, log))
            trig = os.path.join(ws, "triggers.json")
            with open(trig, "w", encoding="utf-8") as fh:
                json.dump({"actions": ["roadmap-render"]}, fh)
            script = body.replace("/tmp/pr-merge-triggers.json", trig)
            env = dict(os.environ, GITHUB_WORKSPACE=ws)
            p = subprocess.run(["bash", "-e", "-c", script], cwd=ws, env=env,
                               capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            with open(os.path.join(ws, "docs", "harness-handoff", "roadmap.md"), encoding="utf-8") as fh:
                got = fh.read()
            os.makedirs(os.path.join(ref, ".work"))
            shutil.copy(os.path.join(ROOT, log), os.path.join(ref, ".work", "todo.jsonl"))
            shutil.copy(os.path.join(ROOT, ".work", "config.yml"), os.path.join(ref, ".work"))
            subprocess.run([os.path.join(ROOT, "bin", "wiki-ticket", "worklog"), "roadmap-render"],
                           cwd=ref, check=True, capture_output=True)
            with open(os.path.join(ref, "docs", "roadmap.md"), encoding="utf-8") as fh:
                self.assertEqual(got, fh.read())
            self.assertIn("GENERATED by worklog roadmap-render", got)
            # The main roadmap is not touched by this step.
            self.assertFalse(os.path.exists(os.path.join(ws, "docs", "roadmap.md")))

            # Without the roadmap-render trigger the step is a no-op.
            os.remove(os.path.join(ws, "docs", "harness-handoff", "roadmap.md"))
            with open(trig, "w", encoding="utf-8") as fh:
                json.dump({"actions": []}, fh)
            p = subprocess.run(["bash", "-e", "-c", script], cwd=ws, env=env,
                               capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertFalse(os.path.exists(os.path.join(ws, "docs", "harness-handoff", "roadmap.md")))

    def test_workflow_run_blocks_do_not_dedent(self):
        """GitHub Actions rejects a run: | body that returns to column 0.
        post-merge.yml L57 on 0295c50 (python heredoc) made the workflow
        invalid, so the PR-closed job never fired."""
        for rel in (".github/workflows/derived-docs.yml",
                    ".github/workflows/compact.yml"):
            path = os.path.join(ROOT, rel)
            with open(path, encoding="utf-8") as fh:
                lines = fh.read().splitlines()
            in_block = False
            block_indent = 0
            for i, line in enumerate(lines, 1):
                stripped = line.rstrip()
                if stripped.endswith("run: |") or stripped.endswith("run: |-"):
                    in_block = True
                    block_indent = len(line) - len(line.lstrip())
                    continue
                if not in_block or not line.strip():
                    continue
                indent = len(line) - len(line.lstrip())
                if indent > block_indent:
                    continue
                in_block = False
                if indent == 0:
                    self.fail(f"{rel}:{i} dedents to column 0 inside run: |: {line!r}")

    def test_compact_workflow_lands_via_pr(self):
        with open(os.path.join(ROOT, ".github", "workflows", "compact.yml"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("name: worklog-compact", text)
        self.assertIn("gh pr create", text)
        self.assertIn("gh pr merge --auto --merge --delete-branch", text)
        self.assertIn("secrets.WORKLOG_BOT_PAT", text)
        self.assertIn("require WORKLOG_BOT_PAT", text)
        self.assertIn("close superseded bot PRs", text)
        self.assertIn("permissions:\n  contents: read", text)
        self.assertIn("compact: evict to archive", text)
        self.assertNotIn("gh workflow run", text)
        self.assertNotIn("actions: write", text)
        self.assertNotIn("statuses: write", text)
        self.assertNotIn("associate-pr-checks", text)
        self.assertIn("if [ -f .work/archive.jsonl ]; then", text)
        self.assertNotIn(
            "git add .work/todo.jsonl .work/done.jsonl .work/archive.jsonl docs",
            text,
            "unguarded git add of missing archive.jsonl is fatal "
            "(compact runs 33369108436, 33482394234)",
        )
        self.assertNotIn("--squash", text)
        self.assertNotRegex(text, r"(?m)^\s+git push\s*$",
                            "bare git push would target main")

    def test_ruleset_is_merge_commit_only(self):
        path = os.path.join(ROOT, ".github", "merge-when-green-ruleset.json")
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertEqual(data["name"], "merge-when-green")
        self.assertEqual(data["enforcement"], "active")
        methods = None
        contexts = []
        for rule in data["rules"]:
            if rule["type"] == "pull_request":
                methods = rule["parameters"]["allowed_merge_methods"]
            if rule["type"] == "required_status_checks":
                contexts = [c["context"] for c in rule["parameters"]["required_status_checks"]]
                self.assertTrue(rule["parameters"]["strict_required_status_checks_policy"])
        self.assertEqual(methods, ["merge"])
        self.assertEqual(sorted(contexts), ["coverage", "invariants"])
        # No bypass actor. User 41898282 (github-actions[bot] as a User) never
        # exempted the Actions installation token (CHANGELOG 0.24.10), and
        # ADR-0011 lands bot PRs through the gate instead of around it.
        self.assertEqual(data["bypass_actors"], [])


ASSOCIATE = os.path.join(ROOT, "plugin", "scripts", "associate-pr-checks.sh")


if __name__ == "__main__":
    unittest.main()
