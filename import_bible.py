"""Build chapter JSON from original public-domain eBible.org VPL archives."""
import argparse, hashlib, json, pathlib, urllib.request, zipfile, xml.etree.ElementTree as ET
BOOKS = [
('GEN','创世记','Genesis'),('EXO','出埃及记','Exodus'),('LEV','利未记','Leviticus'),('NUM','民数记','Numbers'),('DEU','申命记','Deuteronomy'),('JOS','约书亚记','Joshua'),('JDG','士师记','Judges'),('RUT','路得记','Ruth'),('1SA','撒母耳记上','1 Samuel'),('2SA','撒母耳记下','2 Samuel'),('1KI','列王纪上','1 Kings'),('2KI','列王纪下','2 Kings'),('1CH','历代志上','1 Chronicles'),('2CH','历代志下','2 Chronicles'),('EZR','以斯拉记','Ezra'),('NEH','尼希米记','Nehemiah'),('EST','以斯帖记','Esther'),('JOB','约伯记','Job'),('PSA','诗篇','Psalms'),('PRO','箴言','Proverbs'),('ECC','传道书','Ecclesiastes'),('SNG','雅歌','Song of Solomon'),('ISA','以赛亚书','Isaiah'),('JER','耶利米书','Jeremiah'),('LAM','耶利米哀歌','Lamentations'),('EZK','以西结书','Ezekiel'),('DAN','但以理书','Daniel'),('HOS','何西阿书','Hosea'),('JOL','约珥书','Joel'),('AMO','阿摩司书','Amos'),('OBA','俄巴底亚书','Obadiah'),('JON','约拿书','Jonah'),('MIC','弥迦书','Micah'),('NAM','那鸿书','Nahum'),('HAB','哈巴谷书','Habakkuk'),('ZEP','西番雅书','Zephaniah'),('HAG','哈该书','Haggai'),('ZEC','撒迦利亚书','Zechariah'),('MAL','玛拉基书','Malachi'),('MAT','马太福音','Matthew'),('MRK','马可福音','Mark'),('LUK','路加福音','Luke'),('JHN','约翰福音','John'),('ACT','使徒行传','Acts'),('ROM','罗马书','Romans'),('1CO','哥林多前书','1 Corinthians'),('2CO','哥林多后书','2 Corinthians'),('GAL','加拉太书','Galatians'),('EPH','以弗所书','Ephesians'),('PHP','腓立比书','Philippians'),('COL','歌罗西书','Colossians'),('1TH','帖撒罗尼迦前书','1 Thessalonians'),('2TH','帖撒罗尼迦后书','2 Thessalonians'),('1TI','提摩太前书','1 Timothy'),('2TI','提摩太后书','2 Timothy'),('TIT','提多书','Titus'),('PHM','腓利门书','Philemon'),('HEB','希伯来书','Hebrews'),('JAS','雅各书','James'),('1PE','彼得前书','1 Peter'),('2PE','彼得后书','2 Peter'),('1JN','约翰一书','1 John'),('2JN','约翰二书','2 John'),('3JN','约翰三书','3 John'),('JUD','犹大书','Jude'),('REV','启示录','Revelation')]
SOURCES={'en':'engwebu','cn':'cmn-cu89s'}
def parse(path):
    data={}
    with zipfile.ZipFile(path) as z:
        name=next(n for n in z.namelist() if n.endswith('_vpl.xml'))
        for e in ET.fromstring(z.read(name)):
            b,c,v=e.get('b'),e.get('c'),e.get('v')
            if not b or not c or not v: continue
            data.setdefault((b,int(c)),[]).append({'n':v,'text':''.join(e.itertext()).strip()})
    return data
def build(source,out):
    out.mkdir(parents=True,exist_ok=True)
    editions={}; hashes={}
    for lang,id in SOURCES.items():
        p=source/(lang+'.zip')
        if not p.exists():
            url=f'https://ebible.org/Scriptures/{id}_vpl.zip'
            with urllib.request.urlopen(url,timeout=90) as r:p.write_bytes(r.read())
        hashes[id]=hashlib.sha256(p.read_bytes()).hexdigest()
        editions[lang]=parse(p)
    books=[]
    for i,(b,zh,en) in enumerate(BOOKS):
        chapters=sorted(c for book,c in editions['en'] if book==b)
        assert chapters==list(range(1,max(chapters)+1)),(b,chapters)
        assert set(chapters)=={c for book,c in editions['cn'] if book==b},b
        books.append({'id':b,'zh':zh,'en':en,'chapters':len(chapters),'testament':'OT' if i<39 else 'NT'})
        for c in chapters:
            rows={k:editions[k][b,c] for k in SOURCES}
            assert all(rows.values()),(b,c)
            path=out/b;path.mkdir(exist_ok=True)
            (path/f'{c}.json').write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
    assert len(books)==66 and sum(b['chapters'] for b in books)==1189
    assert next(b for b in books if b['id']=='LUK')['chapters']==24
    (out/'index.json').write_text(json.dumps({'books':books,'sources':hashes},ensure_ascii=False),encoding='utf-8')
    print('Validated:',len(books),'books,',sum(b['chapters'] for b in books),'chapters; Luke 24')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=pathlib.Path,default=pathlib.Path('data/bible-source'));p.add_argument('--out',type=pathlib.Path,default=pathlib.Path('site/library-data'));a=p.parse_args();a.source.mkdir(parents=True,exist_ok=True);build(a.source,a.out)
