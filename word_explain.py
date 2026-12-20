"""Shared, passage-specific explanations. Only server-owned scripture enters the model."""
import json
import re
import secrets
import threading

import accounts
import bible_dictionary
import management
import reader
import tutor

FIELDS = {
    "verse_meaning": 300, "bible_context": 400, "common_meaning": 400,
    "example_en": 300, "example_zh": 300, "memory_tip": 200,
}
KEY = ("word_norm", "book", "chapter", "verse_ref")
INFLIGHT = set()
GUARD = threading.Lock()


class APIError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


def init(c):
    c.execute("""CREATE TABLE IF NOT EXISTS word_explanations(
        word_norm TEXT NOT NULL, book TEXT NOT NULL, chapter INTEGER NOT NULL,
        verse_ref TEXT NOT NULL, surface TEXT NOT NULL, lemma TEXT NOT NULL,
        verse_meaning TEXT NOT NULL, bible_context TEXT NOT NULL,
        common_meaning TEXT NOT NULL, example_en TEXT NOT NULL, example_zh TEXT NOT NULL,
        memory_tip TEXT NOT NULL, model TEXT NOT NULL, created_at INTEGER NOT NULL,
        PRIMARY KEY(word_norm,book,chapter,verse_ref))""")


def context(p):
    w = bible_dictionary.normalize(p.get("word"))
    b, ch, ref = p.get("book"), p.get("chapter"), p.get("verse_ref")
    if (not bible_dictionary.WORD.fullmatch(w) or len(w) > 80
            or not reader.valid(b, ch) or not isinstance(ref, str)
            or not re.fullmatch(r"\d{1,3}(?:-\d{1,3})?", ref)):
        raise ValueError("单词或经文位置无效")
    data = json.loads((reader.ROOT / b / (str(ch) + ".json")).read_text(encoding="utf-8"))
    for v in data["en"]:
        if str(v["n"]) != ref:
            continue
        surface = next((t for t in bible_dictionary.tokens(v["text"])
                        if bible_dictionary.normalize(t) == w), None)
        if surface:
            entry = bible_dictionary.lookup(reader.ROOT, w) or {}
            return dict(word_norm=w, book=b, chapter=ch, verse_ref=ref,
                        surface=surface, lemma=entry.get("lemma") or w, text=v["text"])
    raise ValueError("该单词不在所选英文经节中")


def key(ctx):
    return tuple(ctx[k] for k in KEY)


def cached(c, ctx):
    r = c.execute("SELECT * FROM word_explanations WHERE word_norm=? AND book=? AND chapter=? AND verse_ref=?",
                  key(ctx)).fetchone()
    return dict(r) if r else None


def unique_pairs(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("duplicate JSON field")
        result[k] = v
    return result


def validate(raw):
    if not isinstance(raw, str) or len(raw) > 6000:
        raise ValueError("invalid response length")
    obj = json.loads(raw, object_pairs_hook=unique_pairs)
    if not isinstance(obj, dict) or set(obj) != set(FIELDS):
        raise ValueError("invalid explanation schema")
    for k, limit in FIELDS.items():
        v = obj[k]
        if not isinstance(v, str) or len(v) > limit or any(ord(c) < 32 and c not in "\n\t" for c in v):
            raise ValueError("invalid explanation field")
        obj[k] = v.strip()
        if not obj[k] and k not in ("bible_context", "memory_tip"):
            raise ValueError("missing explanation field")
    return obj


def generate(ctx):
    schema = json.dumps({k: "..." for k in FIELDS}, ensure_ascii=False)
    system = ("你是圣经英语教师。仅根据系统提供的真实经文，解释指定单词在这一节中的准确含义，"
              "区分本节译法和现代英语常见义，给一组自然实用的双语例句。仅在确有特殊圣经背景时填写 bible_context，"
              "无需记忆技巧时 memory_tip 留空。不编造经文、词源、音标或历史。"
              "只返回一个 JSON 对象，所有值为简短纯文本字符串，不使用 Markdown。格式：" + schema)
    question = (f"经文（WEB Updated）：{ctx['book']} {ctx['chapter']}:{ctx['verse_ref']} "
                f"{ctx['text']}\n单词：{ctx['surface']}；原形参考：{ctx['lemma']}")
    return validate(tutor.complete([{"role": "system", "content": system},
                                    {"role": "user", "content": question}], structured=True))


def lookup(ctx):
    with accounts.db() as c:
        result = cached(c, ctx)
    return {"explanation": result, "cached": result is not None}


def explain(ctx, user, slots):
    # Hits are free, even when the provider is disabled or the day's quota is exhausted.
    result = lookup(ctx)
    if result["cached"]:
        return result
    if not tutor.AI:
        raise APIError(503, "AI 暂不可用，仍可查看离线词典。")
    k = key(ctx)
    with GUARD:
        if k in INFLIGHT:
            raise APIError(409, "该词正在生成讲解，请稍后重试。")
        if not slots.acquire(blocking=False):
            raise APIError(429, "AI 老师正忙，请稍后重试。")
        INFLIGHT.add(k)
    ticket = secrets.token_hex(16)
    try:
        # Recheck after acquiring the key; another request may have finished.
        result = lookup(ctx)
        if result["cached"]:
            return result
        if not accounts.allowed_attempt("word-explain:" + str(user["id"]), 30):
            raise APIError(429, "请求过于频繁，请稍后重试。")
        with accounts.db() as c:
            if not management.reserve_pending(c, user, ticket):
                raise APIError(429, "今日 AI 额度已用完；已有共享讲解仍可查看。")
        try:
            obj = generate(ctx)
        except Exception:
            raise APIError(502, "暂时无法生成讲解，未扣减额度，请稍后重试。") from None
        with accounts.db() as c:
            c.execute("BEGIN IMMEDIATE")
            existing = cached(c, ctx)
            if existing:
                return {"explanation": existing, "cached": True}
            # The cache row and debit commit together, never before a valid result.
            if not management.finish_pending(c, ticket):
                raise APIError(503, "请求已过期，未扣减额度，请重试。")
            row = {k: ctx[k] for k in (*KEY, "surface", "lemma")}
            row.update(obj, model=tutor.MODEL, created_at=accounts.now())
            cols = tuple(row)
            c.execute("INSERT INTO word_explanations(" + ",".join(cols) + ") VALUES("
                      + ",".join("?" for _ in cols) + ")", tuple(row.values()))
            quota = management.ai_quota(c, user)
        return {"explanation": row, "cached": False, "quota": quota}
    finally:
        try:
            with accounts.db() as c:
                c.execute("DELETE FROM ai_pending WHERE token=?", (ticket,))
        finally:
            with GUARD:
                INFLIGHT.discard(k)
                slots.release()
