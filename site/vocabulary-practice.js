const VocabularyPractice = (() => {
  const intervals = [0.5, 1, 2, 4, 7, 15, 30].map(days => days * 86400000);
  const normalize = word => word.trim().toLowerCase().replace(/’/g, "'").replace(/\s+/g, ' ');
  const nounForms = {
    children: ['child', '孩子'], men: ['man', '男人'], women: ['woman', '女人'],
    people: ['person', '人'], feet: ['foot', '脚'], teeth: ['tooth', '牙齿'],
    mice: ['mouse', '老鼠'], geese: ['goose', '鹅'], oxen: ['ox', '公牛'],
    priests: ['priest', '祭司'], princes: ['prince', '王子；首领'],
    churches: ['church', '教会'], cities: ['city', '城市'],
    sheep: ['sheep', '羊'], fish: ['fish', '鱼']
  };

  async function card(surface, noteFor) {
    const word = normalize(surface);
    const note = noteFor(word);
    if (word.includes(' ')) {
      const parts = word.split(' ');
      const last = await card(parts.at(-1), noteFor);
      if (last.noun && last.word !== parts.at(-1)) parts[parts.length - 1] = last.word;
      return {word: parts.join(' '), meaning: note?.meaning || ''};
    }
    if (!/^[a-z]+$/.test(word)) return {word, meaning: note?.meaning || ''};

    const entry = await BibleDictionary.lookup(word).catch(() => null);
    const hits = WordForms.get(word);
    const verb = hits.length === 1 ? hits[0].root : null;
    const noun = Object.hasOwn(nounForms, word) ? nounForms[word] : null;
    // Use dictionary-attested inflections. The lookup's suffix fallback is
    // useful for explanations but can suggest unrelated headwords.
    const forms = (entry?.lemma_exchange || '').split('/').map(pair => pair.split(':'));
    const types = forms.filter(([, values]) => values?.split(/[ ,]+/).includes(word)).map(([kind]) => kind);
    const attested = types.some(kind => ['3', 'p', 'd', 'i', 's'].includes(kind));
    const dictionaryBase = entry?.lemma && entry.lemma !== word && !entry.derived &&
      attested
      ? entry.lemma : null;
    const head = dictionaryBase || noun?.[0] || verb?.base || word;
    const baseNote = head === word ? note : noteFor(head);
    const meaning = (head !== word && entry?.lemma === head && entry.lemma_translation) ||
      (head === noun?.[0] && noun[1]) ||
      (head !== word && head === verb?.base && verb.meaning) ||
      baseNote?.meaning || note?.meaning || (!entry?.derived && entry?.translation) || verb?.meaning || '';
    return {word: head, meaning, noun: Boolean(noun || (dictionaryBase && types.includes('s')))};
  }

  async function deck(saved, noteFor) {
    const groups = new Map();
    for (const [surface, entry] of (await Promise.all(saved.map(async word =>
      [word, await card(word, noteFor)])))) {
      const existing = groups.get(entry.word);
      if (existing) {
        existing.sources.push(surface);
        if (!existing.meaning) existing.meaning = entry.meaning;
      } else {
        groups.set(entry.word, {...entry, sources: [surface]});
      }
    }
    return [...groups.values()];
  }

  function grade(previous, correct, now = Date.now()) {
    const step = correct ? Math.min((previous?.step ?? -1) + 1, intervals.length - 1) : -1;
    return {step, reviewed: now, due: now + (correct ? intervals[step] : 300000)};
  }

  function startRound(cards, mode) {
    return {cards: cards.map(card => ({...card, retry:false})), mode, total:cards.length,
      index:0, correct:0, corrected:0, remaining:0, feedback:null, preview:mode === 'new'};
  }

  function attempt(round, correct) {
    const card = round.cards[round.index];
    if (card.retry) {
      if (correct) round.corrected++;
      else round.remaining++;
    } else if (correct) {
      round.correct++;
    } else {
      round.cards.splice(round.index + 3, 0, {...card, retry:true});
    }
  }

  return {normalize, deck, grade, startRound, attempt};
})();
