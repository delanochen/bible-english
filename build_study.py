#!/usr/bin/env python3
"""Compile offline study aids for every English verse. Rule matches are not AI or a parse."""
import argparse,collections,hashlib,json,random,re
from pathlib import Path
from study_rules import VOCAB,GRAMMAR
ROOT=Path('site/library-data')
WORDS=re.compile(r"[A-Za-z]+(?:[’'][A-Za-z]+)?")
def compile_rules(src,fields):
    result=[]
    for lineno,line in enumerate(src.strip().splitlines(),1):
        vals=line.split('|')
        # Regex alternatives themselves use pipes; split from the right.
        vals=line.rsplit('|',len(fields))
        assert len(vals)==len(fields)+1,(lineno,line)
        pat,*values=vals
        result.append((re.compile(pat,re.I),dict(zip(fields,values))))
    return result
def match_rules(text,rules,limit):
    out=[]
    for i,(pat,_) in enumerate(rules):
        m=pat.search(text)
        if m:
            if any(m.group(0).casefold()==x[1].casefold() for x in out):continue
            out.append([i,m.group(0)])
            if len(out)>=limit:break
    return out
# High-frequency words keep their dictionary entries, but do not take the
# limited teaching slots away from more informative expressions.
LOW_VALUE=set("man men woman women boy boys girl girls day days year years come came comes coming go goes went gone going".split())

def match_vocab(text,rules,limit=4):
    candidates=[]
    for i,(pat,_) in enumerate(rules):
        for m in pat.finditer(text):
            term=m.group()
            count=len(WORDS.findall(term))
            if count==1 and term.casefold() in LOW_VALUE:
                continue
            candidates.append((count,i,m.start(),m.end(),term))
    # Longer attested expressions outrank their contained single words,
    # regardless of rule order; ties retain stable rule/source order.
    candidates.sort(key=lambda x:(-x[0],x[1],x[2]))
    out=[];spans=[];seen=set()
    for count,i,start,end,term in candidates:
        if term.casefold() in seen or any(start<e and end>s for s,e in spans):
            continue
        out.append([i,term]);spans.append((start,end));seen.add(term.casefold())
        if len(out)>=limit:break
    return out

def segments(text):
    # Preserve the complete original verse. Punctuation is not a reliable
    # grammatical boundary; curated lessons can explain meaningful clauses.
    return [text.strip()] if text.strip() else []

STOP=set("a an the and or but if then than that this these those there here when while where what who whom which whose how why of for to from in on at by with as into out upon over under after before is am are was were be been being do does did have has had shall will would can could may might must should not no yes it its he him his she her they them their we us our you your i me my all also very so now unto".split())
def eligible(w):
    return len(w)>=3 and w.casefold() not in STOP and w.casefold() not in LOW_VALUE

def cloze(text,chapter_words,seed,preferred=(),chapter_terms=()):
    rng=random.Random(seed)
    word_matches=[m for m in WORDS.finditer(text) if eligible(m.group())]
    if not word_matches:return None
    # Favor a genuine attested expression only if plausible alternatives exist.
    expressions=[]
    for term in preferred:
        if not any(eligible(w) for w in WORDS.findall(term)):continue
        m=re.search(r'(?<![A-Za-z])'+re.escape(term)+r'(?![A-Za-z])',text,re.I)
        if m:expressions.append(m)
    phrases=[m for m in expressions if len(WORDS.findall(m.group()))>1]
    singles=[m for m in expressions if len(WORDS.findall(m.group()))==1]
    rng.shuffle(phrases);rng.shuffle(singles);rng.shuffle(word_matches)
    for m in phrases+singles+word_matches:
        answer=m.group();count=len(WORDS.findall(answer))
        source=chapter_terms if count>1 else chapter_words
        seen={answer.casefold()};distractors=[]
        for w in source:
            if not isinstance(w,str) or w.casefold() in seen or len(WORDS.findall(w))!=count or not any(eligible(x) for x in WORDS.findall(w)):continue
            seen.add(w.casefold());distractors.append(w)
        close=[w for w in distractors if abs(len(w)-len(answer))<=max(3,len(answer)//3)]
        pool=close if len(close)>=3 else distractors
        if not pool:continue
        opts=[answer]+rng.sample(pool,min(3,len(pool)));rng.shuffle(opts)
        return {'prompt':text[:m.start()]+'_____'+text[m.end():],'answer':answer,'options':opts}
    return None
def atomic_json(path,obj):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    tmp.replace(path)
def build(root):
    vocab=compile_rules(VOCAB,['label','form','meaning','contrast','example','translation'])
    grammar=compile_rules(GRAMMAR,['label','cue','example','translation'])
    idx=json.loads((root/'index.json').read_text())
    # Preserve direct lookup for basic words even though they have no default card.
    surfaces={}
    for w in sorted(LOW_VALUE):
        for i,(pat,_) in enumerate(vocab):
            if pat.fullmatch(w):
                surfaces[w]=i;break
    stats={'books':len(idx['books']),'chapters':0,'verses':0,'lexical':0,'grammar':0,'cloze':0,'word_rules':len(vocab),'grammar_rules':len(grammar)}
    for b in idx['books']:
        for ch in range(1,b['chapters']+1):
            path=root/b['id']/f'{ch}.json';data=json.loads(path.read_text())
            chapter_words=sorted({w.casefold() for r in data['en'] for w in WORDS.findall(r['text'])})
            study={}
            matched={r['n']:match_vocab(r['text'],vocab,4) for r in data['en']}
            chapter_terms=sorted({actual for pairs in matched.values() for _,actual in pairs})
            for r in data['en']:
                n,t=r['n'],r['text']
                if not t.strip():continue
                w=matched[n];g=match_rules(t,grammar,3)
                q=cloze(t,chapter_words,f"{b['id']}:{ch}:{n}",[actual for _,actual in w],chapter_terms)
                study[n]={'words':w,'grammar':g,'segments':segments(t),'quiz':q}
                stats['verses']+=1;stats['lexical']+=bool(w);stats['grammar']+=bool(g);stats['cloze']+=bool(q)
                for ref,actual in w+g:assert actual in t
                for ref,actual in w:surfaces.setdefault(actual.lower().replace('’',chr(39)),ref)
                assert study[n]['segments']
                if q:assert q['answer'] in t and q['options'].count(q['answer'])==1
            data['study']=study
            assert set(study)=={r['n'] for r in data['en'] if r['text'].strip()},path
            atomic_json(path,data);stats['chapters']+=1
    assert stats['books']==66 and stats['chapters']==1189 and stats['verses']>30000,stats
    atomic_json(root/'study-rules.json',{'vocab':[x[1] for x in vocab],'grammar':[x[1] for x in grammar],'surfaces':surfaces,'stats':stats})
    idx['study']=stats;atomic_json(root/'index.json',idx)
    print(json.dumps(stats,ensure_ascii=False))
    return stats
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);args=p.parse_args();build(args.root)
