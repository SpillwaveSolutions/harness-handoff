#!/usr/bin/env python3
"""Generate the plugin's mirrored files from their sources (#184).

The plugin ships copies of the worklog scripts, the git hooks, and the
harness hooks. They used to be copied by hand, and tests/test_plugin.py
only caught a forgotten copy. This module is now the one place that names
every mirrored file and the one command that writes them:

    python3 bin/wiki-ticket/plugin_sync.py           # write the copies
    python3 bin/wiki-ticket/plugin_sync.py --check   # exit 1 on any drift

Edit the source, never the copy. CI runs --check, and so does
tests/test_plugin.py.

Skills go the other way: they ship from plugin/skills, and .claude/skills
is the copy.
"""
import argparse
import filecmp
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Sources copied to plugin/scripts/<basename>.
SCRIPTS = [
    "bin/wiki-ticket/worklog", "bin/wiki-ticket/fold.py", "bin/wiki-ticket/ulid.py",
    "bin/wiki-ticket/render_roadmap.py", "bin/wiki-ticket/viz_mermaid.py",
    "bin/wiki-ticket/plan_capture.py", "bin/wiki-ticket/compact.py", "bin/wiki-ticket/adr.py",
    "bin/wiki-ticket/sync_dispatch.py", "bin/wiki-ticket/canonical.py", "bin/wiki-ticket/ia.py",
    "bin/wiki-ticket/ia_render.py", "bin/wiki-ticket/ia_graph.py", "bin/wiki-ticket/item_fields.py",
    "bin/wiki-ticket/wiki_flavor.py", "bin/wiki-ticket/session.py", "bin/wiki-ticket/changelog.py",
    "bin/wiki-ticket/doc_verify.py", "bin/wiki-ticket/checkpoint.py", "bin/wiki-ticket/smoke.py",
    "bin/wiki-ticket/checkpoint_model.py", "bin/wiki-ticket/checkpoint_words.py",
    "bin/wiki-ticket/checkpoint_tracker.py",
    "bin/wiki-ticket/provenance.py", "bin/wiki-ticket/published.py", "bin/wiki-ticket/triggers.py",
    "bin/wiki-ticket/compact_guard.py", "bin/wiki-ticket/readiness.py",
    "bin/wiki-ticket/close_audit.py",
    "hooks/pre-commit", "hooks/pre-merge-commit", "hooks/commit-msg",
]

# Harness hooks (not git hooks): hooks/<name> -> plugin/hooks/scripts/<name>.
HOOKS = ["prompt-reminder.sh", "session-doctor.sh", "session-end.sh",
         "stop-worklog-check.sh", "exit-plan-capture.sh"]

SKILLS_SRC = "plugin/skills"
SKILLS_DST = ".claude/skills"


def pairs(root=ROOT):
    """Every (source, copy) pair, as paths relative to root."""
    out = [(s, os.path.join("plugin", "scripts", os.path.basename(s))) for s in SCRIPTS]
    out += [(os.path.join("hooks", h), os.path.join("plugin", "hooks", "scripts", h))
            for h in HOOKS]
    src_root = os.path.join(root, SKILLS_SRC)
    for dirpath, _dirs, files in os.walk(src_root):
        for name in sorted(files):
            if not name.endswith(".md"):
                continue
            rel = os.path.relpath(os.path.join(dirpath, name), root)
            out.append((rel, SKILLS_DST + rel[len(SKILLS_SRC):]))
    return sorted(out)


def drift(root=ROOT):
    """Pairs whose copy is missing or differs from its source."""
    bad = []
    for src, dst in pairs(root):
        s, d = os.path.join(root, src), os.path.join(root, dst)
        if not os.path.isfile(s):
            bad.append((src, dst, "source missing"))
        elif not os.path.isfile(d):
            bad.append((src, dst, "copy missing"))
        elif not filecmp.cmp(s, d, shallow=False):
            bad.append((src, dst, "copy differs"))
    return bad


def write(root=ROOT):
    """Copy every drifted source over its copy. Returns the copies written."""
    done = []
    for src, dst, why in drift(root):
        if why == "source missing":
            raise FileNotFoundError(f"{src} is listed in plugin_sync but does not exist")
        d = os.path.join(root, dst)
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copy2(os.path.join(root, src), d)
        done.append(dst)
    return done


def main(argv=None, root=ROOT):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true",
                    help="write nothing; exit 1 if any copy is missing or differs")
    args = ap.parse_args(argv)
    if args.check:
        bad = drift(root)
        for src, dst, why in bad:
            print(f"plugin_sync: {dst}: {why} from {src}")
        if bad:
            print("plugin_sync: run: python3 bin/wiki-ticket/plugin_sync.py")
            return 1
        print(f"plugin_sync: {len(pairs(root))} copies match their sources")
        return 0
    try:
        done = write(root)
    except FileNotFoundError as e:
        print(f"plugin_sync: {e}", file=sys.stderr)
        return 2
    for dst in done:
        print(f"plugin_sync: wrote {dst}")
    print(f"plugin_sync: {len(done)} written, {len(pairs(root)) - len(done)} already current")
    return 0


if __name__ == "__main__":
    sys.exit(main())
