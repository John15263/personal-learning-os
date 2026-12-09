#!/usr/bin/env -S uv run --quiet --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pypdf>=4", "pyyaml>=6"]
# ///
"""向 Gemini Notebook（原 NotebookLM）提问，并把答案的出处落到 DEVONthink 里那本书的具体页面。

Personal Learning OS 的备课室查证工具（PLAYBOOK 第 3.1 节）。放在学习项目沙箱的 tools/ 目录下使用。

一次 ask 做四件事：
  1. 用 notebooklm 命令行提问（约 70 秒），拿到答案和每条出处的原文片段；
  2. 按文件名在 DEVONthink 里找到同一本书（只读查询，不改库）；
  3. 在书的文字里定位每条出处和答案里的每句英文引句，得到物理页码；
     引句是大模型写的，找不到就标「未找到」，不能当原文用；
  4. 生成 x-devonthink-item://…?page=…&search=… 链接，可直接带高亮打开。

用法：
  tools/nb_cite.py ask "骑乘下位为什么要先侧躺？"          # 提问并列出出处
  tools/nb_cite.py ask "……" --open 1                      # 顺手打开第 1 条出处
  tools/nb_cite.py ask "……" --json                        # 给程序或 AI 读
  tools/nb_cite.py open 3                                  # 打开上一次结果的第 3 条出处
  tools/nb_cite.py open q2                                 # 打开上一次结果的第 2 句引句
  tools/nb_cite.py find "flat on your back" --open         # 不提问，直接在书里找一句话（几秒）
  tools/nb_cite.py books                                   # 查看笔记本来源与 DEVONthink 的对应
  tools/nb_cite.py books --refresh                         # 笔记本或库里的书有变动后重建对应表

配置（从项目根目录 AGENTS.md 第 0 节的 yaml 读取，也可用环境变量或命令行参数覆盖）：
  bindings.notebooklm.notebook_id        笔记本 ID（没有就从 notebook_url 里取）  NB_CITE_NOTEBOOK / --notebook
  bindings.devonthink.source_databases   书所在的 DEVONthink 数据库，可多个        NB_CITE_DT_DATABASES / --database
  bindings.devonthink.database           没写 source_databases 时用这一个

前置条件：macOS、DEVONthink 已打开并加载了上述数据库、uv、已登录的 notebooklm 命令行（notebooklm-py）。
两边的书必须同名：上传到笔记本的文件名 = DEVONthink 里的文件名。PDF 必须有文字（扫描版先 OCR）。

注意：
  - 绝不使用 notebooklm ask --new，它会删掉笔记本在服务器上的整段对话。
  - DEVONthink 数据库只读：本脚本只读书的文件、只发查询，不写入任何东西。
  - 链接必须用系统的 open 命令打开；DEVONthink MCP 的 open_record 会丢掉页码和高亮参数。
  - 页码是 PDF 物理页（DEVONthink 显示的页码），不是书上印的页码。
  - DEVONthink 里标了「排除 AI 访问」的数据库和记录会被跳过。
  - 中文、日文书的定位只做过合成文字测试，没有用真实书籍验证过高亮。
"""

from __future__ import annotations

import argparse
import bisect
import json
import os
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from urllib.parse import quote as urlquote

NOTEBOOK = ""  # 由 load_config() 填入
DT_DATABASES: list[str] = []
NOTEBOOKLM = os.environ.get("NB_CITE_CLI", str(Path.home() / ".local/bin/notebooklm"))
CACHE = Path(os.environ.get("NB_CITE_CACHE", str(Path.home() / ".cache/nb_cite")))
ASK_TIMEOUT = 600

QUOTE_REQUEST = (
    "\n\n回答要求：每个要点后面，用双引号给出一句支持它的原文引句"
    "（保持来源原文的语言，逐字照抄，不翻译、不改写、不用省略号；"
    "英文 8–25 个词，中文或日文 15–40 个字）。来源里没有依据的内容不要写。"
)

# 出处片段与书页文字的重合度达到这个比例才算定位成功
PASSAGE_MIN_SCORE = 0.5
# 引句不能逐字找到时，重合度达到这个比例算「近似」
QUOTE_FUZZY_SCORE = 0.7


def die(msg: str) -> None:
    print(f"错误：{msg}", file=sys.stderr)
    sys.exit(1)


def note(msg: str) -> None:
    print(msg, file=sys.stderr)


# ---------------------------------------------------------------- 配置

UUID_RE = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")


def find_agents_md() -> Path | None:
    """项目根目录的 AGENTS.md：先看脚本所在 tools/ 的上一级，再从当前目录往上找。"""
    here = Path(__file__).resolve().parent
    for d in [here.parent, Path.cwd(), *Path.cwd().parents]:
        f = d / "AGENTS.md"
        if f.exists():
            return f
    return None


def filled(v) -> str:
    """配置值是否真的填了（空串和 <占位符> 都算没填）。"""
    v = str(v or "").strip()
    return "" if not v or v.startswith("<") else v


def load_config(a: argparse.Namespace) -> None:
    global NOTEBOOK, DT_DATABASES
    bindings: dict = {}
    agents = find_agents_md()
    if agents:
        m = re.search(r"```ya?ml\n(.*?)```", agents.read_text(), re.S)
        if m:
            import yaml

            try:
                bindings = (yaml.safe_load(m.group(1)) or {}).get("bindings") or {}
            except yaml.YAMLError as e:
                note(f"提示：{agents} 第 0 节的 yaml 解析失败（{str(e)[:80]}），改用环境变量或参数")
    nb = bindings.get("notebooklm") or {}
    dt = bindings.get("devonthink") or {}

    url_id = UUID_RE.search(str(nb.get("notebook_url") or ""))
    NOTEBOOK = (a.notebook or os.environ.get("NB_CITE_NOTEBOOK")
                or filled(nb.get("notebook_id")) or (url_id.group(0) if url_id else ""))
    if not NOTEBOOK:
        die("不知道该问哪个笔记本。请在 AGENTS.md 第 0 节填写 bindings.notebooklm.notebook_id，"
            "或用 --notebook / 环境变量 NB_CITE_NOTEBOOK 指定（ID 可用 `notebooklm list` 查看）")

    dbs = a.database or [d for d in os.environ.get("NB_CITE_DT_DATABASES", "").split(",") if d.strip()]
    if not dbs:
        src = dt.get("source_databases") or []
        dbs = [filled(d) for d in ([src] if isinstance(src, str) else src)]
        dbs = [d for d in dbs if d] or [filled(dt.get("database"))]
    DT_DATABASES = [d.strip() for d in dbs if d and d.strip()]
    if not DT_DATABASES:
        die("不知道书在哪个 DEVONthink 数据库。请在 AGENTS.md 第 0 节填写 bindings.devonthink.source_databases"
            "（或 database），或用 --database / 环境变量 NB_CITE_DT_DATABASES 指定")


def nb_cache() -> Path:
    """按笔记本分开存放的缓存目录（对应表、上一次提问结果）。"""
    return CACHE / NOTEBOOK


# ---------------------------------------------------------------- 笔记本


def run_notebooklm(args: list[str], timeout: int = 120) -> dict:
    cmd = [NOTEBOOKLM, *args, "-n", NOTEBOOK, "--json"]
    if "--new" in cmd:
        die("禁止使用 --new（会删除笔记本的服务器端对话）")
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except FileNotFoundError:
        die(f"找不到 notebooklm 命令：{NOTEBOOKLM}（安装：uv tool install notebooklm-py，然后 notebooklm login；"
            "装在别处时用环境变量 NB_CITE_CLI 指定路径）")
    except subprocess.TimeoutExpired:
        die(f"notebooklm {args[0]} 超过 {timeout} 秒没有返回")
    out = p.stdout.strip()
    start = out.find("{")
    if p.returncode != 0 or start < 0:
        die(f"notebooklm {' '.join(args[:2])} 失败：{(p.stderr or out).strip()[:500]}")
    try:
        return json.loads(out[start:])
    except json.JSONDecodeError:
        die(f"notebooklm 返回的不是 JSON：{out[:300]}")
    return {}


def notebook_sources() -> list[dict]:
    return run_notebooklm(["source", "list"]).get("sources", [])


# ---------------------------------------------------------------- DEVONthink（只读）

LOOKUP_SCRIPT = """
on run argv
    set sep to character id 9
    set nl to character id 10
    set out to ""
    set dbNames to paragraphs of (item 1 of argv)
    tell application id "DNtp"
        repeat with dbItem in dbNames
            set dbName to dbItem as string
            if not (exists database dbName) then
                set out to out & "!missing" & sep & dbName & nl
            else
                set db to database dbName
                set skipDb to false
                try
                    set skipDb to (exclude from chat of db)
                end try
                if skipDb then
                    set out to out & "!excluded" & sep & dbName & nl
                else
                    repeat with i from 2 to count of argv
                        set fn to item i of argv
                        set recs to lookup records with file fn in db
                        repeat with r in recs
                            set skipRec to false
                            try
                                set skipRec to (exclude from chat of r)
                            end try
                            if not skipRec then
                                set out to out & fn & sep & (uuid of r) & sep & (location of r) & sep & (path of r) & sep & dbName & nl
                            end if
                        end repeat
                    end repeat
                end if
            end if
        end repeat
    end tell
    return out
end run
"""


def devonthink_lookup(filenames: list[str]) -> dict[str, list[dict]]:
    """按文件名查 DEVONthink 记录（只读）。废纸篓里的、标了「排除 AI 访问」的都不算。"""
    if not filenames:
        return {}
    if sys.platform != "darwin":
        die("定位到 DEVONthink 需要 macOS")
    p = subprocess.run(
        ["osascript", "-e", LOOKUP_SCRIPT, "\n".join(DT_DATABASES), *filenames],
        capture_output=True, text=True, timeout=180,
    )
    if p.returncode != 0:
        die(f"查询 DEVONthink 失败（DEVONthink 是否已打开？）：{p.stderr.strip()[:300]}")
    found: dict[str, list[dict]] = {}
    for line in p.stdout.splitlines():
        parts = line.split("\t")
        if parts[0] == "!missing" and len(parts) == 2:
            note(f"提示：DEVONthink 里没有打开名为「{parts[1]}」的数据库")
            continue
        if parts[0] == "!excluded" and len(parts) == 2:
            note(f"提示：数据库「{parts[1]}」标了「排除 AI 访问」，已跳过")
            continue
        if len(parts) != 5:
            continue
        fn, uuid, location, path, db = parts
        if location.startswith("/Trash"):
            continue
        found.setdefault(fn, []).append({"uuid": uuid, "location": location, "path": path, "database": db})
    return found


def load_books(refresh: bool = False) -> dict[str, dict]:
    """笔记本来源 ID → {title, type, uuid, path, location}；结果缓存在本机。"""
    f = nb_cache() / "books.json"
    if f.exists() and not refresh:
        data = json.loads(f.read_text())
        if data.get("databases") == DT_DATABASES:
            return data["books"]
    sources = notebook_sources()
    textual = [s for s in sources if s.get("type") in ("pdf", "markdown", "text")]
    found = devonthink_lookup([s["title"] for s in textual])
    books: dict[str, dict] = {}
    for s in sources:
        b = {"title": s["title"], "type": s.get("type"), "uuid": None, "path": None,
             "location": None, "database": None}
        recs = found.get(s["title"], [])
        if recs:
            b.update(recs[0])
            if len(recs) > 1:
                b["warning"] = f"DEVONthink 里有 {len(recs)} 份同名文件，用了第一份"
        books[s["id"]] = b
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"notebook": NOTEBOOK, "databases": DT_DATABASES, "books": books},
                            ensure_ascii=False, indent=1))
    return books


# ---------------------------------------------------------------- 书的文字


def squash(text: str) -> str:
    """只留字母、数字和汉字假名等文字。扫描识别和排版造成的空格、连字符、标点差异都被抹掉。"""
    return "".join(ch for ch in unicodedata.normalize("NFKC", text).lower() if ch.isalnum())


CJK_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]")


def cjk_share(text: str) -> float:
    """文字里中日韩字符所占的比例。"""
    sq = squash(text)
    return len(CJK_RE.findall(sq)) / len(sq) if sq else 0.0


class BookText:
    """一本书按页的文字，以及便于定位的压缩全文。"""

    def __init__(self, book: dict):
        self.book = book
        self.paged = book["type"] == "pdf"
        self.pages = self._load()
        self.starts: list[int] = []
        buf = []
        pos = 0
        for t in self.pages:
            self.starts.append(pos)
            s = squash(t)
            buf.append(s)
            pos += len(s)
        self.squashed = "".join(buf)
        self.cjk = cjk_share(self.squashed[:20000]) > 0.3

    def _load(self) -> list[str]:
        path = Path(self.book["path"])
        if not path.exists():
            die(f"读不到文件（硬盘是否已连接？）：{path}")
        if not self.paged:
            return [path.read_text(errors="replace")]
        st = path.stat()
        stamp = [st.st_size, int(st.st_mtime)]
        f = CACHE / "text" / f"{self.book['uuid']}.json"
        if f.exists():
            data = json.loads(f.read_text())
            if data.get("stamp") == stamp:
                return data["pages"]
        note(f"首次读取《{self.book['title'][:40]}》的文字，稍等……")
        from pypdf import PdfReader

        pages = []
        for page in PdfReader(str(path)).pages:
            try:
                pages.append(page.extract_text() or "")
            except Exception:
                pages.append("")
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps({"stamp": stamp, "pages": pages}, ensure_ascii=False))
        return pages

    def page_of(self, offset: int) -> int:
        """压缩全文里的位置 → 物理页码（从 1 开始）。"""
        return bisect.bisect_right(self.starts, offset)

    def locate(self, passage: str) -> dict | None:
        """定位一段文字。返回 {page, score, exact}，找不到返回 None。"""
        sq = squash(passage)
        if len(sq) < 12 or not self.squashed:
            return None
        i = self.squashed.find(sq)
        if i >= 0:
            return {"page": self.page_of(i), "score": 1.0, "exact": True}
        if cjk_share(passage) > 0.3:
            # 中日文没有空格分词：用连续 8 个字的片段去比
            shingles = [sq[k:k + 8] for k in range(0, len(sq) - 7, 2)]
        else:
            words = [squash(w) for w in passage.split()]
            words = [w for w in words if w]
            n = 4 if len(words) >= 8 else 3
            shingles = ["".join(words[k:k + n]) for k in range(len(words) - n + 1)]
        if not shingles:
            return None
        votes: Counter[int] = Counter()
        for sh in shingles:
            seen = set()
            j = self.squashed.find(sh)
            while j >= 0 and len(seen) < 20:
                seen.add(self.page_of(j))
                j = self.squashed.find(sh, j + 1)
            votes.update(seen)
        if not votes:
            return None
        # 一段文字可能跨两页：取相邻两页合计票数最高的位置，页码报票多的那一页
        best_page, best = 0, 0
        for pg in votes:
            total = votes[pg] + votes.get(pg + 1, 0)
            if total > best:
                best, best_page = total, (pg if votes[pg] >= votes.get(pg + 1, 0) else pg + 1)
        score = min(1.0, best / len(shingles))
        return {"page": best_page, "score": round(score, 2), "exact": False}

    def highlight_phrase(self, page: int, *candidates: str) -> str | None:
        """从候选文字里挑一小段在这一页上逐字存在的词组，供 DEVONthink 高亮。"""
        raw = " ".join(self.pages[page - 1].split()).lower()
        for text in candidates:
            if cjk_share(text or "") > 0.3:
                # 中日文：取一段不含标点和空白、在页面上逐字存在的连续文字
                for run in re.findall(r"[^\W_]+", text):
                    for length in (12, 10, 8, 6, 4):
                        for k in range(0, len(run) - length + 1):
                            if run[k:k + length].lower() in raw:
                                return run[k:k + length]
        # 先找纯字母的词组；实在没有，再接受带撇号的（弯撇号在 DEVONthink 里未必能匹配）
        for word_re in (r"[A-Za-z]+", r"[A-Za-z]+(?:['’][A-Za-z]+)?"):
            for text in candidates:
                words = [w.strip(".,;:!?()[]{}\"'“”‘’—–-") for w in (text or "").split()]
                words = [w for w in words if w]
                for length in (8, 7, 6, 5, 4, 3):
                    for k in range(0, len(words) - length + 1):
                        chunk = words[k:k + length]
                        if not all(re.fullmatch(word_re, w) for w in chunk):
                            continue
                        phrase = " ".join(chunk)
                        if phrase.lower() in raw:
                            return phrase
        return None

    def link(self, page: int | None, phrase: str | None) -> str:
        url = f"x-devonthink-item://{self.book['uuid']}"
        params = []
        if self.paged and page:
            params.append(f"page={page - 1}")
        if phrase:
            params.append("search=" + urlquote(phrase, safe=""))
        return url + ("?" + "&".join(params) if params else "")


_texts: dict[str, BookText] = {}


def book_text(source_id: str, books: dict[str, dict]) -> BookText | None:
    b = books.get(source_id)
    if not b or not b.get("path") or b["type"] not in ("pdf", "markdown", "text"):
        return None
    if source_id not in _texts:
        _texts[source_id] = BookText(b)
    return _texts[source_id]


# ---------------------------------------------------------------- 核对

QUOTE_RE = re.compile(r"[\"“「『]([^\"“”「」『』\n]{10,400})[\"”」』]")


def answer_quotes(answer: str, cjk: bool) -> list[str]:
    """答案里用引号括起来的句子：至少 4 个拉丁字母词；书是中日文时，也收至少 10 个字的中日文句子。"""
    out = []
    for m in QUOTE_RE.finditer(answer):
        q = m.group(1).strip()
        latin = len(re.findall(r"[A-Za-zÀ-ÿ]{2,}", q)) >= 4 and cjk_share(q) <= 0.3
        east = cjk and len(CJK_RE.findall(q)) >= 10
        if (latin or east) and q not in out:
            out.append(q)
    return out


def locate_quote(q: str, books: dict[str, dict], prefer: list[str]) -> dict:
    """在书里找一句引句：先找被引用的那几本，再找其余的。"""
    order = prefer + [sid for sid in books if sid not in prefer]
    fuzzy = None
    for sid in order:
        bt = book_text(sid, books)
        if not bt:
            continue
        hit = bt.locate(q)
        if not hit:
            continue
        if hit["exact"]:
            return finish_hit(q, sid, bt, hit, "已核实")
        if hit["score"] >= QUOTE_FUZZY_SCORE and (not fuzzy or hit["score"] > fuzzy[2]["score"]):
            fuzzy = (sid, bt, hit)
    if fuzzy:
        return finish_hit(q, *fuzzy, "近似")
    return {"quote": q, "status": "未找到", "book": None, "page": None, "link": None}


def finish_hit(q: str, sid: str, bt: BookText, hit: dict, status: str) -> dict:
    phrase = bt.highlight_phrase(hit["page"], q)
    return {
        "quote": q, "status": status, "score": hit["score"], "source_id": sid,
        "book": bt.book["title"], "page": hit["page"] if bt.paged else None,
        "highlight": phrase, "link": bt.link(hit["page"], phrase),
    }


def build_citations(refs: list[dict], books: dict[str, dict], quotes: list[dict]) -> list[dict]:
    out = []
    for r in refs:
        sid = r.get("source_id")
        b = books.get(sid)
        c = {
            "n": r.get("citation_number"), "source_id": sid,
            "book": b["title"] if b else None, "page": None, "status": None,
            "passage": (r.get("cited_text") or "").strip() or None,
            "highlight": None, "link": None,
        }
        out.append(c)
        if not b:
            c["status"] = "来源不在对应表里（先运行 books --refresh）"
            continue
        if not b.get("uuid"):
            c["status"] = "DEVONthink 里没有同名文件"
            continue
        bt = book_text(sid, books)
        if not bt:
            c["status"] = "非文字来源"
            c["link"] = f"x-devonthink-item://{b['uuid']}"
            continue
        if not c["passage"]:
            c["status"] = "笔记本没有返回原文片段"
            c["link"] = bt.link(None, None)
            continue
        hit = bt.locate(c["passage"])
        if not hit or hit["score"] < PASSAGE_MIN_SCORE:
            c["status"] = "未定位"
            c["link"] = bt.link(None, None)
            continue
        c["status"] = "已定位"
        c["score"] = hit["score"]
        c["page"] = hit["page"] if bt.paged else None
        # 高亮优先用落在同一页的已核实引句，其次用出处片段本身
        same = [q["quote"] for q in quotes
                if q.get("source_id") == sid and q["status"] != "未找到"
                and (not bt.paged or abs((q["page"] or 0) - hit["page"]) <= 1)]
        phrase = None
        page = hit["page"]
        for q in quotes:
            if q["quote"] in same and q.get("highlight"):
                phrase, page = q["highlight"], q["page"] or page
                break
        if not phrase:
            phrase = bt.highlight_phrase(hit["page"], c["passage"])
        c["highlight"] = phrase
        if bt.paged:
            c["page"] = page
        c["link"] = bt.link(page, phrase)
    return out


# ---------------------------------------------------------------- 输出


def short(title: str, n: int = 46) -> str:
    title = re.sub(r"\.(pdf|md)$", "", title or "")
    return title if len(title) <= n else title[: n - 1] + "…"


def where(item: dict) -> str:
    if not item.get("book"):
        return "—"
    return f"《{short(item['book'])}》" + (f" 第 {item['page']} 页" if item.get("page") else "")


def print_report(result: dict) -> None:
    print(result["answer"].strip())
    print("\n" + "─" * 40)
    print("出处（笔记本引用的原文片段，页码为 PDF 物理页）")
    for c in result["citations"]:
        print(f"\n[{c['n']}] {where(c)} · {c['status']}")
        if c.get("highlight"):
            print(f"    高亮：{c['highlight']}")
        if c.get("link"):
            print(f"    {c['link']}")
    if result["quotes"]:
        print("\n" + "─" * 40)
        print("答案里的引句核对（「未找到」的不能当原文用）")
        for i, q in enumerate(result["quotes"], 1):
            print(f"\nq{i} {q['status']} · {where(q)}")
            print(f"    “{q['quote']}”")
            if q.get("link"):
                print(f"    {q['link']}")
    bad = [q for q in result["quotes"] if q["status"] == "未找到"]
    print("\n" + "─" * 40)
    print(f"小结：出处 {sum(c['status'] == '已定位' for c in result['citations'])}/{len(result['citations'])} 条已定位；"
          f"引句 {len(result['quotes']) - len(bad)}/{len(result['quotes'])} 句在书里找到。"
          "  打开某一条：tools/nb_cite.py open <编号>")


def open_link(link: str) -> None:
    subprocess.run(["open", link], check=False)


def pick(result: dict, key: str) -> dict:
    key = key.strip().lower()
    if key.startswith("q"):
        i = int(key[1:]) - 1
        if not 0 <= i < len(result["quotes"]):
            die(f"没有引句 {key}")
        return result["quotes"][i]
    for c in result["citations"]:
        if str(c["n"]) == key:
            return c
    die(f"没有第 {key} 条出处")
    return {}


# ---------------------------------------------------------------- 命令


def cmd_ask(a: argparse.Namespace) -> None:
    books = load_books()
    question = a.question if a.raw else a.question + QUOTE_REQUEST
    args = ["ask", question]
    if a.conversation:
        args += ["-c", a.conversation]
    for frag in a.source or []:
        ids = [sid for sid, b in books.items() if frag.lower() in b["title"].lower()]
        if not ids:
            die(f"笔记本里没有标题含「{frag}」的来源")
        for sid in ids:
            args += ["-s", sid]
    note("正在向笔记本提问，大约需要一分钟……")
    data = run_notebooklm(args, timeout=ASK_TIMEOUT)
    refs = data.get("references") or []
    if any(r.get("source_id") not in books for r in refs):
        books = load_books(refresh=True)
    cited = list(dict.fromkeys(r.get("source_id") for r in refs if r.get("source_id")))
    cjk = any(bt.cjk for bt in (book_text(sid, books) for sid in cited) if bt)
    quotes = [locate_quote(q, books, cited) for q in answer_quotes(data.get("answer", ""), cjk)]
    result = {
        "question": a.question,
        "answer": data.get("answer", ""),
        "conversation_id": data.get("conversation_id"),
        "citations": build_citations(refs, books, quotes),
        "quotes": quotes,
    }
    nb_cache().mkdir(parents=True, exist_ok=True)
    (nb_cache() / "last.json").write_text(json.dumps(result, ensure_ascii=False, indent=1))
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=1))
    else:
        print_report(result)
    if a.open:
        item = pick(result, a.open)
        if item.get("link"):
            open_link(item["link"])


def cmd_open(a: argparse.Namespace) -> None:
    f = nb_cache() / "last.json"
    if not f.exists():
        die("还没有提问结果，先运行 ask")
    item = pick(json.loads(f.read_text()), a.key)
    if not item.get("link"):
        die(f"这一条没有可打开的位置（{item.get('status')}）")
    print(f"{where(item)}\n{item['link']}")
    open_link(item["link"])


def cmd_find(a: argparse.Namespace) -> None:
    books = load_books()
    if a.book:
        books = {sid: b for sid, b in books.items() if a.book.lower() in b["title"].lower()}
        if not books:
            die(f"没有标题含「{a.book}」的书")
    hits = []
    for sid in books:
        bt = book_text(sid, books)
        if not bt:
            continue
        hit = bt.locate(a.quote)
        if hit and (hit["exact"] or hit["score"] >= QUOTE_FUZZY_SCORE):
            hits.append(finish_hit(a.quote, sid, bt, hit, "已核实" if hit["exact"] else "近似"))
    hits.sort(key=lambda h: -h["score"])
    if a.json:
        print(json.dumps(hits, ensure_ascii=False, indent=1))
    elif not hits:
        print("没有找到。")
    else:
        for h in hits:
            print(f"{h['status']} · {where(h)}\n    {h['link']}")
    if a.open and hits:
        open_link(hits[0]["link"])
    if not hits:
        sys.exit(2)


def cmd_books(a: argparse.Namespace) -> None:
    books = load_books(refresh=a.refresh)
    rows = []
    for sid, b in books.items():
        row = {"source_id": sid, **b}
        bt = book_text(sid, books) if a.check or a.json else None
        if bt and bt.paged:
            row["pages"] = len(bt.pages)
            row["pages_without_text"] = sum(len(squash(t)) < 20 for t in bt.pages)
        rows.append(row)
    if a.json:
        print(json.dumps(rows, ensure_ascii=False, indent=1))
        return
    for r in rows:
        state = "已对应" if r["uuid"] else ("—" if r["type"] not in ("pdf", "markdown", "text") else "DEVONthink 里没找到")
        extra = ""
        if "pages" in r:
            extra = f" · {r['pages']} 页"
            if r["pages_without_text"]:
                extra += f"，其中 {r['pages_without_text']} 页没有文字"
        if r.get("warning"):
            extra += f" · {r['warning']}"
        if r.get("database") and len(DT_DATABASES) > 1:
            extra += f" · 库：{r['database']}"
        print(f"{state:　<6} {r['type'] or '?':<9} {short(r['title'], 60)}{extra}")


def main() -> None:
    ap = argparse.ArgumentParser(description="向 Gemini Notebook 提问，并把出处落到 DEVONthink 的具体页面")
    ap.add_argument("--notebook", help="笔记本 ID（默认读 AGENTS.md 第 0 节）")
    ap.add_argument("--database", action="append", help="书所在的 DEVONthink 数据库，可重复（默认读 AGENTS.md 第 0 节）")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("ask", help="提问、核对引句、定位页码")
    p.add_argument("question")
    p.add_argument("--source", action="append", help="只问标题含这段文字的来源，可重复")
    p.add_argument("--raw", action="store_true", help="原样提问，不附加「请给原文引句」的要求")
    p.add_argument("-c", "--conversation", help="接着某个对话问（默认接着上一次对话）")
    p.add_argument("--open", metavar="编号", help="完成后打开这一条，如 1 或 q2")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_ask)

    p = sub.add_parser("open", help="打开上一次结果里的某一条")
    p.add_argument("key", help="出处编号（如 3）或引句编号（如 q2）")
    p.set_defaults(fn=cmd_open)

    p = sub.add_parser("find", help="不提问，直接在书里找一句话")
    p.add_argument("quote")
    p.add_argument("--book", help="只找标题含这段文字的书")
    p.add_argument("--open", action="store_true", help="打开最匹配的一处")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_find)

    p = sub.add_parser("books", help="笔记本来源与 DEVONthink 的对应表")
    p.add_argument("--refresh", action="store_true", help="重新查询两边并重建")
    p.add_argument("--check", action="store_true", help="同时检查每本 PDF 有没有文字")
    p.add_argument("--json", action="store_true")
    p.set_defaults(fn=cmd_books)

    a = ap.parse_args()
    load_config(a)
    a.fn(a)


if __name__ == "__main__":
    main()
