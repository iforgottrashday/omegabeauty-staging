"""Promote what's on staging to the LIVE site (www.omegabeautycincy.com).

    python3 _build/promote.py                 # dry run: builds the live site and shows what would change
    python3 _build/promote.py --yes           # builds, commits and pushes to the live repo

How it works
- This repo (omegabeauty-staging) holds the source and the staging build. Nothing here ever touches the live site.
- The live repo (omegabeauty-site) holds ONLY the generated live site. GitHub Pages serves it at www.omegabeautycincy.com.
- promote.py builds the live version of the current source into a checkout of the live repo, then commits and pushes it.
- Every promotion is one commit in the live repo, so rolling back is one command (see CLAUDE.md, "Rolling back").
"""
import argparse, datetime, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LIVE_REPO_URL = "https://github.com/iforgottrashday/omegabeauty-site.git"

ap = argparse.ArgumentParser()
ap.add_argument("--live-dir", default=str(ROOT.parent / "omegabeauty-site"), help="checkout of the live repo")
ap.add_argument("--yes", action="store_true", help="actually commit and push to the live site")
ap.add_argument("--allow-dirty", action="store_true", help="promote even with uncommitted changes on staging")
a = ap.parse_args()
live = pathlib.Path(a.live_dir).resolve()

def run(cmd, cwd=ROOT, check=True):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if check and r.returncode:
        sys.exit(f"$ {' '.join(cmd)}\n{r.stdout}{r.stderr}")
    return r.stdout.strip()

# 1. staging must be committed and pushed, so live always matches a known staging commit
dirty = run(["git", "status", "--porcelain"])
if dirty and not a.allow_dirty:
    sys.exit("Staging has uncommitted changes. Commit and push them (and check staging.omegabeautycincy.com) first.")
sha = run(["git", "rev-parse", "--short", "HEAD"])
run(["git", "fetch", "-q", "origin"], check=False)
behind = run(["git", "rev-list", "--count", "HEAD..@{u}"], check=False)
ahead = run(["git", "rev-list", "--count", "@{u}..HEAD"], check=False)
if (ahead not in ("", "0")) and not a.allow_dirty:
    sys.exit("Staging has commits that aren't pushed yet. Push them and check staging first.")
if behind not in ("", "0"):
    sys.exit("Staging is behind origin. Pull first.")

# 2. get the live checkout
if not (live / ".git").exists():
    print(f"Cloning live repo into {live}")
    run(["git", "clone", LIVE_REPO_URL, str(live)], cwd=ROOT.parent)
run(["git", "pull", "-q", "--ff-only"], cwd=live, check=False)

# 3. build the live version into it
print(run([sys.executable, str(ROOT / "_build/build.py"), "--target", "live", "--out", str(live)]))
run(["git", "add", "-A"], cwd=live)
changes = run(["git", "status", "--short"], cwd=live)
if not changes:
    print("Live site already matches staging. Nothing to do.")
    sys.exit(0)
lines = changes.splitlines()
print(f"\n{len(lines)} file(s) would change on the live site:")
print("\n".join(lines[:40]) + ("\n..." if len(lines) > 40 else ""))
if not a.yes:
    run(["git", "reset", "-q"], cwd=live)
    print("\nDry run only. Re-run with --yes to publish to www.omegabeautycincy.com.")
    sys.exit(0)

stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
run(["git", "commit", "-q", "-m", f"Promote staging {sha} ({stamp})"], cwd=live)
run(["git", "push", "-q"], cwd=live)
tag = "live-" + datetime.datetime.now().strftime("%Y%m%d-%H%M")
run(["git", "tag", tag], check=False)
run(["git", "push", "-q", "origin", tag], check=False)
print(f"\nPublished staging {sha} to the live site. GitHub Pages updates in about a minute.")
print(f"Staging commit tagged {tag}.")
