import unittest
from build_study import compile_rules,match_rules,match_vocab,segments,cloze,low_value_words
from study_rules import VOCAB,GRAMMAR
class Study(unittest.TestCase):
    def test_vocab(self):
        rules=compile_rules(VOCAB,['label','form','meaning','contrast','example','translation'])
        self.assertGreater(len(rules),200)
        for _,r in rules:self.assertTrue(all(r.values()))
        for text,expected in [('They cast lots.','cast lots'),('She gave birth to her son.','gave birth'),('In the beginning, God created the heavens and the earth.','In the beginning')]:
            matches=match_rules(text,rules,4)
            self.assertIn(expected,[s for _,s in matches])
    def test_phrase_priority_filters_elementary_words(self):
        rules=compile_rules(VOCAB,['label','form','meaning','contrast','example','translation'])
        text="Now when Jesus was born in Bethlehem of Judea in the days of King Herod, behold, wise men from the east came to Jerusalem, saying,"
        matched=[x for _,x in match_vocab(text,rules)]
        self.assertIn("wise men",matched)
        self.assertIn("in the days of",matched)
        self.assertIn("behold",matched)
        self.assertNotIn("men",matched)
        self.assertNotIn("days",matched)
        self.assertNotIn("came",matched)
        self.assertEqual(match_vocab("The men came.",rules),[])
        # A lookup still exists, even though the standalone word is not suggested.
        self.assertTrue(any(p.fullmatch("men") for p,_ in rules))
        q=cloze(text,["men","came","days","east","star"],"MAT:2:1",["wise men","behold"],["wise men","chief priests"])
        self.assertEqual(q["answer"],"wise men")
    def test_matthew_2_6_and_dictionary_fallback(self):
        rules=compile_rules(VOCAB,['label','form','meaning','contrast','example','translation'])
        text="You Bethlehem, land of Judah, are in no way least among the princes of Judah; for out of you shall come a governor who shall shepherd my people, Israel."
        dictionary={
            "governor":{"word":"governor","lemma":"governor","pos":"n.","translation":"n. 州长, 总督, 统治者"},
            "bethlehem":{"word":"bethlehem","lemma":"bethlehem","pos":"n.","translation":"n. 伯利恒"},
            "judah":{"word":"judah","lemma":"judah","pos":"n.","translation":"n. 犹大"},
            "israel":{"word":"israel","lemma":"israel","pos":"n.","translation":"n. 以色列"},
            "lands":{"lemma":"land","pos":"n.","translation":"土地"},
            "telling":{"lemma":"tell","pos":"v.","translation":"告诉"},
        }
        matched=match_vocab(text,rules,dictionary=dictionary,frequency={"governor":40},lowercase={"governor","least","princes","shepherd","land","way","people"})
        self.assertEqual({p[1] for p in matched},{"in no way","least","princes","governor","shepherd"})
        self.assertEqual(next(p for p in matched if p[1]=="governor"),[None,"governor","州长, 总督, 统治者"])
        shepherd=next(p[0] for p in matched if p[1]=="shepherd")
        self.assertIn("牧养",rules[shepherd][1]["meaning"])
        self.assertTrue(rules[shepherd][1]["form"].startswith("动词"))
        self.assertIn("telling",low_value_words(dictionary))
        self.assertEqual(match_vocab("They are telling people in the land.",rules,dictionary=dictionary),[])
        self.assertNotIn("牧养；带领、照管",[rules[p[0]][1]["meaning"] for p in match_vocab("The shepherd watched.",rules) if p[0] is not None])
    def test_dictionary_frequency_and_names(self):
        dictionary={w:{"lemma":w,"pos":"n.","translation":"n. 词义"} for w in ("counselor","abda","mourning","sadness","nation","obscurity")}
        dictionary["abda"].update(context_only=True)
        matches=match_vocab("Abda counselor mourning sadness nation obscurity",[],limit=2,dictionary=dictionary,
                            frequency={"counselor":16,"mourning":8,"sadness":400,"nation":900,"obscurity":1},
                            lowercase={"counselor","mourning","sadness","nation","obscurity"})
        self.assertEqual([p[1] for p in matches],["mourning","counselor"])
        self.assertTrue(all(p[0] is None for p in matches))
    def test_grammar(self):
        rules=compile_rules(GRAMMAR,['label','cue','example','translation'])
        for _,r in rules:self.assertTrue(all(r.values()))
        self.assertTrue(match_rules('The door was opened by him.',rules,3))
        self.assertTrue(match_rules('Unless you hurry, you will miss the bus.',rules,3))
    def test_reading_preserves_quotes(self):
        text = '“Where is he who is born King of the Jews? For we saw his star in the east, and have come to worship him.”'
        self.assertEqual(segments(text), [text])
    def test_reading_and_quiz(self):
        text='In the beginning, God created the heavens and the earth.'
        self.assertEqual(' '.join(segments(text)),text)
        q=cloze(text,['created','heaven','earth','opened'],'GEN:1:1')
        self.assertIn(q['answer'],text)
        self.assertEqual(q['options'].count(q['answer']),1)
        self.assertIn('_____',q['prompt'])
        self.assertIsNone(cloze('and the that.', ['and','that','the'],'short'))
        family = 'Abraham became the father of Isaac. Isaac became the father of Jacob.'
        self.assertIsNone(cloze(family, ['abraham', 'isaac', 'jacob', 'became', 'appointed'],
                                'MAT:1:2', ['became the father of'], ['became the father of', 'gave thanks']))
        q=cloze('They cast lots.', ['cast','lots','found'],'phrase',['cast lots'],['cast lots','gave thanks','took care'])
        self.assertEqual(q['answer'],'cast lots')
        self.assertEqual(len(set(x.casefold() for x in q['options'])),len(q['options']))
if __name__=='__main__':unittest.main()
