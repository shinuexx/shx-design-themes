// Run with: npm test

import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { ROOT, UNKNOWN, create, fullVersion, manifestVersion, sourceHash, summaryOf } from '../scripts/build-info.mjs';
import { Color, SHX } from '../src/palette.mjs';
import { buildTheme, syntaxOf } from '../src/theme.mjs';

const theme = buildTheme();
const known = new Set(JSON.parse(readFileSync(join(ROOT, 'src', 'color-keys.json'), 'utf8')).keys);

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
  const { comment, brace, ...roles } = syntaxOf(SHX);
  for (const [role, color] of Object.entries(roles)) assert.ok(color.contrast(bg) >= 4.5, role);
  assert.ok(comment.contrast(bg) >= 3, 'comment');
});

test('versions follow shx.build-info', () => {
  const info = (sha, dirty = false) => ({ gitShaShort: sha, gitDirty: dirty, sourceHash: 'src-0123456789ab' });
  assert.equal(fullVersion('1.0.0', info('f0112bf')), '1.0.0');
  assert.equal(fullVersion('1.0.0-SNAPSHOT', info('f0112bf')), '1.0.0-SNAPSHOT+f0112bf');
  assert.equal(fullVersion('1.0.0-SNAPSHOT', info('f0112bf', true)), '1.0.0-SNAPSHOT+f0112bf.dirty');
  assert.equal(fullVersion('1.0.0-SNAPSHOT', info(UNKNOWN)), '1.0.0-SNAPSHOT+src-0123456789ab');
  assert.equal(manifestVersion('1.2.3-SNAPSHOT'), '1.2.3');
});

test('summary matches the generated module format', () => {
  const pkg = { displayName: 'ShX Theme', version: '1.0.0-SNAPSHOT', engines: { vscode: '^1.90.0' }, repository: { url: 'x' } };
  const b = create(pkg, { channel: 'local', gitSha: UNKNOWN, gitShaShort: UNKNOWN, gitDirty: false, gitRef: UNKNOWN,
    commitTime: null, sourceHash: 'src-0123456789ab' });
  assert.equal(summaryOf(b), 'ShX Theme 1.0.0-SNAPSHOT+src-0123456789ab (local, unknown, src-0123456789ab)');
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
