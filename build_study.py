#!/usr/bin/env python3
"""Compile offline study aids for every English verse. Rule matches are not AI or a parse."""
import argparse,collections,hashlib,json,random,re
from pathlib import Path
from study_rules import VOCAB,GRAMMAR
from bible_dictionary import normalize, SHARDS, verify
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
# A deliberately conservative elementary vocabulary list, not a ban on
# these words in idioms or lookup. Expand to attested inflections via ECDICT.
LOW_VALUE=set("""
man men woman women boy boys girl girls child children day days year years
land lands people peoples person persons way ways time times thing things
place places name names word words say says said saying make makes made making
give gives gave given giving take takes took taken taking see sees saw seen seeing
know knows knew known knowing be am are is was were been being
come came comes coming go goes went gone going get gets got gotten getting
do does did done doing have has had having ask asks asked asking tell tells told telling
look looks looked looking hear hears heard hearing find finds found finding
put puts putting keep keeps kept keeping let lets letting need needs needed needing
want wants wanted wanting think thinks thought thinking like likes liked liking
use uses used using call calls called calling work works worked working
start starts started starting end ends ended ending stop stops stopped stopping
live lives lived living walk walks walked walking talk talks talked talking
eat eats ate eaten eating drink drinks drank drunk drinking read reads reading
write writes wrote written writing run runs ran running sit sits sat sitting
stand stands stood standing open opens opened opening close closes closed closing
bring brings brought bringing leave leaves left leaving turn turns turned turning
move moves moved moving help helps helped helping wait waits waited waiting
one two three four five six seven eight nine ten first second third last
big small long short high low good better best bad worse worst new old young
little less many much more most few some any all every each both
right left same other another great greater greatest yes no well very really
house houses home homes room rooms door doors bed beds food water
hand hands head heads eye eyes ear ears face faces mouth mouths foot feet
father fathers mother mothers brother brothers sister sisters son sons daughter daughters
friend friends family families morning mornings evening evenings night nights
today tomorrow yesterday week weeks month months hour hours moment moments
here there near far inside outside together away back again always never
anything everything something nothing someone anyone everyone nobody somebody
because since until nor onto through off down about between among above below
myself yourself yourselves himself herself itself ourselves themselves
""".split())

def dictionary_data(root):
    verify(root,full=True)
    entries={}
    for letter in SHARDS:
        entries.update(json.loads((root/'dict'/f'{letter}.json').read_text(encoding='utf-8')))
    return entries

def low_value_words(entries):
    basic=LOW_VALUE | STOP
    return basic | {w for w,e in entries.items() if normalize(e.get('lemma') or w) in basic}

def dictionary_summary(entry):
    """Keep a compact, useful first gloss; full entries remain in offline shards."""
    return next((re.sub(r'^\s*(?:n|v|vt|vi|a|adj|adv|prep|conj|pron|int)\.\s*','',line).strip()[:140]
                 for line in entry.get('translation','').splitlines()
                 if re.search(r'[㐀-鿿]',line) and not line.startswith('[')), '')

def match_vocab(text,rules,limit=4,dictionary=None,frequency=None,basic=None,lowercase=None):
    dictionary=dictionary or {};frequency=frequency or {}
    basic=low_value_words(dictionary) if basic is None else basic
    candidates=[]
    for i,(pat,rule) in enumerate(rules):
        for m in pat.finditer(text):
            term=m.group();count=len(WORDS.findall(term));w=normalize(term)
            if count==1 and (w in basic or (lowercase is not None and term[0].isupper() and w not in lowercase)):
                continue
            # Context-specific rules (lookaround) win over general senses for
            # identical terms; longer expressions always precede single words.
            context=any(mark in pat.pattern for mark in ('(?<=','(?='))
            candidates.append((count,not context,i,m.start(),m.end(),term))
    candidates.sort(key=lambda x:(-x[0],x[1],x[2],x[3]))
    out=[];spans=[];seen=set();lemmas=set()
    def add(ref,term,start,end,gloss=None):
        w=normalize(term);lemma=dictionary.get(w,{}).get('lemma') or w
        if w in seen or lemma in lemmas or any(start<e and end>s for s,e in spans):
            return
        out.append([ref,term] if gloss is None else [None,term,gloss])
        spans.append((start,end));seen.add(w);lemmas.add(lemma)
    # Four lexical slots, plus up to two phrase slots. Very short verses
    # intentionally have fewer recommendations rather than padding with basics.
    for count,_,i,start,end,term in candidates:
        if count>1 and len(out)<min(2,limit):add(i,term,start,end)
    phrase_count=len(out);target=min(6,limit+phrase_count)
    for count,_,i,start,end,term in candidates:
        if len(out)>=target:break
        add(i,term,start,end)
    extras=[]
    for m in WORDS.finditer(text):
        term=m.group();w=normalize(term);entry=dictionary.get(w)
        if len(w)<3 or w in basic or not entry or entry.get('context_only') or entry.get('candidate_name'):continue
        if '专名' in entry.get('source','') or '专名' in entry.get('pos',''):continue
        if lowercase is not None and w not in lowercase:continue
        gloss=dictionary_summary(entry)
        if not gloss or not re.search(r'\b(?:n|v|vt|vi|a|adj|adv)\.',entry.get('pos','')+' '+entry.get('translation','')):continue
        lemma=entry.get('lemma') or w
        # Corpus lemma frequency is reproducible without a network dependency.
        # Prefer useful mid/low frequency words, not unique obscure spellings.
        f=frequency.get(lemma,0)
        score=(f>250, f<=1, f, -len(w), m.start())
        extras.append((score,term,m.start(),m.end(),gloss))
    for _,term,start,end,gloss in sorted(extras):
        if len(out)>=target:break
        add(None,term,start,end,gloss)
    return out

def segments(text):
    # Preserve the complete original verse. Punctuation is not a reliable
    # grammatical boundary; curated lessons can explain meaningful clauses.
    return [text.strip()] if text.strip() else []

STOP=set("a an the and or but if then than that this these those there here when while where what who whom which whose how why of for to from in on at by with as into out upon over under after before is am are was were be been being do does did have has had shall will would can could may might must should not no yes it its he him his she her they them their we us our you your i me my all also very so now unto".split())
def eligible(w,basic=LOW_VALUE | STOP):
    return len(w)>=3 and normalize(w) not in basic

GENEALOGY = re.compile(r"\b[A-Z][a-z]+\s+(?:became|was|is)\s+(?:the\s+)?father of\s+[A-Z][a-z]+\b")

def cloze(text,chapter_words,seed,preferred=(),chapter_terms=(),basic=LOW_VALUE | STOP,lowercase=None):
    rng=random.Random(seed)
    word_matches=[m for m in WORDS.finditer(text) if eligible(m.group(),basic)]
    genealogy = list(GENEALOGY.finditer(text))
    # Favor a genuine attested expression only if plausible alternatives exist.
    expressions=[]
    for term in preferred:
        if len(WORDS.findall(term))<2 and not any(eligible(w,basic) for w in WORDS.findall(term)):continue
        m=re.search(r'(?<![A-Za-z])'+re.escape(term)+r'(?![A-Za-z])',text,re.I)
        if m:expressions.append(m)
    phrases=[m for m in expressions if len(WORDS.findall(m.group()))>1]
    singles=[m for m in expressions if len(WORDS.findall(m.group()))==1]
    rng.shuffle(phrases);rng.shuffle(singles);rng.shuffle(word_matches)
    for m in phrases+singles+word_matches:
        answer=m.group();count=len(WORDS.findall(answer))
        if any(m.start() < span.end() and span.start() < m.end() for span in genealogy):
            continue
        if count == 1 and lowercase is not None and answer[0].isupper() and normalize(answer) not in lowercase:
            continue
        if not any(eligible(w,basic) for w in WORDS.findall(answer)):
            continue
        pattern = r"(?<![\w'’])" + re.escape(answer) + r"(?![\w'’])"
        if re.search(pattern, text[:m.start()] + "_____" + text[m.end():], re.I):
            continue
        source=chapter_terms if count>1 else chapter_words
        seen={answer.casefold()};distractors=[]
        for w in source:
            if not isinstance(w,str) or w.casefold() in seen or len(WORDS.findall(w))!=count or (count==1 and not any(eligible(x,basic) for x in WORDS.findall(w))):continue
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
    dictionary=dictionary_data(root)
    basic=low_value_words(dictionary)
    frequency=collections.Counter();lowercase=set()
    for b in idx['books']:
        for ch in range(1,b['chapters']+1):
            data=json.loads((root/b['id']/f'{ch}.json').read_text())
            for r in data['en']:
                for w in WORDS.findall(r['text']):
                    n=normalize(w)
                    frequency[dictionary.get(n,{}).get('lemma') or n]+=1
                    if w.islower():lowercase.add(n)
    # Preserve direct lookup for basic words even though they have no default card.
    surfaces={}
    for w in sorted(basic):
        for i,(pat,_) in enumerate(vocab):
            if pat.fullmatch(w):
                surfaces[w]=i;break
    stats={'books':len(idx['books']),'chapters':0,'verses':0,'lexical':0,'grammar':0,'cloze':0,'word_rules':len(vocab),'grammar_rules':len(grammar),'dictionary_recommendations':0,'recommendation_schema':2}
    for b in idx['books']:
        for ch in range(1,b['chapters']+1):
            path=root/b['id']/f'{ch}.json';data=json.loads(path.read_text())
            chapter_words=sorted({w.casefold() for r in data['en'] for w in WORDS.findall(r['text'])})
            study={}
            matched={r['n']:match_vocab(r['text'],vocab,4,dictionary,frequency,basic,lowercase) for r in data['en']}
            chapter_terms=sorted({pair[1] for pairs in matched.values() for pair in pairs})
            for r in data['en']:
                n,t=r['n'],r['text']
                if not t.strip():continue
                w=matched[n];g=match_rules(t,grammar,3)
                q=cloze(t,chapter_words,f"{b['id']}:{ch}:{n}",[pair[1] for pair in w],chapter_terms,basic,lowercase)
                study[n]={'words':w,'grammar':g,'segments':segments(t),'quiz':q}
                stats['verses']+=1;stats['lexical']+=bool(w);stats['grammar']+=bool(g);stats['cloze']+=bool(q)
                for pair in w+g:assert pair[1] in t
                for pair in w:
                    ref,actual=pair[:2]
                    if ref is None:
                        stats['dictionary_recommendations']+=1
                    elif vocab[ref][0].fullmatch(actual):
                        surfaces.setdefault(normalize(actual),ref)
                assert study[n]['segments']
                if q:assert q['answer'] in t and q['options'].count(q['answer'])==1
            data['study_version']=2
            data['study']=study
            assert set(study)=={r['n'] for r in data['en'] if r['text'].strip()},path
            atomic_json(path,data);stats['chapters']+=1
    assert stats['books']==66 and stats['chapters']==1189 and stats['verses']>30000,stats
    atomic_json(root/'study-rules.json',{'vocab':[x[1] for x in vocab],'grammar':[x[1] for x in grammar],'surfaces':surfaces,'basic_words':sorted(basic),'stats':stats})
    idx['study']=stats;atomic_json(root/'index.json',idx)
    print(json.dumps(stats,ensure_ascii=False))
    return stats
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=ROOT);args=p.parse_args();build(args.root)
