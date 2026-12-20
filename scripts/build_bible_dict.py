#!/usr/bin/env python3
"""Build a small, reproducible Bible dictionary; no third-party dependencies.

Only ECDICT's MIT-licensed CSV is used (not the separately described lemma.en.txt).
Chinese name hints are derived from the public-domain CUV USFM proper-name tags.
An uncertain name is explicitly tagged as a context hint, never an invented translation.
"""
import argparse
import collections
import csv
import gzip
import hashlib
import json
import re
import shutil
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bible_dictionary import TOKEN, WORD, SHARDS, SCHEMA, normalize, verify

BASE = Path(__file__).resolve().parents[1]
LOCK = json.loads((BASE / "scripts/ecdict.lock.json").read_text())
OVERRIDES = BASE / "dictionary/bible-dict-overrides.json"
ORIGIN = "https://raw.githubusercontent.com/skywind3000/ECDICT/" + LOCK["commit"] + "/"
CUV = "https://ebible.org/Scriptures/cmn-cu89s_usfm.zip"
CJK = re.compile(r"[\u3400-\u9fff]")
POS = re.compile(r"(?<![A-Za-z])(?:n|v|vt|vi|adj|adv|pron|prep|conj|interj|num|art|aux|det|abbr|pl)\.", re.I)
FORMS = {"am":"be","is":"be","are":"be","was":"be","were":"be","been":"be","being":"be",
         "children":"child","men":"man","women":"woman","feet":"foot","teeth":"tooth","oxen":"ox",
         "forgiven":"forgive","mourning":"mourn","counselors":"counselor","people":"people"}

def checked(path, url, digest):
    if not path.exists():
        path.parent.mkdir(parents=True,exist_ok=True)
        with urllib.request.urlopen(url, timeout=120) as response, path.with_suffix(".tmp").open("wb") as out:
            shutil.copyfileobj(response, out)
        path.with_suffix(".tmp").replace(path)
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError("Source checksum mismatch: "+str(path))
    return path

def scan(root):
    index = json.loads((root/"index.json").read_text(encoding="utf-8"))
    records=[]; caps=collections.defaultdict(collections.Counter)
    count=0
    for b in index["books"]:
        for c in range(1,b["chapters"]+1):
            d=json.loads((root/b["id"]/f"{c}.json").read_text(encoding="utf-8"))
            zh={str(x["n"]):x["text"] for x in d["cn"]}
            for x in d["en"]:
                words=TOKEN.findall(x["text"])
                for w in words: caps[normalize(w)][w]+=1
                records.append((b["id"],c,str(x["n"]),words,zh.get(str(x["n"]),"")))
            count+=1
    if not caps: raise ValueError("No Bible words found")
    return index, records, caps, count

def csv_entries(path):
    result={}
    with path.open(encoding="utf-8-sig",newline="") as f:
        for row in csv.DictReader(f):
            w=normalize(row["word"])
            if not WORD.fullmatch(w) or len(w)>80:continue
            t=row.get("translation","").strip().replace("\\n","\n")
            if not CJK.search(t):continue
            e={"word":w,"phonetic":row.get("phonetic","").strip()[:120],
               "pos":row.get("pos","").strip()[:120] or " / ".join(dict.fromkeys(POS.findall(t)))[:120],
               "translation":t[:800],"exchange":row.get("exchange","").strip()[:500],"source":"ECDICT"}
            result[w]=e
    return result

def exchange_base(entry):
    if not entry:return ""
    return next((s[2:] for s in entry.get("exchange","").split("/") if s.startswith("0:")), "")

def base_candidates(w):
    if w in FORMS and FORMS[w]!=w:yield FORMS[w]
    if w.endswith("'s"):yield w[:-2]
    if w.endswith("ies") and len(w)>4:yield w[:-3]+"y"
    if w.endswith("ied") and len(w)>4:yield w[:-3]+"y"
    for ending in ("ing","ed"):
        if w.endswith(ending) and len(w)>len(ending)+2:
            stem=w[:-len(ending)]
            yield stem
            yield stem+"e"
            if len(stem)>2 and stem[-1]==stem[-2]:yield stem[:-1]
    if w.endswith("es") and len(w)>4:yield w[:-2]
    if w.endswith("s") and len(w)>3:yield w[:-1]

def lemma_for(w, entries):
    direct=entries.get(w,{})
    candidates=[direct.get("lemma",""),exchange_base(direct),FORMS.get(w,"")]
    for b in candidates:
        if b!=w and b in entries:return b
    if w.endswith("'s") and w[:-2] in entries:return w[:-2]
    for b in base_candidates(w):
        if b not in entries or b==w:continue
        e=entries[b]
        # An attested inflection is preferable; when direct lookup succeeds,
        # never infer e.g. king -> k, or news -> new from suffix alone.
        observed=any(s.partition(":")[2]==w for s in e.get("exchange","").split("/") if not s.startswith(("0:","1:")))
        if observed or (not direct and len(b)>=3):return b
    return w

def tagged_names(path):
    out={}
    if not path:return out
    with zipfile.ZipFile(path) as z:
        for filename in z.namelist():
            if not filename.endswith(".usfm"):continue
            text=z.read(filename).decode("utf-8-sig")
            match=re.search(r"^\\id ([A-Z0-9]{3})\b",text,re.M)
            if not match:continue
            book=match[1];chapter=0;verse=""
            for line in text.splitlines():
                c=re.match(r"\\c (\d+)",line)
                if c:chapter=int(c[1]);verse="";continue
                v=re.match(r"\\v (\d+(?:-\d+)?)\b",line)
                if v:verse=v[1]
                if not verse:continue
                line=re.sub(r"\\[fx] .*?\\[fx]\*", "", line)
                names=[n.strip() for n in re.findall(r"\\pn (.*?)\\pn\*",line) if CJK.search(n) and "\\" not in n and len(n)<=30]
                if names:out.setdefault((book,chapter,verse),[]).extend(names)
    return out

def align_names(records, caps, tags):
    # Only words capitalized throughout the corpus are candidate names.
    # A one-name/one-tag verse is stronger evidence than a positional guess
    # in a long genealogy. Preserve multiple evidence counts and label any
    # automated alignment explicitly; no unsupported translation is asserted.
    always={w for w,spellings in caps.items() if all(v[0].isupper() for v in spellings)}
    ignore={"i","god","lord","yahweh","christ","holy","spirit","amen","hallelujah","the","he","his","you","your","my","israelites","jews","gentiles"}
    votes=collections.defaultdict(collections.Counter);hints={}
    for b,c,v,words,zh in records:
        cn=tags.get((b,c,v),[])
        names=[normalize(w).removesuffix("'s") for w in words if normalize(w) in always and normalize(w).removesuffix("'s") not in ignore]
        for name in names:
            if (cn or zh) and name not in hints:hints[name]={"ref":f"{b} {c}:{v}","names":list(dict.fromkeys(cn))[:12],"zh":zh[:400]}
        if names and len(names)==len(cn):
            weight=3 if len(names)==1 else 1
            for name,meaning in zip(names,cn):votes[name][meaning]+=weight
    results={}
    for w,counter in votes.items():
        name,n=counter.most_common(1)[0]
        if n/sum(counter.values())>=.75:
            # Single positional evidence is a possible corresponding name, not
            # a verified translation. Keep it distinctly labelled in the UI/report.
            results[w]={"translation":name+"（圣经专名）","pos":"专名",
                        "source":"和合本专名标签自动对齐（待校对）",
                        "candidate_name":n<2,"name_hint":hints.get(w)}
    return always, results, hints

def build(root, source, license_file, names_file, overrides, out):
    index,records,caps,chapters=scan(root)
    entries=csv_entries(source)
    for w,fields in overrides.items():
        if not WORD.fullmatch(w) or not CJK.search(fields.get("translation","")):raise ValueError("Invalid override: "+w)
        entries[w]={**entries.get(w,{"word":w,"phonetic":"","pos":"","exchange":""}),**fields,"source":"Bible English 补充词典"}
    always,names,hints=align_names(records,caps,tagged_names(names_file))
    for w,entry in names.items():
        if w not in entries:
            entries[w]={"word":w,"phonetic":"","exchange":"",**entry}
    # Add honest context entries for names without reliable Chinese mappings.
    # They are counted separately from actual Chinese lexical translations.
    for w in sorted(always):
        b=w.removesuffix("'s")
        if b not in entries and w not in entries:
            entries[b]={"word":b,"phonetic":"","pos":"专名","exchange":"","translation":"",
                        "source":"圣经专名上下文","name_hint":hints.get(b),"context_only":True}
    selected={};uncovered=[]
    for w in sorted(caps):
        lemma=lemma_for(w,entries)
        entry=entries.get(w)
        if not entry and lemma!=w:
            base=entries[lemma]
            entry={**base,"word":w,"phonetic":"","pos":"所有格" if w.endswith("'s") else base.get("pos",""),
                   "translation":base.get("translation",""),"source":base["source"],"derived":True}
        if not entry:
            uncovered.append(w);continue
        e={**entry,"lemma":lemma}
        if lemma!=w:
            b=entries[lemma]
            e["lemma_translation"]=b.get("translation","")
            e["lemma_phonetic"]=b.get("phonetic","")
            e["lemma_exchange"]=b.get("exchange","")
            if not e.get("translation") or not CJK.search(e["translation"]):
                e["translation"]=b.get("translation","")
            if b.get("context_only") and not e.get("translation"):e["context_only"]=True
            selected.setdefault(lemma,{**b,"lemma":lemma})
        if not CJK.search(e.get("translation","")) and not e.get("context_only"):
            uncovered.append(w);continue
        selected[w]=e
    context_only=sorted(w for w in caps if selected.get(w,{}).get("context_only"))
    candidate_names=sorted(w for w in caps if selected.get(w,{}).get("candidate_name"))
    report={"surface_count":len(caps),"entries":len(selected),"chapters":chapters,"uncovered":len(uncovered),
            "uncovered_words":uncovered,"context_only":len(context_only),"context_only_words":context_only,
            "candidate_names":len(candidate_names),"candidate_name_words":candidate_names,
            "translated_surfaces":len(caps)-len(uncovered)-len(context_only)-len(candidate_names),
            "phonetic_surfaces":sum(bool(selected.get(w,{}).get("phonetic")) for w in caps)}
    if uncovered:
        print(json.dumps({k:v for k,v in report.items() if k not in {"context_only_words","candidate_name_words"}},ensure_ascii=False))
        raise ValueError("Uncovered non-name words; add verified overrides before publishing")
    out.mkdir(parents=True,exist_ok=True)
    files={}
    for letter in SHARDS:
        p=out/(letter+".json")
        p.write_text(json.dumps({w:e for w,e in selected.items() if w.startswith(letter)},ensure_ascii=False,separators=(",",":"),sort_keys=True),encoding="utf-8")
        files[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
    shutil.copyfile(license_file,out/"LICENSE.txt")
    files["LICENSE.txt"]=hashlib.sha256((out/"LICENSE.txt").read_bytes()).hexdigest()
    report.update(schema=SCHEMA,bible_sources=index.get("sources",{}),files=files,
                  ecdict_commit=LOCK["commit"],name_source="Public domain CUV cmn-cu89s USFM proper-name tags",
                  bytes=sum((out/f"{l}.json").stat().st_size for l in SHARDS),
                  gzip_bytes=sum(len(gzip.compress((out/f"{l}.json").read_bytes(),mtime=0)) for l in SHARDS))
    (out/"manifest.json").write_text(json.dumps(report,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if not k.endswith("_words") and k!="files"},ensure_ascii=False))
    return report

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--root",type=Path,default=BASE/"site/library-data")
    p.add_argument("--source-dir",type=Path,default=BASE/"data/ecdict")
    p.add_argument("--out",type=Path)
    p.add_argument("--verify-only",action="store_true")
    a=p.parse_args()
    if a.verify_only:
        print(json.dumps(verify(a.root,full=True),ensure_ascii=False));return
    src=checked(a.source_dir/"ecdict.csv",ORIGIN+"ecdict.csv",LOCK["csv_sha256"])
    license_file=checked(a.source_dir/"LICENSE",ORIGIN+"LICENSE",LOCK["license_sha256"])
    names_file=checked(a.source_dir/"cuv-usfm.zip",CUV,LOCK["cuv_usfm_sha256"])
    out=a.out or a.root/"dict"
    build(a.root,src,license_file,names_file,json.loads(OVERRIDES.read_text(encoding="utf-8")),out)

if __name__=="__main__":main()
