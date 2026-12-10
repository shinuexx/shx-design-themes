// Run with: npm test

import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, relative, sep } from 'node:path';
import test from 'node:test';
import { ROOT, UNKNOWN, create, fullVersion, manifestVersion, sourceFiles, sourceHash, summaryOf } from '../scripts/build-info.mjs';
import { ANSI, ANSI_NAMES, Color, GOLDEN_FILE, RESOLVED, SHX, resolve, resolvedJson } from '../src/palette.mjs';
import { buildTheme, syntaxOf, terminalColors } from '../src/theme.mjs';

const theme = buildTheme();
const known = new Set(JSON.parse(readFileSync(join(ROOT, 'src', 'color-keys.json'), 'utf8')).keys);

test('the shared palette evaluates exactly as in the Visual Studio and JetBrains builds', () => {
  assert.deepEqual(resolvedJson(RESOLVED), JSON.parse(readFileSync(GOLDEN_FILE, 'utf8')));
});

test('palette expressions', () => {
  const doc = {
    tokens: { bg: '#000000', text: '#FFFFFF', a: '#FF0000' },
    derived: { half: { alpha: ['a', 0.5] }, flat: { over: ['half', 'bg'] }, soft: { soft: ['a'] }, tint: { tint: ['a', 0.25] } },
    syntax: { list: ['a', '#00FF00'] },
    contrast: { text: 4.5, deemphasised: 3 },
  };
  const r = resolve(doc);
  assert.equal(r.derived.half.hex, '#FF000080');
  assert.equal(r.derived.flat.hex, '#800000');
  assert.equal(r.derived.soft.hex, '#FF7F7F');
  assert.equal(r.derived.tint.hex, '#400000');
  assert.deepEqual(r.syntax.list.map((c) => c.hex), ['#FF0000', '#00FF00']);
  for (const bad of [{ mix: ['a'] }, { nope: ['a'] }, 'missing', { alpha: ['a', 'x'] }]) {
    assert.throws(() => resolve({ ...doc, derived: { x: bad } }), Error, JSON.stringify(bad));
  }
});

test('contrast thresholds are validated', () => {
  // A missing or lowered threshold must fail, not silently weaken the contrast checks.
  const doc = { tokens: { bg: '#000000', text: '#FFFFFF' }, derived: {}, syntax: {} };
  assert.deepEqual(resolve({ ...doc, contrast: { text: 7, deemphasised: 4.5 } }).contrast, { text: 7, deemphasised: 4.5 });
  const bad = [undefined, null, [], {}, { text: 4.5 }, { deemphasised: 3 }, { text: '4.5', deemphasised: 3 },
    { text: true, deemphasised: 3 }, { text: NaN, deemphasised: 3 }, { text: Infinity, deemphasised: 3 },
    { text: 4.4, deemphasised: 3 }, { text: 4.5, deemphasised: 2.9 }, { text: 22, deemphasised: 3 },
    { text: 4.5, deemphasised: 5 }, { text: 4.5, deemphasised: 3, deemphasized: 3 }];
  for (const contrast of bad) {
    assert.throws(() => resolve({ ...doc, contrast }), Error, JSON.stringify(contrast));
  }
});

test('shared validation cases (palette/test-cases.json)', () => {
  // The palettes the Python, Node and Kotlin evaluators must accept or reject alike.
  const cases = JSON.parse(readFileSync(join(GOLDEN_FILE, '..', 'test-cases.json'), 'utf8'));
  for (const c of cases.cases) {
    const doc = { ...cases.base, ...c.set };
    for (const key of c.remove ?? []) delete doc[key];
    if (c.valid) {
      assert.equal(Object.keys(resolve(doc).ansi).length, c.ansi, c.name);
    } else {
      assert.throws(() => resolve(doc), Error, c.name);
    }
  }
});

test('the integrated terminal uses the palette\'s 16 ANSI colours', () => {
  assert.deepEqual(Object.keys(ANSI), [...ANSI_NAMES]);
  assert.equal(theme.colors['terminal.ansiRed'], ANSI.red.hex);
  assert.equal(theme.colors['terminal.ansiBrightWhite'], ANSI.brightWhite.hex);
  // Optional in the palette file, but the theme needs the section
  assert.throws(() => terminalColors({}), /"ansi" section/);
  assert.throws(() => terminalColors({ ...ANSI, extra: ANSI.red }), /"ansi" section/);
});

test('every workbench colour id is one VS Code registers', () => {
  assert.deepEqual(Object.keys(theme.colors).filter((k) => !known.has(k)), []);
});

test('colours are #RRGGBB or #RRGGBBAA', () => {
  for (const [key, value] of Object.entries(theme.colors)) assert.match(value, /^#[0-9A-F]{6}([0-9A-F]{2})?$/, key);
});

test('brand colours land where expected', () => {
  assert.equal(theme.colors['editor.background'], '#070D18');
  assert.equal(theme.colors['titleBar.activeBackground'], '#0B1020');
  assert.equal(theme.colors['sideBar.background'], '#111827');
  assert.equal(theme.colors['button.background'], '#38BDF8');
  assert.equal(theme.colors['button.foreground'], '#0B1020');
  assert.equal(theme.colors['statusBar.debuggingBackground'], '#F472B6');
  assert.equal(theme.semanticTokenColors.function, '#34D399');
  assert.equal(theme.semanticTokenColors.keyword, '#A78BFA');
});

test('operators and variables get their own colours', () => {
  const x = syntaxOf(SHX);
  const operators = theme.tokenColors.find((r) => r.scope.includes('keyword.operator'));
  assert.equal(operators.settings.foreground, x.operator.hex);
  assert.ok(theme.tokenColors.some((r) => r.scope.includes('punctuation.separator.scope-resolution')));
  assert.equal(theme.semanticTokenColors['variable.local'], x.local.hex);
  assert.equal(theme.semanticTokenColors['variable.global'], x.global.hex);
  assert.notEqual(x.local.hex, x.text.hex);
});

test('syntax colours are readable on the editor background', () => {
  const bg = Color.hex(theme.colors['editor.background']);
  // excluded (inactive preprocessor branches) is dimmed on purpose and not used by the VS Code theme.
  const { comment, brace, excluded, ...roles } = syntaxOf(SHX);
  for (const [role, color] of Object.entries(roles)) assert.ok(color.contrast(bg) >= 4.5, role);
  assert.ok(comment.contrast(bg) >= 3, 'comment');
});

test('versions follow shx.build-info', () => {
  const info = (sha, dirty = false) => ({ gitShaShort: sha, gitDirty: dirty, sourceHash: 'src-0123456789ab' });
  assert.equal(fullVersion('1.0.0', info('f0112bf')), '1.0.0');
  assert.equal(fullVersion('1.0.0-SNAPSHOT', info('f0112bf')), '1.0.0-SNAPSHOT+f0112bf');
  assert.equal(fullVersion('1.0.0-SNAPSHOT', info('f0112bf', true)), '1.0.0-SNAPSHOT+f0112bf.dirty');
  assert.equal(fullVersion('1.0.0-SNAPSHOT', info(UNKNOWN)), '1.0.0-SNAPSHOT+src-0123456789ab');
  assert.equal(manifestVersion('1.2.3-SNAPSHOT', 45), '1.2.3-dev.45');
  assert.equal(manifestVersion('1.2.3-rc.2', 45), '1.2.3-rc.2');
  assert.equal(manifestVersion('1.2.3', 45), '1.2.3');
  for (const bad of ['1.2', '1.2.3-beta', '1.2.3-rc.0', '1.2.3-SNAPSHOT+x']) {
    assert.throws(() => manifestVersion(bad, 1), /Version must be/, bad);
  }
});

test('manifest versions of a release cycle follow semver precedence: dev < rc < release', () => {
  // Same comparison VS Code applies (semver): numeric identifiers numerically, others in ASCII order.
  const parse = (v) => {
    const [core, pre] = v.split('-');
    return { core: core.split('.').map(Number), pre: pre ? pre.split('.') : null };
  };
  const compare = (a, b) => {
    const x = parse(a), y = parse(b);
    for (let i = 0; i < 3; i++) if (x.core[i] !== y.core[i]) return x.core[i] - y.core[i];
    if (!x.pre || !y.pre) return (x.pre ? -1 : 0) - (y.pre ? -1 : 0);
    for (let i = 0; i < Math.max(x.pre.length, y.pre.length); i++) {
      const [p, q] = [x.pre[i], y.pre[i]];
      if (p === undefined || q === undefined) return p === undefined ? -1 : 1;
      if (p === q) continue;
      const [np, nq] = [/^\d+$/.test(p), /^\d+$/.test(q)];
      if (np && nq) return Number(p) - Number(q);
      if (np !== nq) return np ? -1 : 1;
      return p < q ? -1 : 1;
    }
    return 0;
  };
  const cycle = [['1.0.0-SNAPSHOT', 40], ['1.0.0-SNAPSHOT', 41], ['1.0.0-rc.1', 41], ['1.0.0-rc.2', 43],
    ['1.0.0', 43], ['1.0.1-SNAPSHOT', 44]].map(([base, n]) => manifestVersion(base, n));
  assert.deepEqual([...cycle].sort(compare), cycle);
  assert.equal(new Set(cycle).size, cycle.length);
});

test('summary matches the generated module format', () => {
  const pkg = { displayName: 'ShX Theme', version: '1.0.0-SNAPSHOT', engines: { vscode: '^1.90.0' }, repository: { url: 'x' } };
  const b = create(pkg, { channel: 'local', gitSha: UNKNOWN, gitShaShort: UNKNOWN, gitDirty: false, gitRef: UNKNOWN,
    commitTime: null, sourceHash: 'src-0123456789ab' });
  assert.equal(summaryOf(b), 'ShX Theme 1.0.0-SNAPSHOT+src-0123456789ab (local, unknown, src-0123456789ab)');
});

test('source hash covers every packaged input', () => {
  const files = sourceFiles().map((f) => relative(ROOT, f).split(sep).join('/'));
  for (const f of ['package.json', 'package-lock.json', 'README.md', 'CHANGELOG.md', '../palette/shx.json', 'scripts/build.mjs', 'src/theme.mjs',
    'assets/icon.png']) {
    assert.ok(files.includes(f), f);
  }
  assert.ok(files.some((f) => f === 'LICENSE' || f === '../LICENSE'), 'LICENSE');
});

test('source hash ignores line endings', () => {
  const dir = mkdtempSync(join(tmpdir(), 'shx-'));
  const file = join(dir, 'a.txt');
  writeFileSync(file, 'one\r\ntwo\r\n');
  const first = sourceHash(dir, [file]);
  writeFileSync(file, 'one\ntwo\n');
  assert.equal(sourceHash(dir, [file]), first);
  assert.match(first, /^src-[0-9a-f]{12}$/);
});
