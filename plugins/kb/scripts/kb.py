"""Deterministic helpers for a KB vault, used by the kb skills.

    python kb.py init     --name <kb-name> --lang vi|en   create the vault layout in the current folder
    python kb.py reset                                    wipe inbox, sources and kb, keep the settings
    python kb.py snapshot --label <why>                   save inbox, sources and kb so they can be restored
    python kb.py undo     [--dry-run]                     restore the latest snapshot
    python kb.py capture  [--file <path>]                 inbox (or one file) -> sources, copied verbatim
    python kb.py link     --url <url> [--note <text>]     save a link as a source without opening it
    python kb.py pending                                  sources captured but not yet merged into kb
    python kb.py review                                   the kb lines citing each pending source
    python kb.py validate                                 check every format rule the dashboard relies on
    python kb.py done                                     validate, then clear the pending list
    python kb.py stats                                    coverage of the project map
    python kb.py status   [--hook]                        inbox, overdue actions, today's brief

Standard library only. Works on the vault in the current folder (or --vault).
"""
import argparse
import json
import re
import shutil
import sys
import zipfile
from datetime import date, datetime
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "dashboard"))
from server import (ACTION_RE, IMG_RE, LINK_RE, REL_RE, RELATIONS, SRC_RE, Vault,  # noqa: E402
                    links, plain_lines, read, split_frontmatter)

ASPECTS = [("context", "context"), ("domain", "domain"), ("system", "systems"), ("person", "people"),
           ("process", "processes"), ("decision", "decisions"), ("issue", "issues")]
FOLDERS = ["inbox", "sources/notes", "sources/meetings", "sources/confluence", "sources/files", "sources/links"] + \
          [f"kb/{f}" for _, f in ASPECTS] + ["kb/briefs"]
TEXT_EXT = {".md", ".txt", ".markdown"}
CONVERT_EXT = {".html", ".htm", ".docx"}
IMAGE_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
NOTE_FILE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})\.md$")
DATED_RE = re.compile(r"^\d{4}-\d{2}-\d{2}")
KEEP_SNAPSHOTS = 10

LABELS = {
    "vi": {"context": "Bối cảnh", "domain": "Nghiệp vụ", "system": "Hệ thống", "person": "Con người",
           "process": "Quy trình", "decision": "Quyết định", "issue": "Vấn đề", "reference": "Tham khảo",
           "glossary": "Thuật ngữ nội bộ", "actions": "Việc cần làm", "notes": "Ghi chú",
           "language": "Vietnamese"},
    "en": {"context": "Context", "domain": "Domain", "system": "Systems", "person": "People",
           "process": "Processes", "decision": "Decisions", "issue": "Issues", "reference": "Reference",
           "glossary": "Internal terms", "actions": "To-do list", "notes": "Notes", "language": "English"},
}

CLAUDE_MD = """# KB vault

This folder is a knowledge base vault managed by the `kb` plugin. The plugin's `conventions.md` defines the layout, file formats and rules.

- A message that states information is captured with `kb-note`.
- A question about the work is answered with `kb-ask`.
- `/kb-ingest` processes the inbox, `/kb-brief` writes today's suggestions, `/kb-dashboard` opens the dashboard, `/kb-check` audits the KB, `/kb-undo` reverts the last ingest, `/kb-clean` wipes the KB.

## Vault settings

- KB name: {name}
- Language: {language}
- Confluence pages: read in Chrome (claude-in-chrome), describing each diagram in words
- Meeting transcripts: pasted by the user (Claude Meetings cannot be read from Claude Code)

## Extra aspects

Aspects added to the project map when knowledge fits none of the seven, one per line: `- <folder>: <label> - <what it holds>`.
"""


def today():
    return date.today().isoformat()


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def slug(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:60] or "file"


class HtmlToMd(HTMLParser):
    """HTML to Markdown for text documents. Sets `lossy` when the page holds something Markdown text
    cannot keep (images, embeds, forms), so the original is kept instead."""
    BLOCK = {"p", "div", "section", "article", "header", "footer", "main", "blockquote", "br", "hr"}
    SKIP = {"script", "style", "head", "noscript", "template"}
    LOSSY = {"img", "svg", "canvas", "video", "audio", "iframe", "object", "embed", "form", "picture"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip, self.lossy = [], 0, False
        self.lists, self.href, self.pre = [], None, False
        self.row, self.rows, self.cell = None, [], None

    def emit(self, s):
        (self.cell if self.cell is not None else self.out).append(s)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in self.SKIP:
            self.skip += 1
        elif tag in self.LOSSY:
            self.lossy = True
        elif re.match(r"^h[1-6]$", tag):
            self.emit("\n\n" + "#" * int(tag[1]) + " ")
        elif tag in self.BLOCK:
            self.emit("\n\n" if tag != "br" else "  \n")
        elif tag in ("ul", "ol"):
            self.lists.append([tag, 0])
        elif tag == "li":
            kind = self.lists[-1] if self.lists else ["ul", 0]
            kind[1] += 1
            marker = f"{kind[1]}." if kind[0] == "ol" else "-"
            self.emit("\n" + "  " * max(len(self.lists) - 1, 0) + marker + " ")
        elif tag in ("strong", "b"):
            self.emit("**")
        elif tag in ("em", "i"):
            self.emit("*")
        elif tag == "code" and not self.pre:
            self.emit("`")
        elif tag == "pre":
            self.pre = True
            self.emit("\n\n```\n")
        elif tag == "a":
            self.href = a.get("href")
            self.emit("[")
        elif tag == "tr":
            self.row = []
        elif tag in ("td", "th"):
            self.cell = []

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self.skip = max(self.skip - 1, 0)
        elif re.match(r"^h[1-6]$", tag) or tag in self.BLOCK - {"br"}:
            self.emit("\n\n")
        elif tag in ("ul", "ol") and self.lists:
            self.lists.pop()
            self.emit("\n")
        elif tag in ("strong", "b"):
            self.emit("**")
        elif tag in ("em", "i"):
            self.emit("*")
        elif tag == "code" and not self.pre:
            self.emit("`")
        elif tag == "pre":
            self.pre = False
            self.emit("\n```\n\n")
        elif tag == "a":
            self.emit(f"]({self.href})" if self.href else "]")
            self.href = None
        elif tag in ("td", "th") and self.cell is not None and self.row is not None:
            self.row.append(re.sub(r"\s+", " ", "".join(self.cell)).strip().replace("|", "\\|"))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None
        elif tag == "table":
            self.out.append("\n\n" + md_table(self.rows) + "\n\n")
            self.rows = []

    def handle_data(self, data):
        if self.skip:
            return
        self.emit(data if self.pre else re.sub(r"\s+", " ", data))

    def markdown(self):
        text = "".join(self.out)
        text = re.sub(r"[ \t]+\n", "\n", text)
        return re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"


def md_table(rows):
    rows = [r for r in rows if any(c for c in r)]
    if not rows:
        return ""
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    lines = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * width]
    return "\n".join(lines + ["| " + " | ".join(r) + " |" for r in rows[1:]])


def docx_to_md(path):
    w = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    with zipfile.ZipFile(path) as z:
        if any(n.startswith("word/media/") or n.startswith("word/embeddings/") for n in z.namelist()):
            return None
        root = ElementTree.fromstring(z.read("word/document.xml"))

    def runs(p):
        parts = []
        for r in p.iter(f"{w}r"):
            t = "".join(x.text or "" for x in r.iter(f"{w}t"))
            if r.find(f"{w}br") is not None:
                t += "  \n"
            bold = r.find(f"{w}rPr/{w}b") is not None
            parts.append(f"**{t}**" if bold and t.strip() else t)
        return "".join(parts)

    out = []
    for block in root.find(f"{w}body"):
        if block.tag == f"{w}p":
            text = runs(block).strip()
            if not text:
                continue
            style = block.find(f"{w}pPr/{w}pStyle")
            style = style.get(f"{w}val", "") if style is not None else ""
            level = re.match(r"^(?:Heading|heading)\s?(\d)$", style)
            if style.lower() == "title":
                out.append("# " + text.replace("**", ""))
            elif level:
                out.append("#" * min(int(level.group(1)) + 1, 6) + " " + text.replace("**", ""))
            elif block.find(f"{w}pPr/{w}numPr") is not None:
                lvl = block.find(f"{w}pPr/{w}numPr/{w}ilvl")
                indent = int(lvl.get(f"{w}val", "0")) if lvl is not None else 0
                out.append("  " * indent + "- " + text)
            else:
                out.append(text)
        elif block.tag == f"{w}tbl":
            rows = [[" ".join(runs(p).strip() for p in tc.iter(f"{w}p")).strip().replace("|", "\\|")
                     for tc in tr.findall(f"{w}tc")] for tr in block.findall(f"{w}tr")]
            out.append(md_table(rows))
    text = "\n\n".join(out)
    return re.sub(r"\n\n(?=(\s*- ))", "\n", text) + "\n"


def to_markdown(path):
    """Markdown for a document that converts without loss, else None (the original is kept)."""
    try:
        if path.suffix.lower() == ".docx":
            return docx_to_md(path)
        parser = HtmlToMd()
        parser.feed(path.read_bytes().decode("utf-8", errors="replace"))
        return None if parser.lossy else parser.markdown()
    except (zipfile.BadZipFile, KeyError, ElementTree.ParseError):
        return None


class KB(Vault):
    @property
    def state(self):
        return self.root / ".kb"

    def lang(self):
        md = self.root / "CLAUDE.md"
        m = re.search(r"^\s*-\s*Language:\s*(\S+)", read(md), re.M) if md.exists() else None
        return "en" if m and m.group(1).lower().startswith("en") else "vi"

    def labels(self):
        return LABELS[self.lang()]

    # ---------- layout ----------

    def base_files(self):
        lb, d = self.labels(), today()
        for f in FOLDERS:
            (self.root / f).mkdir(parents=True, exist_ok=True)
        index = ["# KB index", ""]
        for t, _ in ASPECTS:
            index += [f"## {lb[t]}", ""]
        index += [f"## {lb['reference']}", f"- [[glossary]] - {lb['glossary']}", f"- [[actions]] - {lb['actions']}", ""]
        write(self.root / "kb/index.md", "\n".join(index))
        for name in ("glossary", "actions"):
            write(self.root / f"kb/{name}.md",
                  f"---\ntype: reference\nsummary: {lb[name]}\nupdated: {d}\n---\n\n# {lb[name]}\n\n")

    def init(self, name, lang):
        if (self.root / "kb/index.md").exists():
            sys.exit(f"already a vault: {self.name()}")
        if not re.match(r"^[a-z0-9][a-z0-9-]{1,62}$", name):
            sys.exit("invalid KB name: use lowercase letters, digits and hyphens")
        write(self.root / "CLAUDE.md", CLAUDE_MD.format(name=name, language=LABELS[lang]["language"]))
        self.base_files()
        print(f"created vault {name}")

    def reset(self):
        self.snapshot("before clean")
        counts = {f: sum(1 for p in (self.root / f).rglob("*") if p.is_file()) for f in ("inbox", "sources", "kb")}
        for f in ("inbox", "sources", "kb"):
            shutil.rmtree(self.root / f, ignore_errors=True)
        (self.state / "pending.json").unlink(missing_ok=True)
        self.base_files()
        print(json.dumps({"removed": counts}))

    # ---------- snapshots ----------

    def snapshots(self):
        base = self.state / "snapshots"
        return sorted(p for p in base.iterdir() if p.is_dir()) if base.exists() else []

    def snapshot(self, label):
        dest = self.state / "snapshots" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        for f in ("inbox", "sources", "kb"):
            if (self.root / f).exists():
                shutil.copytree(self.root / f, dest / f)
        if (self.state / "pending.json").exists():
            shutil.copy2(self.state / "pending.json", dest / "pending.json")
        write(dest / "meta.json", json.dumps({"label": label, "at": datetime.now().isoformat(timespec="seconds"),
                                             "ts": datetime.now().timestamp()}))
        for old in self.snapshots()[:-KEEP_SNAPSHOTS]:
            shutil.rmtree(old, ignore_errors=True)
        print(f"snapshot saved: {label}")

    def undo(self, dry_run):
        snaps = self.snapshots()
        if not snaps:
            sys.exit("no snapshot to restore")
        snap = snaps[-1]
        meta = json.loads(read(snap / "meta.json"))
        taken = meta["ts"]
        changed = sorted(self.rel(p) for p in (self.root / "kb").rglob("*")
                         if p.is_file() and p.stat().st_mtime > taken)
        captured = sorted(self.rel(p) for p in (self.root / "sources").rglob("*")
                          if p.is_file() and not (snap / self.rel(p)).exists())
        if dry_run:
            print(json.dumps({"label": meta["label"], "at": meta["at"], "kb_files_reverted": changed,
                              "sources_removed": captured}, ensure_ascii=False))
            return
        # Notes captured after the snapshot are kept: their blocks are appended to the restored inbox.
        newer = {p.name: p.read_bytes() for p in (self.root / "inbox").glob("*") if p.is_file()} \
            if (self.root / "inbox").exists() else {}
        for f in ("inbox", "sources", "kb"):
            shutil.rmtree(self.root / f, ignore_errors=True)
            if (snap / f).exists():
                shutil.copytree(snap / f, self.root / f)
        (self.root / "inbox").mkdir(exist_ok=True)
        for name, data in newer.items():
            target = self.root / "inbox" / name
            if not target.exists():
                target.write_bytes(data)
            elif target.read_bytes() != data:
                if NOTE_FILE_RE.match(name):
                    old = target.read_bytes()
                    target.write_bytes(old + (b"" if old.endswith(b"\n") else b"\n") + b"\n" + data)
                else:
                    target.with_name(target.stem + "-new" + target.suffix).write_bytes(data)
        pending = self.state / "pending.json"
        pending.unlink(missing_ok=True)
        if (snap / "pending.json").exists():
            shutil.copy2(snap / "pending.json", pending)
        shutil.rmtree(snap)
        print(json.dumps({"restored": meta["label"], "at": meta["at"]}, ensure_ascii=False))

    # ---------- capture ----------

    def pending(self):
        p = self.state / "pending.json"
        return json.loads(read(p)) if p.exists() else []

    def set_pending(self, items):
        p = self.state / "pending.json"
        if items:
            write(p, json.dumps(items, ensure_ascii=False, indent=1))
        else:
            p.unlink(missing_ok=True)

    def free_name(self, stem, ext):
        taken = {p.stem for p in self.root.joinpath("sources").rglob("*")} | \
                {p.stem for p in self.root.joinpath("kb").rglob("*.md")}
        name = stem
        if name in taken:
            name = f"{stem}-{datetime.now():%H%M}"
        n = 2
        while name in taken:
            name, n = f"{stem}-{datetime.now():%H%M}-{n}", n + 1
        return name + ext

    @staticmethod
    def frontmatter(kind, title, day, origin):
        return f"---\nkind: {kind}\ntitle: {title}\ndate: {day}\norigin: {origin}\ningested: {today()}\n---\n\n"

    def copy_verbatim(self, dest, header, original):
        text = original.decode("utf-8")
        write(dest, header + text)
        if dest.read_bytes() != (header + text).encode("utf-8"):
            sys.exit(f"verbatim check failed for {self.rel(dest)}")

    def capture_one(self, path, move):
        name = path.name
        m = NOTE_FILE_RE.match(name) if move else None
        if m:
            dest = self.root / "sources/notes" / self.free_name(f"{m.group(1)}-notes", ".md")
            self.copy_verbatim(dest, self.frontmatter("note", f"{self.labels()['notes']} {m.group(1)}",
                                                      m.group(1), f"inbox/{name}"), path.read_bytes())
            item = {"source": self.rel(dest), "kind": "note"}
        else:
            day = path.stem[:10] if DATED_RE.match(path.stem) else \
                datetime.fromtimestamp(path.stat().st_mtime).date().isoformat()
            stem = slug(path.stem) if DATED_RE.match(path.stem) else f"{day}-{slug(path.stem)}"
            origin = f"inbox/{name}" if move else str(path.resolve())
            header = self.frontmatter("file", path.stem, day, origin)
            ext = path.suffix.lower()
            converted = to_markdown(path) if ext in CONVERT_EXT else None
            if ext in TEXT_EXT:
                dest = self.root / "sources/files" / self.free_name(stem, ".md")
                self.copy_verbatim(dest, header, path.read_bytes())
                item = {"source": self.rel(dest), "kind": "file"}
            elif converted:
                dest = self.root / "sources/files" / self.free_name(stem, ".md")
                self.copy_verbatim(dest, header, converted.encode("utf-8"))
                item = {"source": self.rel(dest), "kind": "file", "converted_from": name}
            else:
                dest_name = self.free_name(stem, ext)
                dest = self.root / "sources/files" / dest_name
                shutil.copy2(path, dest)
                if dest.read_bytes() != path.read_bytes():
                    sys.exit(f"copy check failed for {self.rel(dest)}")
                companion = dest.with_suffix(".md")
                ref = f"![{path.stem}]({dest_name})" if ext in IMAGE_EXT else f"[{name}]({dest_name})"
                write(companion, header + ref + "\n\n")
                item = {"source": self.rel(companion), "kind": "file", "original": self.rel(dest),
                        "needs": "summary below the link of what the original covers; the original stays the source"}
        if move:
            path.unlink()
        return item

    def link(self, url, note):
        """A link saved as a source without opening it; it is read when a question needs it."""
        from urllib.parse import urlparse
        u = urlparse(url)
        if u.scheme not in ("http", "https") or not u.netloc:
            sys.exit(f"not a web link: {url}")
        stem = f"{today()}-{slug(u.netloc.split('.')[0] + ' ' + u.path)[:50]}"
        dest = self.root / "sources/links" / self.free_name(stem, ".md")
        body = url + "\n" + (f"\n{note}\n" if note else "")
        self.copy_verbatim(dest, self.frontmatter("link", url, today(), url), body.encode("utf-8"))
        item = {"source": self.rel(dest), "kind": "link"}
        self.set_pending(self.pending() + [item])
        print(json.dumps({"captured": [item]}, ensure_ascii=False))

    def capture(self, file):
        if file:
            items = [self.capture_one(Path(file), move=False)]
        else:
            inbox = self.root / "inbox"
            files = sorted(p for p in inbox.iterdir() if p.is_file()) if inbox.exists() else []
            items = [self.capture_one(p, move=True) for p in files]
        self.set_pending(self.pending() + items)
        print(json.dumps({"captured": items, "pending_total": len(self.pending())}, ensure_ascii=False, indent=1))

    # ---------- validate ----------

    def validate(self):
        errors, warnings = [], []
        kb_files = [p for p in self.files("kb")]
        src_files = [p for p in self.files("sources")]
        stems = {}
        for p in kb_files + src_files:
            stems.setdefault(p.stem, []).append(self.rel(p))
        for s, paths in stems.items():
            if len(paths) > 1:
                errors.append(f"{paths[0]}: name '{s}' is not unique: {', '.join(paths)}")
        pages = {p.stem for p in kb_files}
        sources = {p.stem for p in src_files}
        known = pages | sources
        folder_type = {f: t for t, f in ASPECTS} | {a["folder"]: a["type"] for a in self.extra_aspects()}
        for d in sorted(p for p in (self.root / "kb").iterdir() if p.is_dir()):
            if d.name not in folder_type and d.name != "briefs":
                errors.append(f"kb/{d.name}/: not an aspect; add it under '## Extra aspects' in CLAUDE.md")

        for p in src_files:
            meta, _ = split_frontmatter(read(p))
            for key in ("kind", "title", "date", "origin", "ingested"):
                if not meta.get(key):
                    errors.append(f"{self.rel(p)}: source frontmatter has no '{key}'")

        index = self.root / "kb/index.md"
        listed = set(links(read(index))) if index.exists() else set()
        for name in listed - pages:
            errors.append(f"kb/index.md: lists [[{name}]] but there is no such page")

        for p in kb_files:
            rel = self.rel(p)
            if rel == "kb/index.md":
                continue
            text = read(p)
            meta, body = split_frontmatter(text)
            offset = text[:len(text) - len(body)].count("\n")
            is_brief = rel.startswith("kb/briefs/")
            if not is_brief and p.stem not in listed:
                errors.append(f"{rel}: page is not listed in kb/index.md")
            folder = rel.split("/")[1] if rel.count("/") >= 2 else None
            want = folder_type.get(folder)
            if want and meta.get("type") != want:
                errors.append(f"{rel}: type is '{meta.get('type')}', the folder needs '{want}'")
            if want or rel in ("kb/glossary.md", "kb/actions.md"):
                if not meta.get("summary"):
                    errors.append(f"{rel}: no summary in frontmatter")
                if not meta.get("updated"):
                    warnings.append(f"{rel}: no updated date in frontmatter")
            if want == "issue":
                if meta.get("status") not in ("open", "resolved"):
                    errors.append(f"{rel}: issue status must be open or resolved")
                if meta.get("severity") not in ("high", "medium", "low"):
                    errors.append(f"{rel}: issue severity must be high, medium or low")

            in_rel = False
            fenced = False
            for i, raw in enumerate(body.split("\n"), start=offset + 1):
                if raw.lstrip().startswith(("```", "~~~")):
                    fenced = not fenced
                    continue
                if fenced:
                    continue
                line = re.sub(r"`[^`\n]*`", "", raw)
                if re.match(r"^#{1,6}\s", line):
                    in_rel = bool(re.match(r"^##\s+Relations\s*$", line))
                    continue
                where = f"{rel}:{i}"
                for target in links(line):
                    if target not in known:
                        errors.append(f"{where}: [[{target}]] does not exist")
                for m in SRC_RE.finditer(line):
                    targets = links(re.sub(r"page:\s*\[\[[^\]]*\]\]", "", m.group(1)))
                    if not targets:
                        errors.append(f"{where}: (src: ...) has no [[source]] link")
                    for t in targets:
                        if t in pages and t not in sources:
                            errors.append(f"{where}: src [[{t}]] is a KB page, not a source")
                for m in IMG_RE.finditer(line):
                    target = m.group(2)
                    if not re.match(r"^[a-z]+:", target) and not (p.parent / target).resolve().exists():
                        errors.append(f"{where}: image {target} not found")
                is_item = re.match(r"^\s*[-*]\s+\S", line)
                if in_rel:
                    if is_item and not REL_RE.match(line):
                        errors.append(f"{where}: relation must be one of {', '.join(RELATIONS)}: '{raw.strip()}'")
                    continue
                if rel == "kb/actions.md":
                    if is_item and not ACTION_RE.match(line):
                        errors.append(f"{where}: action must start with '- [ ]' or '- [x]'")
                    m = ACTION_RE.match(line)
                    if m:
                        if not SRC_RE.search(line):
                            errors.append(f"{where}: action has no (src: ...)")
                        if m.group(1) != " " and not re.search(r"done:\s*\d{4}-\d{2}-\d{2}", line):
                            errors.append(f"{where}: done action has no 'done: YYYY-MM-DD'")
                        for key in ("due", "done"):
                            for v in re.findall(rf"{key}:\s*([^,)]*)", line):
                                if not re.match(r"^\d{4}-\d{2}-\d{2}$", v.strip()):
                                    errors.append(f"{where}: {key} must be YYYY-MM-DD, got '{v.strip()}'")
                    continue
                if want and is_item and not SRC_RE.search(line) and not REL_RE.match(line) \
                        and not re.match(r"^\s{2,}", raw):
                    warnings.append(f"{where}: list line has no (src: ...): '{raw.strip()[:80]}'")
                if want and re.search(r"\(src:[^)]*\(", raw):
                    errors.append(f"{where}: parentheses inside (src: ...)")
        for item in self.pending():
            if not (self.root / item["source"]).exists():
                errors.append(f".kb/pending.json: {item['source']} does not exist")
        return errors, warnings

    # ---------- stats and status ----------

    def stats(self):
        d = self.data()
        rel_in = {}
        for p in d["pages"]:
            for r in p["rels"]:
                rel_in.setdefault(r["to"], []).append(r["relation"])
        out = {"aspects": {}, "no_owner": [], "thin_pages": [], "issues_nobody_knows": []}
        for t in [t for t, _ in ASPECTS] + [a["type"] for a in self.extra_aspects()]:
            ps = [p for p in d["pages"] if p["type"] == t]
            out["aspects"][t] = {"pages": len(ps), "facts": sum(len(p["facts"]) for p in ps)}
        for p in d["pages"]:
            owners = [r for r in p["rels"] if r["relation"] == "owner"]
            if p["type"] in ("system", "process") and not owners:
                out["no_owner"].append(p["id"])
            if p["type"] not in ("reference",) and len(p["facts"]) < 2:
                out["thin_pages"].append(p["id"])
            if p["type"] == "issue" and p["status"] != "resolved" and not owners and "knows" not in rel_in.get(p["id"], []):
                out["issues_nobody_knows"].append(p["id"])
        return out

    def review(self):
        """For each pending source, every line in kb/ that cites it, for checking against the source."""
        out = []
        for item in self.pending():
            stem = Path(item["source"]).stem
            out += [f"## {item['source']}" + (f"  (original: {item['original']})" if item.get("original") else ""), ""]
            cited = 0
            for p in self.files("kb"):
                for i, line in enumerate(read(p).split("\n"), start=1):
                    m = SRC_RE.search(line)
                    if m and stem in links(m.group(1)):
                        out.append(f"- {self.rel(p)}:{i}: {line.strip()}")
                        cited += 1
            out += ["- (nothing in kb/ cites this source)"] if not cited else []
            out.append("")
        return "\n".join(out)

    def status(self):
        inbox = self.root / "inbox"
        n_inbox = sum(1 for p in inbox.iterdir() if p.is_file() and not NOTE_FILE_RE.match(p.name)) if inbox.exists() else 0
        for p in inbox.glob("*.md") if inbox.exists() else []:
            if NOTE_FILE_RE.match(p.name):
                n_inbox += len(re.findall(r"^## \d{1,2}:\d{2}", read(p), re.M))
        d = self.data()
        t = today()
        open_actions = [a for a in d["actions"] if not a["done"]]
        return {
            "kb": d["kb"], "inbox": n_inbox, "pending": len(self.pending()),
            "overdue": [a["text"] for a in open_actions if a["due"] and a["due"] < t],
            "due_today": [a["text"] for a in open_actions if a["due"] == t],
            "open_actions": len(open_actions),
            "brief_today": any(b["date"] == t for b in d["briefs"]),
        }

    def status_message(self, s):
        vi = self.lang() == "vi"
        parts = []
        if s["inbox"]:
            parts.append(f"inbox có {s['inbox']} mục chưa xử lý" if vi else f"{s['inbox']} unprocessed inbox items")
        if s["pending"]:
            parts.append(f"{s['pending']} nguồn chưa nạp xong vào KB" if vi else f"{s['pending']} sources not fully merged")
        if s["overdue"]:
            parts.append(f"{len(s['overdue'])} việc quá hạn" if vi else f"{len(s['overdue'])} overdue actions")
        if s["due_today"]:
            parts.append(f"{len(s['due_today'])} việc đến hạn hôm nay" if vi else f"{len(s['due_today'])} actions due today")
        if not s["brief_today"]:
            parts.append("chưa có brief hôm nay" if vi else "no brief for today yet")
        return f"KB {s['kb']}: " + ", ".join(parts) if parts else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["init", "reset", "snapshot", "undo", "capture", "link", "pending", "review",
                                        "validate", "done", "stats", "status"])
    ap.add_argument("--vault", default=".")
    ap.add_argument("--name")
    ap.add_argument("--lang", choices=["vi", "en"], default="vi")
    ap.add_argument("--label", default="manual")
    ap.add_argument("--file")
    ap.add_argument("--url")
    ap.add_argument("--note", default="")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--hook", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    kb = KB(Path(args.vault))
    if args.command == "init":
        if not args.name:
            sys.exit("--name is required")
        return kb.init(args.name, args.lang)
    if not (kb.root / "kb/index.md").exists():
        if args.hook:
            return
        sys.exit(f"not a KB vault: {kb.root}")

    if args.command == "reset":
        kb.reset()
    elif args.command == "snapshot":
        kb.snapshot(args.label)
    elif args.command == "undo":
        kb.undo(args.dry_run)
    elif args.command == "capture":
        kb.capture(args.file)
    elif args.command == "link":
        kb.link(args.url or "", args.note)
    elif args.command == "review":
        print(kb.review())
    elif args.command == "pending":
        print(json.dumps(kb.pending(), ensure_ascii=False, indent=1))
    elif args.command in ("validate", "done"):
        errors, warnings = kb.validate()
        for e in errors:
            print("ERROR " + e)
        for w in warnings:
            print("WARN  " + w)
        if errors:
            sys.exit(1)
        if args.command == "done":
            kb.set_pending([])
            print("ok, pending cleared")
        else:
            print("ok")
    elif args.command == "stats":
        print(json.dumps(kb.stats(), ensure_ascii=False, indent=1))
    elif args.command == "status":
        s = kb.status()
        if args.hook:
            msg = kb.status_message(s)
            if msg:
                print(json.dumps({"systemMessage": msg, "hookSpecificOutput": {
                    "hookEventName": "SessionStart", "additionalContext": msg}}, ensure_ascii=False))
        else:
            print(json.dumps(s, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
