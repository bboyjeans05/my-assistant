"""Local dashboard for a KB vault.

Parses the vault on every request, so the page always shows the files as they are,
and serves it to index.html. Standard library only; listens on 127.0.0.1.

    python server.py --vault <folder> [--port 8765] [--open]
"""
import argparse
import json
import mimetypes
import re
import sys
import webbrowser
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlparse

HERE = Path(__file__).resolve().parent
RELATIONS = ("owner", "depends_on", "part_of", "affects", "knows", "related")
LINK_RE = re.compile(r"\[\[([^\]|#]+)(?:[#|][^\]]*)?\]\]")
SRC_RE = re.compile(r"\(src:([^)]*)\)")
CODE_RE = re.compile(r"`[^`\n]*`")
FACT_RE = re.compile(r"^\s*[-*]\s+(.*\(src:[^)]*\).*)$")
REL_RE = re.compile(r"^\s*[-*]\s+(" + "|".join(RELATIONS) + r")\s*:\s*(.*)$")
ACTION_RE = re.compile(r"^\s*[-*]\s+\[([ xX])\]\s+(.+)$")
IMG_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")
LOCAL_LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)\)")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}")
KB_NAME_RE = re.compile(r"^\s*-\s*KB name:\s*(\S+)", re.M)
EXTRA_ASPECT_RE = re.compile(r"^\s*-\s*([a-z0-9][a-z0-9-]*):\s*(.+?)\s+-\s+(.+)$")


def read(path):
    return path.read_text(encoding="utf-8", errors="replace").replace("\r", "")


def split_frontmatter(text):
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return {}, text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            meta = {}
            for line in lines[1:i]:
                m = re.match(r"^([A-Za-z_][\w-]*)\s*:(.*)$", line)
                if m:
                    meta[m.group(1)] = re.sub(r"\s+#.*$", "", m.group(2)).strip().strip("\"'")
            return meta, "\n".join(lines[i + 1:]).lstrip("\n")
    return {}, text


def as_date(value):
    return value[:10] if value and DATE_RE.match(value) else None


def links(text):
    return list(dict.fromkeys(m.strip() for m in LINK_RE.findall(text or "")))


def plain_lines(body):
    """Lines outside fenced code blocks, with inline code removed."""
    fenced = False
    for line in body.split("\n"):
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
            continue
        if not fenced:
            yield CODE_RE.sub("", line)


class Vault:
    def __init__(self, root):
        self.root = root.resolve()

    def rel(self, path):
        return path.resolve().relative_to(self.root).as_posix()

    def name(self):
        claude_md = self.root / "CLAUDE.md"
        m = KB_NAME_RE.search(read(claude_md)) if claude_md.exists() else None
        return m.group(1) if m else self.root.name

    def extra_aspects(self):
        """Aspects the vault added to the project map, from the "## Extra aspects" section of CLAUDE.md."""
        claude_md = self.root / "CLAUDE.md"
        if not claude_md.exists():
            return []
        section = re.split(r"^## Extra aspects\s*$", read(claude_md), maxsplit=1, flags=re.M)
        if len(section) < 2:
            return []
        out = []
        for line in re.split(r"^## ", section[1], maxsplit=1, flags=re.M)[0].split("\n"):
            m = EXTRA_ASPECT_RE.match(line)
            if m:
                out.append({"type": m.group(1), "folder": m.group(1), "label": m.group(2), "holds": m.group(3)})
        return out

    def files(self, folder):
        base = self.root / folder
        return sorted(base.rglob("*.md")) if base.exists() else []

    def data(self):
        sources = []
        for p in self.files("sources"):
            meta, _ = split_frontmatter(read(p))
            sources.append({
                "id": p.stem, "path": self.rel(p),
                "kind": meta.get("kind") or p.parent.name.rstrip("s"),
                "title": meta.get("title") or p.stem,
                "date": as_date(meta.get("date")), "ingested": as_date(meta.get("ingested")),
                "origin": meta.get("origin", ""),
            })

        pages, actions, briefs = [], [], []
        for p in self.files("kb"):
            path = self.rel(p)
            if path == "kb/index.md":
                continue
            meta, body = split_frontmatter(read(p))
            if path.startswith("kb/briefs/"):
                briefs.append({"date": as_date(meta.get("date")) or as_date(p.stem), "path": path})
            elif path == "kb/actions.md":
                actions = self.parse_actions(body)
            else:
                pages.append(self.parse_page(p.stem, path, meta, body))

        briefs = sorted((b for b in briefs if b["date"]), key=lambda b: b["date"], reverse=True)
        return {"kb": self.name(), "pages": pages, "sources": sources, "actions": actions, "briefs": briefs,
                "extra_aspects": self.extra_aspects()}

    @staticmethod
    def parse_page(stem, path, meta, body):
        facts, rels, refs = [], [], []
        for line in plain_lines(body):
            m = FACT_RE.match(line)
            if m:
                src = SRC_RE.search(m.group(1))
                facts.append({"text": SRC_RE.sub("", m.group(1)).strip(), "sources": links(src.group(1)) if src else []})
                continue
            m = REL_RE.match(line)
            if m:
                rels += [{"relation": m.group(1), "to": t} for t in links(m.group(2)) if t != stem]
                continue
            refs += links(SRC_RE.sub("", line))
        cites = list(dict.fromkeys(s for m in SRC_RE.finditer(body) for s in links(m.group(1))))
        return {
            "id": stem, "path": path, "type": meta.get("type") or "reference",
            "summary": meta.get("summary", ""), "updated": as_date(meta.get("updated")),
            "status": meta.get("status") or None, "severity": meta.get("severity") or None,
            "facts": facts, "rels": rels, "refs": [r for r in dict.fromkeys(refs) if r != stem], "cites": cites,
        }

    @staticmethod
    def action_lines(body):
        """(raw line, line without inline code) for every action line outside fenced code."""
        fenced = False
        for raw in body.split("\n"):
            if raw.lstrip().startswith(("```", "~~~")):
                fenced = not fenced
                continue
            line = CODE_RE.sub("", raw)
            if not fenced and ACTION_RE.match(line):
                yield raw, line

    @classmethod
    def parse_actions(cls, body):
        actions = []
        for raw, line in cls.action_lines(body):
            m = ACTION_RE.match(line)
            meta_part = (SRC_RE.search(m.group(2)) or [None, ""])[1] or ""
            page = re.search(r"page:\s*\[\[([^\]|#]+)", meta_part)
            due = re.search(r"due:\s*(\d{4}-\d{2}-\d{2})", meta_part)
            done = re.search(r"done:\s*(\d{4}-\d{2}-\d{2})", meta_part)
            actions.append({
                "text": SRC_RE.sub("", m.group(2)).strip(), "done": m.group(1) != " ",
                "page": page.group(1).strip() if page else None,
                "due": due.group(1) if due else None, "done_on": done.group(1) if done else None,
                "sources": [s for s in links(re.sub(r"page:\s*\[\[[^\]]*\]\]", "", meta_part))],
                "line": raw,
            })
        return actions

    def set_action(self, line, done):
        """Tick or untick the action whose line in kb/actions.md is exactly `line`."""
        path = self.root / "kb" / "actions.md"
        with open(path, encoding="utf-8", newline="") as f:
            text = f.read()
        nl = "\r\n" if "\r\n" in text else "\n"
        lines = text.split(nl)
        if lines.count(line) != 1:
            return False
        if done:
            new = re.sub(r"^(\s*[-*]\s+)\[ \]", r"\1[x]", line, count=1)
            stamp = f"done: {date.today().isoformat()}"
            srcs = list(SRC_RE.finditer(new))
            new = new[:srcs[-1].end() - 1] + f", {stamp})" + new[srcs[-1].end():] if srcs else f"{new} ({stamp})"
        else:
            new = re.sub(r"^(\s*[-*]\s+)\[[xX]\]", r"\1[ ]", line, count=1)
            new = re.sub(r",\s*done:\s*\d{4}-\d{2}-\d{2}", "", new)
            new = re.sub(r"\s*\(done:\s*\d{4}-\d{2}-\d{2}\)", "", new)
        lines[lines.index(line)] = new
        text = nl.join(lines)
        text = re.sub(r"^updated:.*$", f"updated: {date.today().isoformat()}", text, count=1, flags=re.M)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
        return True

    def body(self, folder, stem):
        for p in self.files(folder):
            if p.stem == stem:
                _, body = split_frontmatter(read(p))
                return self.rewrite_images(p, body)
        return None

    def brief(self, day):
        for p in self.files("kb/briefs"):
            meta, body = split_frontmatter(read(p))
            if (as_date(meta.get("date")) or as_date(p.stem)) == day:
                return self.rewrite_images(p, body)
        return None

    def rewrite_images(self, file, body):
        def to_url(m):
            target = m.group(3)
            if re.match(r"^[a-z]+:", target) or target.startswith(("#", "/")):
                return m.group(0)
            resolved = (file.parent / unquote(target)).resolve()
            if not resolved.is_relative_to(self.root) or not resolved.exists():
                return m.group(0)
            return f"{m.group(1)}[{m.group(2)}](/files/{quote(self.rel(resolved))})"
        return LOCAL_LINK_RE.sub(to_url, body)

    def file(self, rel_path):
        path = (self.root / unquote(rel_path)).resolve()
        allowed = (self.root / "sources", self.root / "kb")
        if path.is_file() and any(path.is_relative_to(a.resolve()) for a in allowed):
            return path
        return None


class Handler(BaseHTTPRequestHandler):
    vault = None

    def log_message(self, *args):
        pass

    def send(self, status, body, content_type):
        payload = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def json(self, value, status=200):
        self.send(status, json.dumps(value, ensure_ascii=False), "application/json; charset=utf-8")

    def do_GET(self):
        path = urlparse(self.path).path
        v = self.vault
        if path in ("/", "/index.html"):
            return self.send(200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
        if path == "/api/ping":
            return self.json({"kb": v.name(), "vault": str(v.root)})
        if path == "/api/data":
            return self.json(v.data())
        for prefix, getter in (("/api/page/", lambda s: v.body("kb", s)),
                               ("/api/source/", lambda s: v.body("sources", s)),
                               ("/api/brief/", v.brief)):
            if path.startswith(prefix):
                body = getter(unquote(path[len(prefix):]))
                return self.json({"body": body}) if body is not None else self.json({"error": "not found"}, 404)
        if path.startswith("/files/"):
            f = v.file(path[len("/files/"):])
            if f:
                return self.send(200, f.read_bytes(), mimetypes.guess_type(f.name)[0] or "application/octet-stream")
        self.send(404, "not found", "text/plain; charset=utf-8")

    def do_POST(self):
        # JSON only: a cross-site form cannot send it, and a cross-site fetch is stopped by the missing CORS headers.
        if urlparse(self.path).path != "/api/action" or not self.headers.get("Content-Type", "").startswith("application/json"):
            return self.json({"error": "not found"}, 404)
        try:
            req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            ok = self.vault.set_action(req["line"], bool(req["done"]))
        except (ValueError, KeyError, TypeError):
            return self.json({"error": "bad request"}, 400)
        return self.json({"ok": True}) if ok else self.json({"error": "action changed, reload"}, 409)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault", default=".")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--open", action="store_true")
    args = ap.parse_args()

    root = Path(args.vault)
    if not (root / "kb" / "index.md").exists():
        sys.exit(f"not a KB vault: {root.resolve()}")
    Handler.vault = Vault(root)
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    except OSError:
        sys.exit(f"port {args.port} is in use")
    url = f"http://127.0.0.1:{args.port}/"
    print(f"KB dashboard for {Handler.vault.name()} at {url}", flush=True)
    if args.open:
        webbrowser.open(url)
    server.serve_forever()


if __name__ == "__main__":
    main()
