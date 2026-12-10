// Builds the ShX colour theme for VS Code. Run through npm so the prebuild hook regenerates BuildInfo:
//
//   npm run build                         snapshot: dist/ShX-Theme-<version>.vsix
//   RELEASE_VERSION=1.0.0 npm run build   release (PowerShell: $env:RELEASE_VERSION='1.0.0'; npm run build)
//   npm run theme                         only themes/ShX-color-theme.json + preview (used by F5)
//
// Steps: BuildInfo -> theme model (src/) -> checks (known colour ids, contrast) -> theme JSON
// -> build/preview.html -> staged extension in build/extension -> VSIX via @vscode/vsce.

import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { GENERATED, ROOT } from './build-info.mjs';
import { CONTRAST, Color, GOLDEN_FILE, RESOLVED, resolvedJson } from '../src/palette.mjs';
import { renderPreview, roleColor } from '../src/preview.mjs';
import { buildTheme } from '../src/theme.mjs';

const THEME_FILE = 'themes/ShX-color-theme.json';

// Contrast thresholds (palette/shx.json, "contrast"). Text and syntax colours meet WCAG AA for normal-size
// text (4.5:1). Comments and line numbers are a deliberate stylistic exception: they are de-emphasised and
// only need 3:1, below WCAG AA.
const TEXT_MIN_CONTRAST = CONTRAST.text;
const DEEMPHASISED_MIN_CONTRAST = CONTRAST.deemphasised;

// Text/background pairs that must stay readable, with their minimum contrast ratio.
const CONTRAST_RULES = [
  ['editor text', 'editor.foreground', 'editor.background', 7],
  ['side bar text', 'sideBar.foreground', 'sideBar.background', 7],
  ['inactive tab', 'tab.inactiveForeground', 'tab.inactiveBackground', 4.5],
  ['line numbers', 'editorLineNumber.foreground', 'editor.background', DEEMPHASISED_MIN_CONTRAST],
  ['button', 'button.foreground', 'button.background', 4.5],
  ['status bar', 'statusBar.foreground', 'statusBar.background', 4.5],
  ['status bar debugging', 'statusBar.debuggingForeground', 'statusBar.debuggingBackground', 4.5],
  ['status bar remote', 'statusBarItem.remoteForeground', 'statusBarItem.remoteBackground', 4.5],
  ['status bar prominent', 'statusBarItem.prominentForeground', 'statusBarItem.prominentBackground', 4.5],
  ['activity bar badge', 'activityBarBadge.foreground', 'activityBarBadge.background', 4.5],
  ['inactive activity icons', 'activityBar.inactiveForeground', 'activityBar.background', 4.5],
  ['terminal text', 'terminal.foreground', 'terminal.background', 7],
];
const SYNTAX_SCOPES = ['keyword', 'keyword.control', 'meta.preprocessor', 'string', 'constant.numeric',
  'constant.character.escape', 'entity.name.type', 'entity.name.function', 'variable.parameter',
  'variable.other.property', 'entity.name.namespace'];

function check(theme) {
  const golden = JSON.parse(readFileSync(GOLDEN_FILE, 'utf8'));
  if (JSON.stringify(resolvedJson(RESOLVED)) !== JSON.stringify(golden)) {
    throw new Error('palette/shx.json evaluates differently from palette/shx.resolved.json: '
      + 'run python3 palette/resolve.py after changing the palette');
  }
  const known = new Set(JSON.parse(readFileSync(join(ROOT, 'src', 'color-keys.json'), 'utf8')).keys);
  const unknown = Object.keys(theme.colors).filter((k) => !known.has(k));
  if (unknown.length) throw new Error(`Unknown VS Code colour ids (typo?): ${unknown.join(', ')}`);

  const failures = [];
  const solid = (hex, base) => {
    const color = Color.hex(hex);
    return color.a < 255 ? color.over(base) : color;
  };
  const editorBg = Color.hex(theme.colors['editor.background']);
  for (const [label, fg, bg, min] of CONTRAST_RULES) {
    const back = solid(theme.colors[bg], editorBg);
    const ratio = solid(theme.colors[fg], back).contrast(back);
    if (ratio < min) failures.push(`${label}: ${ratio.toFixed(2)} < ${min}`);
  }
  for (const scope of SYNTAX_SCOPES) {
    const ratio = Color.hex(roleColor(theme, ['scope', scope])).contrast(editorBg);
    if (ratio < TEXT_MIN_CONTRAST) failures.push(`code ${scope}: ${ratio.toFixed(2)} < ${TEXT_MIN_CONTRAST}`);
  }
  const comment = Color.hex(roleColor(theme, ['scope', 'comment'])).contrast(editorBg);
  if (comment < DEEMPHASISED_MIN_CONTRAST) {
    failures.push(`code comment: ${comment.toFixed(2)} < ${DEEMPHASISED_MIN_CONTRAST} (deliberate exception, below WCAG AA)`);
  }
  for (const [key, value] of Object.entries(theme.semanticTokenColors)) {
    if (typeof value === 'string' && Color.hex(value).contrast(editorBg) < TEXT_MIN_CONTRAST && key !== 'comment') {
      failures.push(`semantic ${key}: ${Color.hex(value).contrast(editorBg).toFixed(2)} < ${TEXT_MIN_CONTRAST}`);
    }
  }
  if (failures.length) throw new Error(`Contrast check failed:\n  ${failures.join('\n  ')}`);
  console.log(`Checks passed: ${Object.keys(theme.colors).length} workbench colours (all known to VS Code), `
    + `${theme.tokenColors.length} token rules, ${Object.keys(theme.semanticTokenColors).length} semantic colours, contrast OK (text and syntax >= ${TEXT_MIN_CONTRAST}:1, WCAG AA; comments and line numbers >= ${DEEMPHASISED_MIN_CONTRAST}:1 by design, below AA)`);
}

async function packageVsix(pkg, info, themeJson) {
  const stage = join(ROOT, 'build', 'extension');
  // The licence lives in the project or, in the monorepo, one level up.
  const license = [join(ROOT, 'LICENSE'), join(ROOT, '..', 'LICENSE')].find((f) => existsSync(f));
  try {
    rmSync(stage, { recursive: true, force: true });
  } catch {
    // a read-only or locked staging folder is simply overwritten below
  }
  mkdirSync(join(stage, 'themes'), { recursive: true });
  mkdirSync(join(stage, 'assets'), { recursive: true });

  // The packaged manifest: only what VS Code reads, with a plain X.Y.Z version and the build in the description.
  const manifest = {
    name: pkg.name,
    displayName: pkg.displayName,
    description: `${pkg.description} Build: ${info.summary()}`,
    version: info.MANIFEST_VERSION,
    publisher: pkg.publisher,
    license: pkg.license,
    repository: pkg.repository,
    engines: { vscode: pkg.engines.vscode },
    categories: pkg.categories,
    keywords: pkg.keywords,
    icon: pkg.icon,
    galleryBanner: pkg.galleryBanner,
    contributes: pkg.contributes,
    files: ['themes/**', 'assets/**', 'build-info.json', 'CHANGELOG.md', ...(license ? ['LICENSE'] : [])],
  };
  writeFileSync(join(stage, 'package.json'), JSON.stringify(manifest, null, 2) + '\n');
  writeFileSync(join(stage, THEME_FILE), themeJson);
  writeFileSync(join(stage, 'build-info.json'), readFileSync(join(GENERATED, 'build-info.json')));
  for (const file of ['README.md', 'CHANGELOG.md', pkg.icon]) {
    if (existsSync(join(ROOT, file))) copyFileSync(join(ROOT, file), join(stage, file));
  }
  if (license) copyFileSync(license, join(stage, 'LICENSE'));

  // vsce deletes an existing output file first; package into a fresh temp folder and copy the result over.
  const { createVSIX } = await import('@vscode/vsce');
  const artifact = pkg.shx?.artifactName ?? pkg.displayName.replaceAll(' ', '-');
  const vsix = join(ROOT, 'dist', `${artifact}-${info.BASE_VERSION}.vsix`);
  // Relative README links point into the repository folder (vsce ignores repository.directory).
  const repo = pkg.repository.url.replace(/\.git$/, '');
  const dir = pkg.repository.directory ? `/${pkg.repository.directory}` : '';
  const temp = mkdtempSync(join(tmpdir(), 'shx-vsix-'));
  await createVSIX({
    cwd: stage,
    packagePath: join(temp, 'theme.vsix'),
    dependencies: false,
    skipLicense: !license,
    baseContentUrl: `${repo}/blob/HEAD${dir}`,
    baseImagesUrl: `${repo}/raw/HEAD${dir}`,
  });
  mkdirSync(join(ROOT, 'dist'), { recursive: true });
  copyFileSync(join(temp, 'theme.vsix'), vsix);
  rmSync(temp, { recursive: true, force: true });
  return vsix;
}

async function main() {
  const generated = join(GENERATED, 'build-info.mjs');
  if (!existsSync(generated)) throw new Error('build/generated/build-info.mjs is missing: run "npm run build" (its prebuild step generates it)');
  const info = await import(pathToFileURL(generated).href);
  console.log(info.summary());

  const pkg = JSON.parse(readFileSync(join(ROOT, 'package.json'), 'utf8'));
  const theme = buildTheme(undefined, pkg.contributes.themes[0].label);
  check(theme);

  const themeJson = JSON.stringify(theme, null, 2) + '\n';
  mkdirSync(join(ROOT, 'themes'), { recursive: true });
  writeFileSync(join(ROOT, THEME_FILE), themeJson);
  writeFileSync(join(ROOT, 'build', 'preview.html'), renderPreview(theme, info.summary()));
  console.log(`Theme   ${join(ROOT, THEME_FILE)}`);
  console.log(`Preview ${join(ROOT, 'build', 'preview.html')}`);

  if (!process.argv.includes('--no-package')) {
    const vsix = await packageVsix(pkg, info, themeJson);
    console.log(`VSIX    ${vsix} (manifest version ${info.MANIFEST_VERSION})`);
  }
}

main().catch((error) => {
  console.error(error.message ?? error);
  process.exit(1);
});
