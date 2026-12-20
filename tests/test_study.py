import unittest
from build_study import compile_rules,match_rules,match_vocab,segments,cloze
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
        q=cloze('They cast lots.', ['cast','lots','found'],'phrase',['cast lots'],['cast lots','gave thanks','took care'])
        self.assertEqual(q['answer'],'cast lots')
        self.assertEqual(len(set(x.casefold() for x in q['options'])),len(q['options']))
if __name__=='__main__':unittest.main()
