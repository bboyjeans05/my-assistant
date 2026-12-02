"""End-to-end test of /kb-ingest on the fake Nimbus Mart project.

Builds a vault the way a user would fill it (hand notes in inbox/YYYY-MM-DD.md, documents and
transcripts dropped into inbox/), runs /kb-ingest through `claude -p` with the installed kb plugin,
then checks the result.

    python tests/run_nimbus.py [--vault <empty folder to keep the result>] [--skip-ingest]
"""
import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "tests" / "nimbus"
KB_PY = ROOT / "plugins" / "kb" / "scripts" / "kb.py"
NOTES = {"04-note-2026-11-25.md": "2026-11-25.md", "07-note-2026-11-28.md": "2026-11-28.md",
         "10-note-2026-12-01.md": "2026-12-01.md"}


def kb(vault, *args):
    return subprocess.run([sys.executable, str(KB_PY), *args], cwd=vault, capture_output=True,
                          text=True, encoding="utf-8")


def text(p):
    return p.read_text(encoding="utf-8").replace("\r", "")


def lines(vault, folder):
    for p in sorted((vault / folder).rglob("*.md")):
        for line in text(p).split("\n"):
            yield p, line


def build(vault):
    r = kb(vault, "init", "--name", "nimbus-test", "--lang", "vi")
    if r.returncode:
        sys.exit(r.stderr)
    for f in sorted(DATA.glob("*.md")):
        (vault / "inbox" / NOTES.get(f.name, f.name)).write_bytes(f.read_bytes())


def ingest(vault):
    log = vault.parent / f"{vault.name}-ingest.log"
    cmd = ["claude", "-p", "/kb-ingest", "--allowedTools", "Bash,Read,Write,Edit,Glob,Grep,Agent"]
    print(f"running /kb-ingest in {vault} (log: {log}) ...", flush=True)
    with open(log, "w", encoding="utf-8") as out:
        r = subprocess.run(cmd, cwd=vault, stdout=out, stderr=subprocess.STDOUT, timeout=3600,
                           shell=sys.platform == "win32")
    tail = text(log).strip().split("\n")[-3:]
    if r.returncode or any("limit" in l and "reset" in l for l in tail):
        sys.exit("claude stopped before the ingest finished:\n" + "\n".join(tail))


def checks(vault):
    results = []

    def check(name, ok, detail=""):
        results.append((name, bool(ok), detail))

    inbox = [p.name for p in (vault / "inbox").iterdir()]
    check("inbox emptied", not inbox, ", ".join(inbox))
    check("nothing left pending", not (vault / ".kb" / "pending.json").exists())

    r = kb(vault, "validate")
    check("vault validates", r.returncode == 0, "\n".join(l for l in r.stdout.splitlines() if l.startswith("ERROR"))[:1500])

    sources = [text(p) for p in (vault / "sources").rglob("*.md")]
    lost = [f.name for f in DATA.glob("*.md") if not any(text(f) in s for s in sources)]
    check("every original kept verbatim in sources/", not lost, ", ".join(lost))

    people = [p.stem for p in (vault / "kb" / "people").glob("*.md")]
    check("a page for each of the 7 team members", len(people) >= 7, ", ".join(people))

    systems = " ".join(p.stem for p in (vault / "kb" / "systems").glob("*.md"))
    missing = [s for s in ("order", "catalog", "payment", "dispatch", "notification", "gateway") if s not in systems]
    check("a page for each service", not missing, "missing: " + ", ".join(missing))

    facts = [l for _, l in lines(vault, "kb/processes") if "(src:" in l]
    check("release day is the newer Tuesday", any("thứ 3" in l for l in facts))
    stale = [l for l in facts if re.search(r"thứ 5", l) and "thứ 3" not in l and "không còn" not in l
             and re.search(r"release|lịch", l, re.I) and not re.search(r"trước|cũ|đổi|chuyển", l)]
    check("old Thursday release replaced", not stale, "\n".join(stale)[:600])

    actions = text(vault / "kb" / "actions.md").split("\n")
    check("'hỏi Trang về automation test' ticked", any(l.startswith("- [x]") and "Trang" in l for l in actions))
    check("AWS console access ticked", any(l.startswith("- [x]") and "AWS" in l for l in actions))
    check("MoMo reading action due 2026-12-10",
          any(l.startswith("- [ ]") and "MoMo" in l and "2026-12-10" in l for l in actions))

    stock = [l for _, l in lines(vault, "kb") if "stock.changed" in l and "(src:" in l]
    check("stock.changed kept as an unapproved proposal",
          stock and all(re.search(r"đề xuất|chưa duyệt", l) for l in stock), "\n".join(stock)[:600])

    idem = [l for _, l in lines(vault, "kb") if re.search(r"idempotency", l, re.I) and "(src:" in l]
    check("idempotency fix moved to Tuesday 2/12",
          any(re.search(r"2/12|2026-12-02|thứ 3", l) for l in idem))

    width = max(len(n) for n, _, _ in results)
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name.ljust(width)}")
        if not ok and detail:
            print("      " + detail.replace("\n", "\n      "))
    failed = sum(1 for _, ok, _ in results if not ok)
    print(f"\n{len(results) - failed}/{len(results)} passed")
    return failed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault", help="folder for the test vault (default: a new temp folder)")
    ap.add_argument("--skip-ingest", action="store_true", help="only run the checks on an existing vault")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    vault = Path(args.vault or tempfile.mkdtemp(prefix="kb-nimbus-")).resolve()
    if not args.skip_ingest:
        vault.mkdir(parents=True, exist_ok=True)
        build(vault)
        ingest(vault)
    sys.exit(1 if checks(vault) else 0)


if __name__ == "__main__":
    main()
