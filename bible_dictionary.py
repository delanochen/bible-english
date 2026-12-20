"""Shared normalized word/verse lookup and generated dictionary integrity checks."""
import hashlib
import json
import re
from functools import lru_cache
from pathlib import Path

TOKEN = re.compile(r"[A-Za-z]+(?:['’][A-Za-z]+)?")
WORD = re.compile(r"[a-z]+(?:'[a-z]+)?")
SHARDS = tuple("abcdefghijklmnopqrstuvwxyz")
SCHEMA = 1

def normalize(word):
    return word.lower().replace("’", "'") if isinstance(word, str) else ""

def tokens(text):
    return TOKEN.findall(text)

@lru_cache(maxsize=26)
def _shard(root, letter):
    return json.loads((Path(root) / "dict" / (letter + ".json")).read_text(encoding="utf-8"))

def lookup(root, word):
    word = normalize(word)
    if not WORD.fullmatch(word) or len(word) > 80:
        return None
    try:
        return _shard(str(root), word[0]).get(word)
    except (OSError, ValueError):
        return None

def verify(root, full=False):
    root = Path(root)
    directory = root / "dict"
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    if manifest["schema"] != SCHEMA or manifest["uncovered"] or not manifest["surface_count"]:
        raise ValueError("Incomplete Bible dictionary")
    if set(manifest["files"]) != {letter + ".json" for letter in SHARDS} | {"LICENSE.txt"}:
        raise ValueError("Dictionary shard list incomplete")
    index = json.loads((root / "index.json").read_text(encoding="utf-8"))
    if index.get("sources", {}) != manifest.get("bible_sources", {}):
        raise ValueError("Bible dictionary source version does not match scripture")
    for name, digest in manifest["files"].items():
        p = directory / name
        if not p.is_file() or p.stat().st_size == 0:
            raise ValueError("Missing dictionary artifact: " + name)
        if full and hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError("Dictionary checksum mismatch: " + name)
    if full:
        words = set()
        chapters = 0
        for book in index["books"]:
            for chapter in range(1, book["chapters"] + 1):
                data = json.loads((root / book["id"] / (str(chapter) + ".json")).read_text(encoding="utf-8"))
                for verse in data["en"]:
                    words.update(map(normalize, tokens(verse["text"])))
                chapters += 1
        if chapters != manifest["chapters"] or len(words) != manifest["surface_count"]:
            raise ValueError("Scripture corpus and dictionary counts do not match")
        entries = {}
        for letter in SHARDS:
            for w, e in json.loads((directory / (letter + ".json")).read_text(encoding="utf-8")).items():
                if not w.startswith(letter) or e.get("word") != w or not WORD.fullmatch(w):
                    raise ValueError("Invalid dictionary key")
                if not e.get("translation") and not e.get("context_only"):
                    raise ValueError("Empty dictionary entry: " + w)
                entries[w] = e
        if words - entries.keys() or len(entries) != manifest["entries"]:
            raise ValueError("Dictionary does not cover actual scripture tokens")
        for e in entries.values():
            if e.get("lemma") not in entries:
                raise ValueError("Missing lemma for: " + e["word"])
    return manifest
