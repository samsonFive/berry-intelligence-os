const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const source = fs.readFileSync(path.join(__dirname, '../app/static/company_profile.js'), 'utf8');

function render(href, {profile = true, anchors = []} = {}) {
  const replacements = [];
  const events = {};
  const location = {href, replace(value) { replacements.push(value); this.href = value; }};
  const tab = new URL(href).searchParams.get('tab') || 'overview';
  const context = {URL, document: {
    querySelector(selector) {
      if (selector === '[data-company-profile]') return profile ? {} : null;
      if (selector === '.company-tabs [aria-current="page"]') return {href: '?tab=' + tab};
      throw new Error('Unexpected selector: ' + selector);
    },
    getElementById(id) { return anchors.includes(id) ? {} : null; },
  }, window: {location, addEventListener(event, callback) { events[event] = callback; }}};
  vm.runInNewContext(source, context);
  return {url: new URL(location.href), replacements, events};
}

const start = 'https://example.test/entities/company/company-a?tab=intelligence&berry=berry-strawberry&berry=berry-blueberry&return_to=%2Fentities%2Fcompany%3Fq%3Dberry&saved=1';
for (const [fragment, tab] of Object.entries({varieties: 'varieties', 'geographic-activity': 'regions', 'current-reporting': 'news', people: 'people', snapshot: 'overview', 'identity-structure': 'details'})) {
  const result = render(start + '#' + fragment);
  assert.equal(result.url.searchParams.get('tab'), tab);
  assert.deepEqual(result.url.searchParams.getAll('berry'), ['berry-strawberry', 'berry-blueberry']);
  assert.equal(result.url.searchParams.get('return_to'), '/entities/company?q=berry');
  assert.equal(result.url.searchParams.get('saved'), '1');
  assert.equal(result.url.hash, '');
  assert.equal(result.replacements.length, 1);
  assert.equal(render(result.url.href).replacements.length, 0, 'Rewritten bookmark must be idempotent');
}

for (const [fragment, anchor] of Object.entries({'what-changed': 'intelligence-timeline', 'bottom-line': 'company-analysis', 'feed-first-intelligence': 'company-research-detail', 'competitive-moves': 'company-review-work', network: 'company-relationships'})) {
  const result = render(start + '#' + fragment, {anchors: [anchor]});
  assert.equal(result.url.hash, '#' + anchor);
  assert.equal(render(result.url.href).replacements.length, 0);
}
const fallback = render(start + '#open-signals');
assert.equal(fallback.url.hash, '#company-research-detail', 'Read-only profile has a valid stable fallback');
const first = render('https://example.test/entities/company/company-a?berry=x#network');
assert.equal(first.url.searchParams.get('tab'), 'intelligence');
assert.equal(first.url.hash, '#network');
const second = render(first.url.href, {anchors: ['company-relationships']});
assert.equal(second.url.hash, '#company-relationships');
assert.equal(render(second.url.href).replacements.length, 0);

for (const fragment of ['company-analysis', 'intelligence-timeline', 'company-review-work', 'company-research-detail', 'unknown', '%E0%A4%A']) {
  assert.equal(render(start + '#' + fragment).replacements.length, 0, 'Current/unknown hashes must stay unchanged');
}
assert.equal(render(start + '#varieties', {profile: false}).replacements.length, 0);
assert.equal(render('https://example.test/entities/variety/example#people').replacements.length, 0);
const changed = render(start);
changed.events.hashchange();
assert.equal(changed.replacements.length, 0);
console.log('Company profile bookmark compatibility checks passed');
