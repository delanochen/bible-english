import csv,json,tempfile,unittest,zipfile
from pathlib import Path
from scripts import build_bible_dict as builder
import bible_dictionary as dictionary

class Dictionary(unittest.TestCase):
    def test_build_and_lookup(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);lib=root/"library";(lib/"REV").mkdir(parents=True)
            (lib/"index.json").write_text(json.dumps({"books":[{"id":"REV","chapters":1}],"sources":{"en":"test"}}))
            (lib/"REV/1.json").write_text(json.dumps({"en":[{"n":"1","text":"Counselor mourning Alpha counselors king Foo."}],"cn":[{"n":"1","text":"顾问，悲哀，阿拉法，顾问们，王，弗。"}]}))
            src=root/"dict.csv"
            fields=["word","phonetic","translation","pos","exchange"]
            with src.open("w",encoding="utf-8",newline="") as out:
                writer=csv.writer(out);writer.writerow(fields)
                writer.writerows([["counselor","kaʊnsələr","n. 顾问","","s:counselors"],["mourn","mɔrn","v. 哀悼","","i:mourning"],["mourning","mɔrnɪŋ","n. 哀悼","","0:mourn/1:i"],["alpha","ælfə","n. 阿尔法","",""],["king","kɪŋ","n. 王","",""]])
            lic=root/"LICENSE";lic.write_text("fixture")
            tag=root/"tags.zip"
            with zipfile.ZipFile(tag,"w") as out:
                out.writestr("REV.usfm","\\id REV fixture\n\\c 1\n\\v 1 \\pn 弗\\pn*。")
            report=builder.build(lib,src,lic,tag,{},lib/"dict")
            self.assertEqual(report["surface_count"],6)
            self.assertEqual(report["uncovered"],0)
            self.assertEqual(dictionary.lookup(lib,"Counselor")["translation"],"n. 顾问")
            self.assertEqual(dictionary.lookup(lib,"mourning")["lemma"],"mourn")
            self.assertEqual(dictionary.lookup(lib,"counselors")["lemma"],"counselor")
            self.assertEqual(dictionary.lookup(lib,"king")["lemma"],"king")
            self.assertTrue(dictionary.lookup(lib,"Foo")["context_only"])
            self.assertIsNone(dictionary.lookup(lib,"../../secret"))
            self.assertEqual(dictionary.verify(lib,full=True)["surface_count"],6)
            (lib/"dict/a.json").write_text("broken")
            with self.assertRaises(ValueError):dictionary.verify(lib,full=True)
    def test_single_name_alignment(self):
        c={"abda":{"Abda":1}}
        _,aligned,_=builder.align_names([("GEN",1,"1",["Abda"],"押大")],c,{("GEN",1,"1"):["押大"]})
        self.assertEqual(aligned["abda"]["translation"],"押大（圣经专名）")

if __name__=="__main__":unittest.main()
