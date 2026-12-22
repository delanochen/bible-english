let practiceDeck = [];
let practiceDeckKey = null;
let practiceOwner = null;
let practiceRound = null;
let practiceLoading = false;

function reviewFor(word) {
  return Object.hasOwn(state.reviews, word) ? state.reviews[word] : null;
}

function loadPracticeDeck() {
  const owner = typeof accountUser === 'undefined' ? null : accountUser?.id ?? null;
  const key = JSON.stringify([owner, state.saved]);
  if (key === practiceDeckKey) {
    renderSavedEntries();
    if (!practiceRound || !$('#word-practice').firstChild) renderPractice();
    return;
  }
  if (owner !== practiceOwner) practiceRound = null;
  practiceOwner = owner;
  practiceDeckKey = key;
  practiceDeck = [];
  practiceLoading = true;
  renderSavedEntries();
  renderPractice();
  VocabularyPractice.deck(state.saved, getWord).then(cards => {
    if (practiceDeckKey !== key) return;
    practiceDeck = cards;
    practiceLoading = false;
    if (page !== 'words') return;
    renderSavedEntries();
    renderPractice();
  });
}

function renderSavedEntries() {
  const target = $('#saved-entries');
  if (!target) return;
  $('#word-summary').textContent = practiceLoading ? '正在整理收藏…' : '已收藏 ' + practiceDeck.length + ' 个词和词组';
  const q = VocabularyPractice.normalize(wordFilter);
  const matches = practiceDeck.filter(c =>
    [c.word, c.meaning, ...c.sources].some(value => VocabularyPractice.normalize(value).includes(q)));
  target.innerHTML = matches.map(c => {
    const variants = c.sources.filter(word => VocabularyPractice.normalize(word) !== c.word);
    const review = reviewFor(c.word);
    const status = !review ? '未练习' : review.due <= Date.now() ? '待复习' :
      '下次复习 ' + new Date(review.due).toLocaleString('zh-CN', {month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit'});
    return '<div class="word-row"><div><strong>' + esc(c.word) + '</strong>' +
      '<p>' + esc(c.meaning || '暂无离线释义') + '</p><small>' + esc(status) +
      (variants.length ? ' · 经文词形 ' + esc(variants.join('、')) : '') + '</small></div>' +
      '<button class="tiny" data-say="' + esc(c.word) + '" aria-label="朗读 ' + esc(c.word) + '">🔊</button>' +
      '<button class="tiny" data-open-word="' + esc(c.sources[0]) + '">精讲</button>' +
      '<button class="tiny" data-remove-vocab="' + esc(c.word) + '">移除</button></div>';
  }).join('') || '<p class="subtle">' + (practiceLoading ? '正在读取离线词典…' :
    practiceDeck.length ? '没有匹配的词。' : '从读经页收藏单词，即可在这里练习。') + '</p>';
}

function dueCards() {
  const now = Date.now();
  return practiceDeck.filter(c => (reviewFor(c.word)?.due ?? 0) <= now)
    .sort((a, b) => (reviewFor(a.word)?.due ?? now) - (reviewFor(b.word)?.due ?? now));
}

function renderPractice(focus = false) {
  const el = $('#word-practice');
  if (!el) return;
  const round = practiceRound;
  const card = round?.cards[round.index];
  $('#saved-list').hidden = Boolean(card);
  const due = dueCards();
  if (card) {
    const feedback = round.feedback;
    const hint = card.meaning.replace(/[a-z]+(?:['’][a-z]+)?/gi, token =>
      card.word.split(' ').includes(token.toLowerCase()) ? '…' : token);
    el.innerHTML = '<div class="row"><h2>拼写练习</h2><button type="button" data-practice="stop">结束本轮</button></div>' +
      '<p class="subtle">第 ' + (round.index + 1) + ' / ' + round.cards.length + ' 题</p>' +
      (feedback ? '<div class="example" role="status"><strong>' + (feedback.correct ? '拼写正确' : '正确拼写：' + esc(card.word)) +
        '</strong>' + (feedback.typed && !feedback.correct ? '<p>你写的是 ' + esc(feedback.typed) + '</p>' : '') +
        '<p>' + esc(card.meaning) + '</p><p>' + esc(feedback.schedule) + '</p></div>' +
        '<div class="controls"><button data-say="' + esc(card.word) + '">🔊 听发音</button>' +
        '<button class="primary" data-practice="next">下一题</button></div>' :
        '<form id="spelling-form"><label for="spelling-answer">' + (hint.trim() ? '根据释义拼写' : '听发音后拼写') +
        '（填写原形）</label>' + (hint.trim() ? '<p class="meaning">' + esc(hint) + '</p>' : '') +
        '<div class="controls"><input id="spelling-answer" required maxlength="100" autocomplete="off" autocapitalize="none" spellcheck="false" lang="en">' +
        '<button type="button" data-listen-vocab>🔊 听发音</button>' +
        '<button type="submit" class="primary">检查拼写</button>' +
        '<button type="button" data-practice="skip">想不起来</button></div></form>');
  } else {
    const completed = round ? '<p role="status">本轮完成。首次拼对 ' + round.correct + ' / ' + round.cards.length + ' 题。</p>' : '';
    const next = practiceDeck.map(c => reviewFor(c.word)?.due).filter(t => t > Date.now()).sort((a,b) => a-b)[0];
    el.innerHTML = '<h2>间隔复习</h2>' + completed +
      '<p>' + (practiceLoading ? '正在准备练习…' : '待复习 ' + due.length + ' 个' +
        (!due.length && next ? ' · 下次复习 ' + esc(new Date(next).toLocaleString('zh-CN')) : '')) + '</p>' +
      '<div class="controls"><button class="primary" data-practice="due"' + (!due.length ? ' disabled' : '') +
      '>开始到期复习</button><button data-practice="extra"' + (!practiceDeck.length ? ' disabled' : '') +
      '>自由练习</button></div>';
  }
  if (focus) el.querySelector('#spelling-answer, [data-practice="next"], [data-practice="due"]:enabled, [data-practice="extra"]:enabled')?.focus();
}

function checkSpelling(typed) {
  const round = practiceRound;
  const card = round?.cards[round.index];
  if (!card || round.feedback) return;
  const correct = Boolean(typed) && VocabularyPractice.normalize(typed) === card.word;
  if (correct) round.correct++;
  let schedule = '自由练习不影响复习计划。';
  if (round.scheduled) {
    const review = VocabularyPractice.grade(reviewFor(card.word), correct);
    state.reviews = {...state.reviews, [card.word]:review};
    persist();
    recordEvent('review', state.verse, card.word, correct ? '拼写正确' : '需要重练');
    schedule = correct ? '下次复习 ' + new Date(review.due).toLocaleString('zh-CN') : '5 分钟后加入待复习。';
  }
  round.feedback = {correct, typed, schedule};
  renderSavedEntries();
  renderPractice(true);
}

document.addEventListener('submit', e => {
  if (e.target.id !== 'spelling-form') return;
  e.preventDefault();
  const typed = $('#spelling-answer').value.trim();
  if (typed) checkSpelling(typed);
});

document.addEventListener('click', e => {
  const button = e.target.closest('button');
  if (!button || page !== 'words') return;
  if (button.hasAttribute('data-listen-vocab')) {
    const current = practiceRound?.cards[practiceRound.index];
    if (current) speech(current.word);
    return;
  }
  const removed = button.dataset.removeVocab;
  if (removed) {
    const card = practiceDeck.find(c => c.word === removed);
    if (!card) return;
    state.saved = state.saved.filter(w => !card.sources.includes(w));
    practiceRound = null;
    persist();
    render();
    return;
  }
  switch (button.dataset.practice) {
    case 'due':
    case 'extra': {
      const scheduled = button.dataset.practice === 'due';
      const pool = scheduled ? dueCards() : [...practiceDeck];
      if (!scheduled) {
        for (let i = pool.length - 1; i > 0; i--) {
          const j = Math.floor(Math.random() * (i + 1));
          [pool[i], pool[j]] = [pool[j], pool[i]];
        }
      }
      const cards = pool.slice(0, 20);
      if (!cards.length) return;
      practiceRound = {cards, scheduled, index:0, correct:0, feedback:null};
      $('#saved-list').open = false;
      break;
    }
    case 'stop':
      practiceRound = null;
      break;
    case 'next':
      if (!practiceRound?.feedback) return;
      practiceRound.index++;
      practiceRound.feedback = null;
      break;
    case 'skip':
      checkSpelling('');
      return;
    default:
      return;
  }
  renderPractice(true);
});

setInterval(() => {
  if (typeof page !== 'undefined' && page === 'words' && !practiceRound?.cards[practiceRound.index] &&
      !document.activeElement?.closest('#word-practice, #saved-list')) {
    renderPractice();
    renderSavedEntries();
  }
}, 15000);
