export async function playFinal({ command, evaluate, resize, open, capture, check, press, click, fits, report }) {
  const titles = () => evaluate("Array.from(document.querySelectorAll('article:not([hidden]) h2'), h => h.textContent)");
  const visibleFocus = () => evaluate(`(() => {
    const el = document.activeElement; const style = getComputedStyle(el);
    const bounds = el.getBoundingClientRect(); const pixels = parseFloat(style.outlineWidth) + parseFloat(style.outlineOffset);
    return el.matches(':focus-visible') && style.outlineStyle !== 'none' && pixels > 0 &&
      bounds.left - pixels >= 0 && bounds.right + pixels <= innerWidth && bounds.top - pixels >= 0 && bounds.bottom + pixels <= innerHeight;
  })()`);
  for (const [width, height] of [[1440,900], [680,780], [390,844], [320,700]]) {
    await resize(width, height);
    await open('notes/index.html', 'article h2');
    const shown = await titles();
    const study = report.measurements['rows-680'].map(entry => entry.term);
    check(`Implementation preserves all study terms and the reading order at ${width}px`, JSON.stringify(shown) === JSON.stringify(study));
    check(`Handbook reflows without horizontal page overflow at ${width}px`, await fits());
    if (width === 680 || width === 1440) {
      const relation = await evaluate(`(() => { const row=document.querySelectorAll('article')[1];
        return row.querySelector('h2').getBoundingClientRect().top - row.querySelector('.copy').getBoundingClientRect().top; })()`);
      check(`Long term stays aligned with its own definition at ${width}px`, Math.abs(relation) <= 2);
    }
    if (width === 1440 || width === 390) await capture(`handbook-${width}`, 'All three terms, disclosures closed');
  }
  await resize(390,844);
  await open('notes/index.html', 'article h2');
  const fieldRight = () => evaluate("document.querySelector('.field').getBoundingClientRect().right");
  const initialRight = await fieldRight();
  await press('Tab');
  check('First Tab focuses the labeled search input', await evaluate("document.activeElement.id === 'query'") && await visibleFocus());
  const { nodes } = await command('Accessibility.getFullAXTree');
  check('Browser accessibility tree exposes a named searchbox', nodes.some(node => node.role?.value === 'searchbox' && node.name?.value === 'Find a term or process'));
  await command('Input.insertText', { text: 'SEDIMENT' });
  check('Case-insensitive process lookup isolates the long term', JSON.stringify(await titles()) === JSON.stringify(['Slackwater deposits on the inside of a bend']));
  const filteredRight = await fieldRight();
  report.measurements.mobileSearchRight = { initialRight, filteredRight };
  check('Mobile search container stays aligned when filtering removes the scrollbar', Math.abs(initialRight - filteredRight) <= 1);
  await press('Tab');
  check('Clear is reachable after a search', await evaluate("document.activeElement.id === 'clear'"));
  await press('Tab');
  check('Next Tab reaches the matching field mark disclosure', await evaluate("document.activeElement.tagName === 'SUMMARY' && !document.activeElement.closest('article').hidden"));
  await press('Enter');
  check('Keyboard opens the field mark and leaves focus on its toggle', await evaluate("Boolean(document.querySelector('article:not([hidden]) details[open]')) && document.activeElement.tagName === 'SUMMARY'"));
  check('Open record shows the expected observation within the viewport width', await evaluate("document.querySelector('article:not([hidden]) details p').checkVisibility() && document.querySelector('article:not([hidden]) details p').textContent === 'A smooth, pale band sits above the coarser sand.'") && await fits());
  await capture('handbook-field-mark-390', 'Filtered by SEDIMENT, field mark open with keyboard focus');
  await press('Enter');
  check('Closing the observation preserves the query and returns to the matching row', await evaluate("!document.querySelector('details[open]') && document.getElementById('query').value === 'SEDIMENT'") && (await titles()).length === 1);
  await click('#query');
  await command('Input.insertText', { text: 'xyz' });
  check('Unmatched input produces an announced empty state', !(await titles()).length && await evaluate("document.querySelector('[role=status]').textContent === 'No matching entries.'"));
  await capture('handbook-empty-390', 'Search term unmatched, Clear available');
  await click('#clear');
  check('Clear recovers three entries and restores input focus', (await titles()).length === 3 && await evaluate("document.activeElement.id === 'query' && !document.activeElement.value"));

  for (const [width, height] of [[320,700], [360,700], [390,844], [1440,900]]) {
    await resize(width, height);
    await open('transfer/fixed.html', 'work-order button');
    check(`Browser registered and upgraded the work-order component at ${width}px`, await evaluate("document.querySelector('work-order') instanceof customElements.get('work-order')"));
    await press('Tab');
    check(`Repaired submit keeps its focus outline inside the ${width}px viewport`, await evaluate("document.activeElement.type === 'submit'") && await visibleFocus() && await fits());
    const bounds = await evaluate(`(() => { const group=document.querySelector('.actions').getBoundingClientRect();
      const submit=document.querySelector('[type=submit]').getBoundingClientRect(); const reset=document.querySelector('[type=reset]').getBoundingClientRect();
      return { submitWidth: submit.width, groupWidth: group.width, sameRow: Math.abs(reset.top-submit.top) < 1 };
    })()`);
    report.measurements[`component-${width}`] = bounds;
    if (width === 320) check('Repaired 320px primary action wraps inside its original container', bounds.submitWidth <= bounds.groupWidth && !bounds.sameRow);
    if (width === 1440) check('The established desktop toolbar remains one row', bounds.sameRow);
    if (width === 320) await capture('transfer-focus-320', 'Repaired work order, submit focused before submission');
    await evaluate("globalThis.submitEvents = 0; document.addEventListener('submit', () => { globalThis.submitEvents++; });");
    await press('Enter');
    check(`Enter submits once and retains focus on the ${width}px action`, await evaluate("globalThis.submitEvents === 1 && document.querySelector('[role=status]').textContent === 'Transfer confirmed.' && document.activeElement.type === 'submit'") && await visibleFocus());
    if ([320,360,1440].includes(width)) await capture(`transfer-fixed-${width}`, 'Transfer confirmed, original submit retains keyboard focus');
    await press('Tab');
    check(`Reset follows submit in the ${width}px tab order`, await evaluate("document.activeElement.type === 'reset'") && await visibleFocus());
    await press('Enter');
    check(`Keyboard reset clears confirmation at ${width}px`, await evaluate("document.querySelector('[role=status]').textContent === '' && document.activeElement.type === 'reset'"));
  }
}
