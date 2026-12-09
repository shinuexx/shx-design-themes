// An HTML mock-up of VS Code painted with the generated theme's own values (not the palette),
// so build/preview.html shows exactly what themes/ShX-color-theme.json contains. The code sample
// is the same as in the Visual Studio theme's preview, to compare both side by side.

const SAMPLE = String.raw`⟦pp|#include⟧ ⟦str|<cstdint>⟧
⟦pp|#include⟧ ⟦str|"nbt/tag.hpp"⟧

⟦kw|namespace⟧ ⟦ns|shx⟧⟦op|::⟧⟦ns|nbt⟧ ⟦b1|{⟧

⟦cm|/// Reads one named tag from a big-endian stream.⟧
⟦kw|template⟧ ⟦op|<⟧⟦kw|typename⟧ ⟦type|Stream⟧⟦op|>⟧
⟦type|Tag⟧ ⟦fn|read_named⟧⟦b1|(⟧⟦type|Stream⟧⟦op|&⟧ ⟦param|in⟧, ⟦ns|std⟧⟦op|::⟧⟦type|size_t⟧ ⟦param|depth⟧⟦b1|)⟧ ⟦b1|{⟧
    ⟦macro|SHX_ASSERT⟧⟦b2|(⟧⟦param|in⟧⟦op|.⟧⟦mfn|good⟧⟦b3|()⟧⟦b2|)⟧;
    ⟦ctl|if⟧ ⟦b2|(⟧⟦param|depth⟧ ⟦op|>⟧ ⟦macro|SHX_MAX_DEPTH⟧⟦b2|)⟧ ⟦b2|{⟧
        ⟦ctl|throw⟧ ⟦type|ParseError⟧⟦b3|(⟧⟦str|"nesting too deep⟧⟦esc|\n⟧⟦str|"⟧⟦b3|)⟧;
    ⟦b2|}⟧
    ⟦kw|const⟧ ⟦kw|auto⟧ ⟦sel|⟦local|id⟧ ⟦op|=⟧ ⟦kw|static_cast⟧⟦op|<⟧⟦type|TagId⟧⟦op|>⟧⟦b2|(⟧⟦param|in⟧⟦op|.⟧⟦mfn|read_u8⟧⟦b3|()⟧⟦b2|)⟧⟧;
    ⟦ns|std⟧⟦op|::⟧⟦type|string⟧ ⟦local|name⟧ ⟦op|=⟧ ⟦param|in⟧⟦op|.⟧⟦mfn|read_string⟧⟦b2|()⟧;  ⟦cm|// modified UTF-8⟧
    ⟦param|in⟧⟦op|.⟧⟦field|offset⟧ ⟦op|+=⟧ ⟦num|1⟧;
    ⟦ctl|switch⟧ ⟦b2|(⟧⟦local|id⟧⟦b2|)⟧ ⟦b2|{⟧
        ⟦ctl|case⟧ ⟦type|TagId⟧⟦op|::⟧⟦enum|Int⟧:    ⟦ctl|return⟧ ⟦type|Tag⟧⟦b3|{⟧⟦local|name⟧, ⟦param|in⟧⟦op|.⟧⟦mfn|read_i32⟧⟦b1|()⟧⟦b3|}⟧;
        ⟦ctl|case⟧ ⟦type|TagId⟧⟦op|::⟧⟦enum|String⟧: ⟦ctl|return⟧ ⟦type|Tag⟧⟦b3|{⟧⟦local|name⟧, ⟦param|in⟧⟦op|.⟧⟦mfn|read_string⟧⟦b1|()⟧⟦b3|}⟧;
        ⟦ctl|default⟧:             ⟦ctl|return⟧ ⟦fn|read_compound⟧⟦b3|(⟧⟦param|in⟧, ⟦param|depth⟧ ⟦op|+⟧ ⟦num|1⟧⟦b3|)⟧;
    ⟦b2|}⟧
⟦b1|}⟧

⟦kw|constexpr⟧ ⟦ns|std⟧⟦op|::⟧⟦type|uint8_t⟧ ⟦glob|kEndTag⟧ ⟦op|=⟧ ⟦num|0x00⟧;  ⟦err|kEndTagg⟧
⟦b1|}⟧ ⟦cm|// namespace shx::nbt⟧`;

// Role -> where its colour lives in the theme: ['scope', name] (TextMate), ['semantic', key] or ['color', key].
const ROLES = {
  kw: ['scope', 'keyword'],
  ctl: ['scope', 'keyword.control'],
  pp: ['scope', 'meta.preprocessor'],
  macro: ['semantic', 'macro'],
  type: ['semantic', 'type'],
  fn: ['semantic', 'function'],
  mfn: ['semantic', 'method'],
  param: ['semantic', 'parameter'],
  field: ['semantic', 'property'],
  enum: ['semantic', 'enumMember'],
  ns: ['semantic', 'namespace'],
  str: ['scope', 'string'],
  esc: ['scope', 'constant.character.escape'],
  num: ['scope', 'constant.numeric'],
  cm: ['scope', 'comment'],
  op: ['scope', 'keyword.operator'],
  local: ['semantic', 'variable.local'],
  glob: ['semantic', 'variable.global'],
  b1: ['color', 'editorBracketHighlight.foreground1'],
  b2: ['color', 'editorBracketHighlight.foreground2'],
  b3: ['color', 'editorBracketHighlight.foreground3'],
};

const LEGEND = [['kw', 'keyword'], ['type', 'type'], ['fn', 'function'], ['param', 'parameter'], ['local', 'local'],
  ['glob', 'global'], ['field', 'field'], ['enum', 'enum member'], ['str', 'string'], ['num', 'number'],
  ['op', 'operator'], ['pp', 'preprocessor / macro'], ['ns', 'namespace'], ['cm', 'comment']];

const escapeHtml = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

function renderLine(line) {
  let out = '';
  let pos = 0;
  const token = /⟦(\w+)\|((?:[^⟦⟧]|⟦[^⟧]*⟧)*)⟧/g;
  for (const m of line.matchAll(token)) {
    out += escapeHtml(line.slice(pos, m.index));
    const inner = m[2].includes('⟦') ? renderLine(m[2]) : escapeHtml(m[2]);
    out += `<span class="${m[1]}">${inner}</span>`;
    pos = m.index + m[0].length;
  }
  return out + escapeHtml(line.slice(pos));
}

export function roleColor(theme, [kind, key]) {
  if (kind === 'color') return theme.colors[key];
  if (kind === 'semantic') return theme.semanticTokenColors[key];
  const rule = theme.tokenColors.find((r) => r.scope.includes(key));
  if (!rule) throw new Error(`No token colour for scope ${key}`);
  return rule.settings.foreground;
}

export function renderPreview(theme, summary) {
  const c = (key) => {
    if (!(key in theme.colors)) throw new Error(`Preview uses unset colour ${key}`);
    return theme.colors[key];
  };
  const roleCss = Object.entries(ROLES).map(([role, ref]) => `  .code .${role} { color: ${roleColor(theme, ref)}; }`).join('\n');
  const chipCss = Object.entries(ROLES).map(([role, ref]) => `  .chip i.${role} { background: ${roleColor(theme, ref)}; }`).join('\n');
  const current = 13;
  const rows = SAMPLE.split('\n').map((line, i) => {
    const n = i + 1;
    const cur = n === current;
    return `<div class="row${cur ? ' current' : ''}"><span class="ln${cur ? ' cur' : ''}">${n}</span><span class="src">${renderLine(line) || '&nbsp;'}</span></div>`;
  }).join('\n');
  const legend = LEGEND.map(([role, label]) => `<span class="chip"><i class="${role}"></i>${label}</span>`).join('');
  const icon = (active) => `<div class="act${active ? ' active' : ''}"><span></span></div>`;

  return `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>ShX theme preview (VS Code)</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500&family=Source+Sans+3:wght@400;600&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet">
<style>
  :root { color-scheme: dark; }
  * { box-sizing: border-box; }
  body { margin: 0; padding: 32px; background: ${c('titleBar.activeBackground')}; font: 13px/1.45 "Segoe UI Variable", "Source Sans 3", system-ui, sans-serif; color: ${c('foreground')}; }
  .window { width: 1240px; margin: 0 auto; border: 1px solid ${c('window.activeBorder')}; border-radius: 8px; overflow: hidden; box-shadow: 0 32px 80px rgba(0,0,0,.42); }
  .titlebar { display: flex; align-items: center; height: 36px; padding: 0 12px; gap: 14px; background: ${c('titleBar.activeBackground')}; color: ${c('titleBar.activeForeground')}; border-bottom: 1px solid ${c('titleBar.border')}; }
  .titlebar .menu span { margin-right: 12px; }
  .command { margin: 0 auto; width: 380px; height: 24px; border-radius: 6px; text-align: center; background: ${c('commandCenter.background')}; border: 1px solid ${c('commandCenter.border')}; color: ${c('commandCenter.foreground')}; padding-top: 2px; }
  .wordmark { font-family: "Space Grotesk", sans-serif; font-weight: 700; letter-spacing: -.055em; }
  .wordmark b { color: ${c('button.background')}; }
  .body { display: grid; grid-template-columns: 48px 250px 1fr; height: 812px; }
  .activity { background: ${c('activityBar.background')}; border-right: 1px solid ${c('activityBar.border')}; padding-top: 6px; }
  .act { height: 48px; display: grid; place-items: center; border-left: 2px solid transparent; }
  .act span { width: 22px; height: 22px; border-radius: 6px; border: 2px solid ${c('activityBar.inactiveForeground')}; }
  .act.active { border-left-color: ${c('activityBar.activeBorder')}; background: ${c('activityBar.activeBackground')}; }
  .act.active span { border-color: ${c('activityBar.foreground')}; }
  .sidebar { background: ${c('sideBar.background')}; color: ${c('sideBar.foreground')}; border-right: 1px solid ${c('sideBar.border')}; }
  .sidebar h4 { margin: 0; padding: 9px 16px; font-size: 11px; letter-spacing: .08em; color: ${c('sideBarTitle.foreground')}; font-weight: 600; }
  .section { padding: 3px 12px; font-weight: 600; font-size: 11px; background: ${c('sideBarSectionHeader.background')}; border-top: 1px solid ${c('sideBarSectionHeader.border')}; }
  .tree div { padding: 2px 12px; white-space: nowrap; }
  .tree .sel { background: ${c('list.activeSelectionBackground')}; outline: 1px solid ${c('list.focusOutline')}; outline-offset: -1px; }
  .tree .mod { color: ${c('gitDecoration.modifiedResourceForeground')}; }
  .tree .new { color: ${c('gitDecoration.untrackedResourceForeground')}; }
  .tree .ign { color: ${c('gitDecoration.ignoredResourceForeground')}; }
  .main { display: grid; grid-template-rows: 35px 22px minmax(0, 1fr) 190px; min-width: 0; min-height: 0; overflow: hidden; }
  .tabs { display: flex; background: ${c('editorGroupHeader.tabsBackground')}; border-bottom: 1px solid ${c('editorGroupHeader.tabsBorder')}; }
  .tab { padding: 8px 16px; background: ${c('tab.inactiveBackground')}; color: ${c('tab.inactiveForeground')}; border-right: 1px solid ${c('tab.border')}; }
  .tab.active { background: ${c('tab.activeBackground')}; color: ${c('tab.activeForeground')}; box-shadow: inset 0 1px 0 ${c('tab.activeBorderTop')}; }
  .crumbs { background: ${c('breadcrumb.background')}; color: ${c('breadcrumb.foreground')}; padding: 2px 16px; font-size: 12px; }
  .code { background: ${c('editor.background')}; color: ${c('editor.foreground')}; font: 13.5px/1.6 "Fira Code", "Cascadia Code", Consolas, monospace; padding: 4px 0; overflow: hidden; }
  .row { display: flex; white-space: pre; border: 1px solid transparent; }
  .row.current { background: ${c('editor.lineHighlightBackground')}; border-color: ${c('editor.lineHighlightBorder')}; }
  .ln { width: 56px; padding-right: 18px; text-align: right; color: ${c('editorLineNumber.foreground')}; flex: none; }
  .ln.cur { color: ${c('editorLineNumber.activeForeground')}; }
  .code .sel { background: ${c('editor.selectionBackground')}; }
  .code .err { text-decoration: underline wavy ${c('editorError.foreground')}; text-underline-offset: 3px; }
${roleCss}
  .panel { background: ${c('panel.background')}; border-top: 1px solid ${c('panel.border')}; display: flex; flex-direction: column; }
  .ptabs { display: flex; gap: 18px; padding: 6px 16px 0; font-size: 11px; letter-spacing: .04em; }
  .ptabs span { padding-bottom: 4px; color: ${c('panelTitle.inactiveForeground')}; }
  .ptabs .active { color: ${c('panelTitle.activeForeground')}; border-bottom: 1px solid ${c('panelTitle.activeBorder')}; }
  .term { padding: 8px 16px; font: 12.5px/1.6 "Fira Code", Consolas, monospace; color: ${c('terminal.foreground')}; white-space: pre; }
  .term .g { color: ${c('terminal.ansiGreen')}; } .term .b { color: ${c('terminal.ansiBlue')}; } .term .y { color: ${c('terminal.ansiYellow')}; }
  .term .m { color: ${c('terminal.ansiMagenta')}; } .term .r { color: ${c('terminal.ansiRed')}; } .term .c { color: ${c('terminal.ansiCyan')}; }
  .term .k { color: ${c('terminal.ansiBrightBlack')}; } .term .cur { background: ${c('terminalCursor.foreground')}; }
  .statusbar { display: flex; height: 24px; align-items: center; background: ${c('statusBar.background')}; color: ${c('statusBar.foreground')}; border-top: 1px solid ${c('statusBar.border')}; font-size: 12px; }
  .statusbar span { padding: 0 10px; }
  .statusbar .remote { background: ${c('statusBarItem.remoteBackground')}; color: ${c('statusBarItem.remoteForeground')}; height: 100%; padding-top: 3px; }
  .statusbar .right { margin-left: auto; display: flex; }
  .states { width: 1240px; margin: 18px auto 0; display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }
  .states div { height: 26px; border-radius: 6px; padding: 3px 12px; font-size: 12px; font-weight: 600; }
  .legend { width: 1240px; margin: 14px auto 0; display: flex; flex-wrap: wrap; gap: 8px; }
  .chip { display: inline-flex; align-items: center; gap: 8px; padding: 4px 12px; border-radius: 999px; border: 1px solid ${c('widget.border')}; background: ${c('sideBar.background')}; font: 12px "Fira Code", monospace; color: ${c('descriptionForeground')}; }
  .chip i { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
${chipCss}
  footer { width: 1240px; margin: 14px auto 0; color: ${c('titleBar.inactiveForeground')}; font: 12px "Fira Code", monospace; }
</style>
</head>
<body>
<div class="window">
  <div class="titlebar">
    <span class="wordmark">Sh<b>X</b></span>
    <span class="menu"><span>File</span><span>Edit</span><span>Selection</span><span>View</span><span>Go</span><span>Run</span><span>Terminal</span><span>Help</span></span>
    <span class="command">nbt</span>
  </div>
  <div class="body">
    <div class="activity">${icon(true)}${icon(false)}${icon(false)}${icon(false)}${icon(false)}</div>
    <div class="sidebar">
      <h4>EXPLORER</h4>
      <div class="section">&#9662; NBT</div>
      <div class="tree">
        <div>&#9662; include/nbt</div>
        <div>&nbsp;&nbsp;&nbsp;&nbsp;tag.hpp</div>
        <div class="sel mod">&nbsp;&nbsp;&nbsp;&nbsp;reader.hpp &nbsp;M</div>
        <div class="new">&nbsp;&nbsp;&nbsp;&nbsp;snbt.hpp &nbsp;U</div>
        <div>&#9656; src</div>
        <div>&#9656; tests</div>
        <div class="ign">&#9656; build</div>
        <div>&nbsp;&nbsp;CMakeLists.txt</div>
      </div>
    </div>
    <div class="main">
      <div class="tabs"><span class="tab active">reader.hpp</span><span class="tab">tag.hpp</span><span class="tab">snbt.cpp</span></div>
      <div class="crumbs">include &rsaquo; nbt &rsaquo; reader.hpp &rsaquo; read_named</div>
      <div class="code">
${rows}
      </div>
      <div class="panel">
        <div class="ptabs"><span>PROBLEMS</span><span>OUTPUT</span><span class="active">TERMINAL</span><span>DEBUG CONSOLE</span></div>
        <div class="term"><span class="g">dev@workstation</span>:<span class="b">~/dev/nbt</span> <span class="m">(main)</span>$ cmake --build build
[<span class="c">1/3</span>] Building CXX object src/reader.cpp.o
<span class="y">warning:</span> implicit conversion loses integer precision <span class="k">[-Wshorten-64-to-32]</span>
[<span class="c">3/3</span>] Linking CXX static library libnbt.a
<span class="g">&#10003; build finished</span>, <span class="r">0 errors</span>
<span class="g">dev@workstation</span>:<span class="b">~/dev/nbt</span> <span class="m">(main)</span>$ <span class="cur">&nbsp;</span></div>
      </div>
    </div>
  </div>
  <div class="statusbar"><span class="remote">&gt;&lt; WSL</span><span>main*</span><span>&#8855; 0 &#9888; 1</span><div class="right"><span>Ln 13, Col 52</span><span>Spaces: 4</span><span>UTF-8</span><span>C++</span></div></div>
</div>
<div class="states">
  <div style="background:${c('statusBarItem.remoteBackground')};color:${c('statusBarItem.remoteForeground')}">Remote</div>
  <div style="background:${c('statusBarItem.prominentBackground')};color:${c('statusBarItem.prominentForeground')}">Prominent item</div>
  <div style="background:${c('statusBar.debuggingBackground')};color:${c('statusBar.debuggingForeground')}">Debugging</div>
</div>
<div class="legend">${legend}</div>
<footer>${escapeHtml(summary)}</footer>
</body>
</html>
`;
}
