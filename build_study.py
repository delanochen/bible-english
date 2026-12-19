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
def segments(text):
    # Punctuation reading groups, not grammatical clause boundaries.
    return [p.strip() for p in re.findall(r'[^,;:!?.]+(?:[,;:!?.]+|$)|[,;:!?.]+',text) if p.strip()]
def cloze(text,chapter_words,seed):
    matches=list(WORDS.finditer(text))
    if not matches:return None
    rng=random.Random(seed)
    pool=[m for m in matches if len(m.group())>=4] or matches
    m=rng.choice(pool);answer=m.group()
    distractors=[w for w in chapter_words if w.casefold()!=answer.casefold() and abs(len(w)-len(answer))<=3]
    opts=[answer]+rng.sample(distractors,min(3,len(distractors)))
    rng.shuffle(opts)
    return {'prompt':text[:m.start()]+'_____'+text[m.end():],'answer':answer,'options':opts}
def atomic_json(path,obj):
    tmp=path.with_suffix('.tmp')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    tmp.replace(path)
def build(root):
    vocab=compile_rules(VOCAB,['label','form','meaning','contrast','example','translation'])
    grammar=compile_rules(GRAMMAR,['label','cue','example','translation'])
    idx=json.loads((root/'index.json').read_text())
    surfaces={}
    stats={'books':len(idx['books']),'chapters':0,'verses':0,'lexical':0,'grammar':0,'cloze':0,'word_rules':len(vocab),'grammar_rules':len(grammar)}
    for b in idx['books']:
        for ch in range(1,b['chapters']+1):
            path=root/b['id']/f'{ch}.json';data=json.loads(path.read_text())
            chapter_words=sorted({w.casefold() for r in data['en'] for w in WORDS.findall(r['text'])})
            study={}
            for r in data['en']:
                n,t=r['n'],r['text']
                if not t.strip():continue
                w=match_rules(t,vocab,4);g=match_rules(t,grammar,3)
                q=cloze(t,chapter_words,f"{b['id']}:{ch}:{n}")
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
