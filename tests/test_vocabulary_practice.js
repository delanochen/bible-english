const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

(async () => {
  const dictionary = {
    apostles: {lemma:'apostle', lemma_exchange:'s:apostles', lemma_translation:'使徒'},
    baptizer: {lemma:'baptize', exchange:'0:baptize', translation:'施洗者'},
    news: {lemma:'new', derived:true, lemma_exchange:'r:newer'}
  };
  const context = vm.createContext({
    BibleDictionary:{lookup:async word => dictionary[word] || null}
  });
  for (const name of ['word-forms.js', 'vocabulary-practice.js']) {
    vm.runInContext(fs.readFileSync(path.join(__dirname, '../site', name), 'utf8'), context);
  }
  const practice = vm.runInContext('VocabularyPractice', context);
  const cards = await practice.deck([
    'Shepherds', 'shepherded', 'shepherding', 'shepherd', 'wrote', 'written',
    'children', 'chief priests', 'apostles', 'baptizer', 'news'
  ], word => word === 'chief priests' ? {meaning:'祭司长'} : null);
  assert.deepEqual(Array.from(cards, card => card.word), [
    'shepherd', 'write', 'child', 'chief priest', 'apostle', 'baptizer', 'news'
  ]);
  assert.equal(cards[0].sources.length, 4);
  assert.equal(cards[3].meaning, '祭司长');
  assert.equal(cards[4].meaning, '使徒');
  assert.equal(practice.normalize('  Chief   Priest  '), 'chief priest');
  let now = 1000;
  let review = null;
  for (const days of [0.5, 1, 2, 4, 7, 15, 30, 30]) {
    review = practice.grade(review, true, now);
    assert.equal(review.due - now, days * 86400000);
    now = review.due;
  }
  const missed = practice.grade(review, false, now);
  assert.equal(missed.step, -1);
  assert.equal(missed.due - now, 300000);
  assert.equal(practice.grade(missed, true, missed.due).step, 0);
  const round = practice.startRound(cards.slice(0, 4), 'new');
  assert.equal(round.preview, true);
  assert.equal(round.total, 4);
  practice.attempt(round, false);
  assert.deepEqual(Array.from(round.cards, card => card.word),
    ['shepherd', 'write', 'child', 'shepherd', 'chief priest']);
  assert.equal(round.cards[3].retry, true);
  round.index = 1;
  practice.attempt(round, true);
  round.index = 2;
  practice.attempt(round, false);
  round.index = 3;
  practice.attempt(round, true);
  round.index = 4;
  practice.attempt(round, true);
  round.index = 5;
  practice.attempt(round, false);
  assert.equal(round.cards.length, 6);
  assert.equal(round.correct, 2);
  assert.equal(round.corrected, 1);
  assert.equal(round.remaining, 1);
  assert.equal(practice.startRound(cards, 'due').preview, false);
  console.log('PASS: vocabulary grouping, spelling, review intervals and same-round retries.');
})().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
