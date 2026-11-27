version = "2.2"
"""
2D_scatter_plotly.py - interactive 2D scatter plot (plotly) from a CSV / TSV / XLSX table.
The result is ONE self-contained HTML page: dropdowns pick the X, Y, dot color and dot shape columns
(all columns of the table are offered), the gear icons next to dot color / dot shape adjust the color /
shape of every value, and when --subplotcol is given its unique values are listed on the right
(click a value to show its plot, "(All)" shows every row).
The unique values of --groupcol are listed on top under the controls and work the same way; they do not color the dots (dots stay
black until a column is chosen in Dot color). An icon next to "(All)" switches between one merged plot and one square subplot per
group value (titled with the value, wrapped into a grid that fits the window or the plot width); the plot options hold "Subplots per row" (blank = auto fit) and "Share X range" / "Share Y range". Next to dot shape,
the X / Y cutoff rows (enabled for numeric columns; "+" adds another cutoff, the cross removes one) each draw a dashed line and, through
their gear icon, can recolor / reshape the points whose value is below that cutoff. A point below several cutoffs of one axis takes the
style of the lowest one (a property that cutoff leaves off comes from the next cutoff up); "Below both" chooses whether the X or the Y style wins.
Legend entries are clickable: click hides / shows that value, double-click keeps only that value (and a second
double-click restores all). A gradient (continuous) dot color has a colorbar placed above the legend and no entries.
--xcutoffcol / --ycutoffcol name a column holding the X / Y cutoff value of each row: the manual X / Y cutoff rows on the page are then disabled
(that axis only) and one dashed line per distinct value of the column is drawn on every subplot of the group split view, and when one --groupcol
value or one --subplotcol value is selected; nothing is drawn while both lists show (All) in the merged plot.
--xcol / -x and --ycol / -y set the columns chosen in the X / Y dropdowns when the page opens.
The plot options also hold a "y=x line" checkbox (waits for Apply) that draws a black y = x line on every plot / subplot (numeric X and Y only);
--yeqx only sets it ticked when the page opens.
--info adds the values of extra column(s) to the hover text of every dot (repeat the argument for several columns);
it sets the default ticks of the "Hover info" dropdown, where any column can be ticked / unticked on the page.
The icon (three bars) next to the dot shape gear opens the plot options (dot size, text size, plot width and height; blank width / height = fit the window).
With a gradient (numeric) dot color the gear next to Dot color sets the low and high color of the gradient (default: Viridis)
and optional Low / Mid / High thresholds: data values where the gradient has its low, mid and high color (low -> mid -> high);
values beyond the low / high threshold keep that end color, blank low / high = lowest / highest value of the column, blank mid = no bend.
The thresholds are set on the page only and act at once.
Nothing on the page is redrawn until the "Apply" button (top right) is pressed, so heavy plots stay responsive;
the exceptions are the --groupcol list, the Dot color / Dot shape dropdowns and the gears next to them (per-value
colors / shapes, gradient colors), which redraw at once (they keep every other pending change pending). Plot width / height (plot options icon) wait for Apply.
The plot area is framed by a black line.
--url serves the page over HTTP and prints its address with the port (use it on a server); --port fixes the
port, otherwise any free port is taken. Press Ctrl+C to stop the server.
--save-png (needs --output) also saves the plot, in its start state, as <input name>_scatter.png in the output directory.
--save-separate (needs --save-png and --output) also saves one PNG per --subplotcol value, named
<subplot value>_<input name>_scatter.png (characters not allowed in file names become "_").

* Non-native library:
- pandas   (data loading)
- plotly   (supplies the plotly.js bundle embedded in the HTML page)
- openpyxl (only needed when the input is .xlsx)
- playwright (only needed with --save-png: pip install playwright, then run: playwright install chromium)

* Quick launch code:
python 2D_scatter_plotly.py -i data.csv -o out_dir
python 2D_scatter_plotly.py -i data.tsv --subplotcol Group --title "My plot" --show
python 2D_scatter_plotly.py -i data.csv -x Sample -y Value --info Sample --info Batch -o out_dir
python 2D_scatter_plotly.py -i data.xlsx --sheet Sheet1 --groupcol Class --cutoff 0.5 --yeqx -o out_dir --show
python 2D_scatter_plotly.py -i data.csv --groupcol Class --xcutoffcol X_cut --ycutoffcol Y_cut -o out_dir
python 2D_scatter_plotly.py -i data.csv -o out_dir --save-png
python 2D_scatter_plotly.py -i data.csv --subplotcol Group -o out_dir --save-png --save-separate
python 2D_scatter_plotly.py -i data.csv -o out_dir --url
python 2D_scatter_plotly.py -i data.csv -o out_dir --url --port 8050
"""
import argparse
import base64
import functools
import http.server
import json
import math
import os
import random
import re
import socket
import sys
import tempfile
import webbrowser
from pathlib import Path
from urllib.parse import quote

import pandas as pd
from plotly.offline import get_plotlyjs


def import_args():
    """Define and parse the command line arguments (IO_group, Plot_group, Config_group).

    Update 1.2b: added --save-png and --save-separate (IO_group).
    Update 2.1: added --xcutoffcol and --ycutoffcol (Plot_group).
    Update 2.1a: no new argument (the page got the "Subplots per row" plot option).
    Update 1.3: added --url and --port (IO_group) and --xcol / -x, --ycol / -y (Plot_group);
    the short flags -x / -y of --xlabel / --ylabel were removed (they now belong to --xcol / --ycol).
    """
    parser = argparse.ArgumentParser(description='Create an interactive 2D scatter plot (plotly HTML) from data files')
    io_group = parser.add_argument_group('IO_group')
    io_group.add_argument('-i', '--input', required=True, help='Input file for plot construction (xlsx, csv, tsv)')
    io_group.add_argument('-o', '--output', default=None,
                          help='Output directory of the plot (<input name>_scatter.html). If None, nothing is saved and --show is enabled (unless --url is used)')
    io_group.add_argument('--sheet', default='Sheet1', help='Sheet name to import when the input is an xlsx file')
    io_group.add_argument('--save-png', action='store_true',
                          help='Also save the plot as <input name>_scatter.png in the --output directory (needs --output and playwright)')
    io_group.add_argument('--save-separate', action='store_true',
                          help='Also save every --subplotcol value as <subplot value>_<input name>_scatter.png (needs --save-png and --output)')
    io_group.add_argument('--url', action='store_true',
                          help='Serve the page over HTTP and print its URL with the port (for use on a server); stop with Ctrl+C')
    io_group.add_argument('--port', type=int, default=None,
                          help='Port used by --url (default None = any free port is taken)')
    plot_group = parser.add_argument_group('Plot_group')
    plot_group.add_argument('-x', '--xcol', default=None,
                            help='Column selected in the X dropdown when the plot opens (default: first column)')
    plot_group.add_argument('-y', '--ycol', default=None,
                            help='Column selected in the Y dropdown when the plot opens (default: first numeric column other than the first)')
    plot_group.add_argument('--xcutoffcol', default=None,
                            help='Numeric column with the X cutoff value of each row; disables the manual X cutoff rows and draws one dashed line per distinct value on each group subplot / selected --groupcol or --subplotcol value (not on the merged (All) plot)')
    plot_group.add_argument('--ycutoffcol', default=None,
                            help='Numeric column with the Y cutoff value of each row; same behavior as --xcutoffcol for the Y axis')
    plot_group.add_argument('--groupcol', default=None,
                            help='Column(s) <col1>,<col2>,... to group values; unique values are listed on top (click one to show that group, (All) = everything, with an icon to merge all groups in one plot or split them into one subplot per group). Groups do not color the dots: choose a column in the Dot color dropdown')
    plot_group.add_argument('--subplotcol', '--subplot', default=None,
                            help='Column(s) <col1>,<col2>,... whose unique values are listed on the right; click a value to show its plot')
    plot_group.add_argument('--title', default=None, help='Plot title (default None = no title)')
    plot_group.add_argument('--xlabel', default=None, help='Fixed label for x-axis (default: selected x column)')
    plot_group.add_argument('--ylabel', default=None, help='Fixed label for y-axis (default: selected y column)')
    plot_group.add_argument('--info', action='append', default=None,
                            help='Column ticked by default in the Hover info list, added to the hover text of each dot (repeat the argument for several columns; <col1>,<col2> also accepted)')
    plot_group.add_argument('--show', action='store_true', help='Open the plot in the default web browser')
    config_group = parser.add_argument_group('Config_group')
    config_group.add_argument('--xlim', type=float, default=None,
                              help='Maximum value of x-axis (numeric x column only; default: 10%% above the highest x value)')
    config_group.add_argument('--ylim', type=float, default=None,
                              help='Maximum value of y-axis (numeric y column only; default: 10%% above the highest y value)')
    config_group.add_argument('--cutoff', type=float, default=None, help='Horizontal cutoff line value (red, numeric y column only)')
    config_group.add_argument('--cutoff-name', default='\u2206Signal threshold', help='Label for cutoff line')
    config_group.add_argument('--yeqx', action='store_true', help='Start with the "y=x line" plot option ticked: black y=x reference line (numeric x and y columns only)')
    config_group.add_argument('--legend', choices=['right', 'bottom'], default='right', help='Legend position: right (default) or bottom')
    return parser.parse_args()


def load_dataframe(args):
    """Read the input table (csv, tsv or xlsx) and return it as a DataFrame with string column names.

    Exits with an error message when the extension is unsupported or the table is empty.
    """
    ext = os.path.basename(args.input).split('.')[-1].lower()
    match ext:
        case 'xlsx':
            df = pd.read_excel(args.input, sheet_name=args.sheet)
        case 'csv':
            df = pd.read_csv(args.input)
        case 'tsv':
            df = pd.read_csv(args.input, delimiter='\t')
        case _:
            print(f"ERROR: unsupported input type '.{ext}'. Use csv, tsv or xlsx.")
            sys.exit(1)
    df.columns = [str(c) for c in df.columns]
    if df.empty or len(df.columns) == 0:
        print('ERROR: the input table is empty.')
        sys.exit(1)
    return df


def parse_cols(text, df, flag):
    """Split a comma separated column list and check every name exists in df; exit with the valid names otherwise."""
    cols = [c.strip() for c in text.split(',') if c.strip()]
    missing = [c for c in cols if c not in df.columns]
    if missing:
        print(f"ERROR: {flag} column(s) not found: {', '.join(missing)}")
        print(f"Available columns: {', '.join(df.columns)}")
        sys.exit(1)
    return cols


def pick_col(text, df, flag, default):
    """Return the single column named by text (checked with parse_cols), or default when text is None.

    Exits with an error when more than one column is given. Added in 1.3 for --xcol / --ycol.
    """
    if text is None:
        return default
    cols = parse_cols(text, df, flag)
    if len(cols) != 1:
        print(f'ERROR: {flag} takes exactly one column.')
        sys.exit(1)
    return cols[0]


def composite_key(df, cols):
    """Return (keys, ordered_unique) where keys is one 'a | b' label per row built from cols.

    ordered_unique lists each label once, sorted by the real column values (numbers numerically),
    falling back to text order when the values cannot be compared.
    """
    keys = df[cols].astype(str).agg(' | '.join, axis=1)
    uniq = df[cols].assign(_k=keys).drop_duplicates('_k')
    try:
        uniq = uniq.sort_values(cols, kind='stable')
        order = uniq['_k'].tolist()
    except TypeError:
        order = sorted(uniq['_k'].tolist())
    return keys.tolist(), order


def column_payload(series):
    """Return (type, values) for one column: 'num' -> finite floats / None, 'cat' -> strings / None."""
    if pd.api.types.is_bool_dtype(series) or not pd.api.types.is_numeric_dtype(series):
        return 'cat', [None if pd.isna(v) else str(v) for v in series]
    values = [None if pd.isna(v) or not math.isfinite(float(v)) else float(v) for v in series]
    return 'num', values


def build_payload(df, args):
    """Build the JSON-ready data block: all columns, seeded jitter for categorical axes,
    and the optional --subplotcol / --groupcol row keys.

    Update 1.1: the --groupcol block also carries its ordered unique values for the top group list.
    """
    n = len(df)
    payload = {'n': n, 'columns': list(df.columns), 'types': {}, 'data': {}, 'subplot': None, 'group': None}
    for col in df.columns:
        payload['types'][col], payload['data'][col] = column_payload(df[col])
    rng = random.Random(0)
    payload['jitter'] = {w: [rng.gauss(0, 0.04) for _ in range(n)] for w in ('x', 'y')}
    if args.subplotcol:
        cols = parse_cols(args.subplotcol, df, '--subplotcol')
        keys, order = composite_key(df, cols)
        payload['subplot'] = {'name': ' | '.join(cols), 'keys': keys, 'values': order}
    if args.groupcol:
        cols = parse_cols(args.groupcol, df, '--groupcol')
        keys, order = composite_key(df, cols)
        payload['group'] = {'name': ' | '.join(cols), 'keys': keys, 'values': order}
    return payload


def build_config(df, args):
    """Build the option block for the page, including the initial x / y dropdown selection
    (x = first column, y = first numeric column other than x, else the second column).

    Update 1.2a: also validates the --info columns and passes them to the hover text.
    Update 1.3: --xcol / --ycol override the initial x / y dropdown selection.
    Update 2.1: --xcutoffcol / --ycutoffcol are validated (one numeric column each) and passed as xcutcol / ycutcol.
    """
    cols = list(df.columns)
    numeric = [c for c in cols[1:] if pd.api.types.is_numeric_dtype(df[c]) and not pd.api.types.is_bool_dtype(df[c])]
    init_y = numeric[0] if numeric else cols[min(1, len(cols) - 1)]
    cutcols = {}
    for slot, flag in (('x', '--xcutoffcol'), ('y', '--ycutoffcol')):
        name = pick_col(getattr(args, slot + 'cutoffcol'), df, flag, None)
        if name is not None and (pd.api.types.is_bool_dtype(df[name]) or not pd.api.types.is_numeric_dtype(df[name])):
            print(f'ERROR: {flag} needs a numeric column, but {name} is not numeric.')
            sys.exit(1)
        cutcols[slot + 'cutcol'] = name
    info = [c for item in args.info or [] for c in parse_cols(item, df, '--info')]
    return {
        'title': args.title, 'xlabel': args.xlabel, 'ylabel': args.ylabel,
        'cutoff': args.cutoff, 'cutoff_name': args.cutoff_name, 'yeqx': args.yeqx,
        'legend': args.legend,
        'xlim': args.xlim, 'ylim': args.ylim, 'info': info,
        **cutcols,
        'init_x': pick_col(args.xcol, df, '--xcol', cols[0]), 'init_y': pick_col(args.ycol, df, '--ycol', init_y),
    }


def get_html_template():
    """Return the page template. Placeholders __PLOTLYJS__, __PAYLOAD__ and __CONFIG__ are filled by render_html.

    Update 2.2: plot option "y=x line" (state S.yeqx, starts from --yeqx, waits for Apply): render() draws the y=x line (now black) when it is ticked
    instead of reading the command line flag directly.

    Update 2.1a: plot option "Subplots per row" (state S.perrow, blank = auto): layoutSplit uses it as the number of columns of the subplot grid
    (limited to the number of subplots); a bigger value than the window fits makes the plot wider than the window (it scrolls) down to 60 px per subplot.

    Update 2.1: --xcutoffcol / --ycutoffcol (C.xcutcol / C.ycutcol): cutList() returns no manual cutoffs for an axis with a cutoff column and buildCuts
    disables its rows; render() draws one dashed line per distinct value of the column on each group subplot, and in the merged plot only when a
    --groupcol or --subplotcol value is selected (never while both show (All)).

    Update 2.0: the X / Y cutoff inputs became lists (state S.cut.x / S.cut.y of cutoff objects made by mkCut; buildCuts draws the rows
    with value, gear, remove cross and the "+" button); override() gives a point the style of the lowest cutoff it is below
    (layered per property), every cutoff has its own dashed line and legend entry; --xline / --yline were removed from the command line.

    Update 1.7: --groupcol no longer colors the dots (colorSource has no group fallback; black dots unless Dot color is chosen);
    the icon next to the "(All)" group chip (state gmode, acts at once) switches between one merged plot and one square subplot per
    group value (render builds one panel per group, layoutSplit places them in a wrapped grid and adds titles); plot options gain
    "Share X range" / "Share Y range" (sharex / sharey, wait for Apply); axis() can take a reference row set for its range.

    Update 1.6: the Dot color gear of a gradient color has a threshold input beside each of the Low / Mid / High colors
    (grad.tlo, grad.thr, grad.thi); gradRange gives the data range of the color scale (low / high thresholds, blank = column
    min / max) and gradScale places the mid color inside it; choosing another Dot color column clears the three thresholds.

    Update 1.5: the Dot color gear of a gradient color gains a Threshold input and a Mid color picker; the gradient then runs
    low -> mid (at the threshold) -> high (gradScale builds the plotly color scale, newGrad holds the defaults); choosing another
    Dot color column clears the threshold.

    Update 1.4: the per-value color / shape gears and the new gradient color pickers also act at once (instant() copies
    the changed fields of the pending state S to the applied state A); the Dot color gear sets low / high gradient colors.
    Update 1.3a: the --groupcol list and the Dot color / Dot shape dropdowns redraw at once (written to both the pending
    state S and the applied state A); plot options gain Width / Height (empty = fit the window, applied with Apply).

    Update 1.3: black frame around the plot area; option icon (dot size, text size) next to the dot shape gear;
    "Hover info" dropdown with a tick list of all columns (--info = default ticks); "Apply" button: every control
    edits a pending state S and only Apply copies it to the applied state A and redraws (draw() draws A, render() does
    the drawing); legend clicks only mark the legend entries until Apply.

    Update 1.2b: draw() now returns the Plotly.react promise so the PNG export can wait until the plot is rendered.

    Update 1.2: clickable legend (hide / show a value, double-click isolates it); the gradient colorbar and the legend
    no longer overlap (colorbar on top, legend below it).

    Update 1.1: group list on top (like the subplot list), X / Y cutoff inputs with dashed lines, per-cutoff color / shape
    config for points below the cutoff, "Below both" priority select.
    """
    return r'''<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>2D scatter plot</title>
<style>
body{margin:0;font:14px/1.4 -apple-system,Segoe UI,Arial,sans-serif;color:#222;background:#fff;display:flex;flex-direction:column;height:100vh}
#bar{display:flex;flex-wrap:wrap;gap:6px 18px;align-items:center;padding:8px 12px;border-bottom:1px solid #ddd;background:#f7f7f9}
#bar label{display:flex;align-items:center;gap:6px;font-weight:600}
#bar select{max-width:200px;padding:2px 4px}
.gear{border:1px solid #bbb;background:#fff;border-radius:4px;cursor:pointer;padding:0 6px;font-size:15px}
.gear:disabled,#bar input:disabled{opacity:.4;cursor:not-allowed}
#bar input[type=number]{width:70px}
#apply{margin-left:auto;padding:4px 18px;border:1px solid #2563eb;background:#fff;color:#2563eb;border-radius:4px;font-weight:700;cursor:pointer}
#apply.dirty{background:#2563eb;color:#fff}
#apply:disabled{opacity:.6;cursor:wait}
#grpbar{display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:6px 12px;border-bottom:1px solid #ddd}
#grpbar[hidden]{display:none}
.chip{border:1px solid #bbb;background:#fff;border-radius:14px;padding:2px 10px;cursor:pointer}
.chip:hover{background:#eef2f7}
.chip.on{background:#dbeafe;border-color:#60a5fa;font-weight:700}
.cutbox{display:flex;gap:4px;align-items:center;flex-wrap:wrap}
.gm span{opacity:.35;padding:0 3px}
.gm span.on{opacity:1;font-weight:700;color:#2563eb}
#main{display:flex;flex:1;min-height:0}
#plot{flex:1;min-width:0;overflow:auto}
#side{width:220px;border-left:1px solid #ddd;overflow:auto;padding:8px 0}
#side h4{margin:0 12px 6px;font-size:13px;color:#555}
#sublist{list-style:none;margin:0;padding:0}
#sublist li{padding:4px 12px;cursor:pointer;word-break:break-word}
#sublist li:hover{background:#eef2f7}
#sublist li.on{background:#dbeafe;font-weight:700}
#pop{position:fixed;z-index:10;background:#fff;border:1px solid #bbb;border-radius:6px;box-shadow:0 4px 14px rgba(0,0,0,.2);padding:8px 10px;max-height:60vh;overflow:auto;max-width:360px}
#pop[hidden]{display:none}
#pop .row{display:flex;justify-content:space-between;align-items:center;gap:14px;padding:2px 0}
#pop .row input[type=number]{width:70px}
#pop .head{display:flex;justify-content:space-between;gap:14px;margin-bottom:4px}
#pop .note{color:#666;font-size:12px;margin-bottom:4px}
#pop .bar{height:10px;border-radius:3px;margin:4px 0 6px}
</style></head>
<body>
<div id="bar">
<label>X <select id="xsel"></select></label>
<label>Y <select id="ysel"></select></label>
<label>Dot color <select id="csel"></select><button class="gear" id="cgear" title="Adjust color of each value">&#9881;</button></label>
<label>Dot shape <select id="ssel"></select><button class="gear" id="sgear" title="Adjust shape of each value">&#9881;</button><button class="gear" id="ogear" title="Plot options: dot size, text size">&#9776;</button></label>
<span class="cutbox" id="xcuts"></span>
<span class="cutbox" id="ycuts"></span>
<label title="Style that wins when a point is below both cutoffs">Below both <select id="prio"><option value="y">Y</option><option value="x">X</option></select></label>
<label>Hover info <button class="gear" id="igear" title="Columns added to the hover text of each dot"></button></label>
<button id="apply" title="Apply every pending change to the plot">Apply</button>
</div>
<div id="grpbar" hidden><b id="grptitle"></b><span id="grplist"></span></div>
<div id="main"><div id="plot"></div><div id="side"><h4 id="sidetitle"></h4><ul id="sublist"></ul></div></div>
<div id="pop" hidden></div>
<script>__PLOTLYJS__</script>
<script>
const P = __PAYLOAD__, C = __CONFIG__;
const $ = id => document.getElementById(id);
const SYMS = ['circle','x','square','triangle-up','triangle-down','diamond','pentagon','star','hexagon','hexagon2','cross','triangle-left','triangle-right','octagon'];
const CODES = ['red','blue','green','white','black','gray'];
const newGrad = () => ({on: false, lo: '#440154', hi: '#fde725', mid: '#21918c', tlo: null, thr: null, thi: null});
let cutN = 0;
const mkCut = () => ({id: 'c' + (++cutN), val: null, useC: false, color: '#d62728', useS: false, shape: 'x'});
// S = pending state edited by the controls; A = applied state drawn on the plot (copied from S by the Apply button).
let S = {x: C.init_x, y: C.init_y, color: '', shape: '', sub: null, grp: null, gmode: 'merge', perrow: null, sharex: true, sharey: true, yeqx: C.yeqx, prio: 'y', cmap: {}, smap: {}, cut: {x: [mkCut()], y: [mkCut()]},
  hide: {color: new Set(), shape: new Set(), cut: new Set()}, size: 9, tsize: 12, pw: null, ph: null, grad: newGrad(), info: [...C.info]};
let A = structuredClone(S);
let wired = false, LEG = {color: [], shape: [], cut: []};
const ctx = document.createElement('canvas').getContext('2d');
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const isNum = c => P.types[c] === 'num';
const cutList = slot => C[slot + 'cutcol'] ? [] : S.cut[slot];
const nat = (a, b) => String(a).localeCompare(String(b), undefined, {numeric: true});
const uniqSorted = keys => [...new Set(keys)].sort(nat);
const keyOf = v => v === null ? 'NA' : String(v);
const dirty = () => $('apply').classList.add('dirty');
// Fields of the pending state S that act at once: copied to the applied state A and redrawn (everything else waits for Apply).
function instant(...keys){
  keys.forEach(k => { A[k] = structuredClone(S[k]); });
  Promise.resolve(draw()).then(syncLegend);
}
function toHex(c){ ctx.fillStyle = '#000000'; ctx.fillStyle = c; return ctx.fillStyle; }

function colorSource(){
  if (S.color){
    const raw = P.data[S.color];
    if (isNum(S.color) && new Set(raw).size > 12) return {kind: 'cont', name: S.color, raw};
    return {kind: 'cat', name: S.color, keys: raw.map(keyOf)};
  }
  return {kind: 'none'};
}
function shapeSource(){
  return S.shape ? {kind: 'cat', name: S.shape, keys: P.data[S.shape].map(keyOf)} : {kind: 'none'};
}
function colorFor(src, v, list){
  const m = S.cmap[src.name] = S.cmap[src.name] || {};
  if (!Object.hasOwn(m, v)){
    const codes = list.every(k => k.startsWith('#') || CODES.includes(k.toLowerCase()));
    m[v] = codes ? toHex(v) : toHex('hsl(' + (360 * list.indexOf(v) / list.length) + ',65%,55%)');
  }
  return m[v];
}
function shapeFor(src, v, list){
  const m = S.smap[src.name] = S.smap[src.name] || {};
  if (!Object.hasOwn(m, v)) m[v] = SYMS[list.indexOf(v) % SYMS.length];
  return m[v];
}
function gradRange(lo, hi){
  const g = S.grad, a = g.tlo !== null ? g.tlo : lo, b = g.thi !== null ? g.thi : hi;
  return a < b ? [a, b] : [lo, hi];
}
function gradScale(lo, hi){
  const g = S.grad, t = g.thr !== null && hi > lo ? (g.thr - lo) / (hi - lo) : null;
  if (t !== null && t > 0 && t < 1) return [[0, g.lo], [t, g.mid], [1, g.hi]];
  return g.on ? [[0, g.lo], [1, g.hi]] : 'Viridis';
}
function axis(col, rows, which, lim, ref){
  const raw = P.data[col], rr = ref || rows;
  if (isNum(col)){
    const vals = rows.map(i => raw[i]);
    let mn = Infinity, mx = -Infinity;
    for (const i of rr){ const v = raw[i]; if (v < mn) mn = v; if (v > mx) mx = v; }
    if (!rr.length){ mn = 0; mx = 1; }
    const hi = lim !== null ? lim : (mx > 0 ? mx * 1.1 : (mx === 0 ? 1 : 0));
    return {cat: false, vals, range: [mn < 0 ? mn * 1.1 : 0, hi]};
  }
  const list = uniqSorted(rr.map(i => String(raw[i])));
  const idx = new Map(list.map((v, k) => [v, k]));
  return {cat: true, list, range: [-0.5, list.length - 0.5],
          vals: rows.map(i => idx.get(String(raw[i])) + P.jitter[which][i])};
}
const axisLayout = (a, col, label) => Object.assign(
  {title: {text: esc(label || col)}, range: a.range, showgrid: true, gridcolor: 'rgba(0,0,0,0.2)', griddash: 'dash', zeroline: false, automargin: true,
   showline: true, mirror: true, linecolor: 'black', linewidth: 1},
  a.cat ? {tickmode: 'array', tickvals: a.list.map((_, k) => k), ticktext: a.list.map(esc)} : {});
const cbar = name => Object.assign({title: {text: esc(name)}},
  C.legend === 'bottom' ? {} : {x: 1.02, xanchor: 'left', y: 1, yanchor: 'top', len: 0.45, lenmode: 'fraction'});
const hover = r => [...new Set([S.x, S.y, S.color, S.shape, ...S.info].filter(c => c))]
  .map(c => esc(c) + ': ' + esc(P.data[c][r] === null ? 'NA' : P.data[c][r])).join('<br>');
const dummy = (name, grp, title, marker, meta, off) => ({type: 'scatter', meta, visible: off ? 'legendonly' : true, mode: 'markers', x: [null], y: [null], name: esc(name),
  legendgroup: grp, legendgrouptitle: {text: '<b>' + esc(title) + '</b>'}, marker: Object.assign({size: 9}, marker), hoverinfo: 'skip', showlegend: true});

function override(r){
  const o = {};
  const apply = slot => {
    const v = isNum(S[slot]) ? P.data[S[slot]][r] : null;
    if (v === null) return;
    const hit = cutList(slot).filter(c => c.val !== null && v < c.val && (c.useC || c.useS)).sort((a, b) => b.val - a.val);
    hit.forEach(c => { if (c.useC) o.color = c.color; if (c.useS) o.symbol = c.shape; });
    if (hit.length) (o.below = o.below || []).push(hit[hit.length - 1].id);
  };
  S.prio === 'x' ? (apply('y'), apply('x')) : (apply('x'), apply('y'));
  return o;
}

function hiddenRow(cs, ss, ck, sk, o){
  if (cs.kind === 'cat' && S.hide.color.has(ck)) return true;
  if (ss.kind === 'cat' && S.hide.shape.has(sk)) return true;
  return (o.below || []).some(id => S.hide.cut.has(id));
}
function syncLegend(){
  const gd = $('plot'), idx = [], vis = [];
  (gd.data || []).forEach((t, i) => { if (t.meta){ idx.push(i); vis.push(S.hide[t.meta.sec].has(t.meta.key) ? 'legendonly' : true); } });
  if (idx.length) Plotly.restyle(gd, {visible: vis}, idx);
}
function legendClick(ev, dbl){
  const m = ev.data[ev.curveNumber].meta;
  if (!m) return false;
  const set = S.hide[m.sec], others = LEG[m.sec].filter(k => k !== m.key);
  if (!dbl) set.has(m.key) ? set.delete(m.key) : set.add(m.key);
  else {
    const isolated = !set.has(m.key) && others.every(k => set.has(k));
    set.clear();
    if (!isolated) others.forEach(k => set.add(k));
  }
  syncLegend(); dirty();
  return false;
}

// draw() draws the applied state A: the helpers above read S, so S is swapped to A while render() runs.
function draw(){
  const live = S;
  S = A;
  try { return render(); } finally { S = live; }
}
function layoutSplit(panels, rightChars, bottomLegend, title){
  const ts = S.tsize, n = panels.length, bottom = C.legend === 'bottom';
  const ml = 50 + 4 * ts, gx = 20 + 5 * ts, gy = 40 + 6 * ts;
  const mr = rightChars ? Math.min(420, Math.max(150, 70 + 0.62 * ts * rightChars)) : 20;
  const mt = (title ? 70 : 30) + 2 * ts, mb0 = 40 + 4 * ts, mb = mb0 + (bottomLegend ? 90 : 0);
  const avail = (S.pw === null ? Math.max(400, $('plot').clientWidth - 20) : S.pw) - ml - mr;
  const cols = S.perrow ? Math.max(1, Math.min(n, Math.round(S.perrow))) : Math.max(1, Math.min(n, Math.floor((avail + gx) / (320 + gx)))), nrow = Math.ceil(n / cols);
  let cw = Math.max(60, (avail - (cols - 1) * gx) / cols);
  if (S.pw === null) cw = Math.min(cw, 640);
  const Wp = cols * cw + (cols - 1) * gx;
  const ch = S.ph === null ? cw : Math.max(60, (S.ph - mt - mb - (nrow - 1) * gy) / nrow);
  const Hp = nrow * ch + (nrow - 1) * gy;
  const lay = {margin: {l: ml, r: mr, t: mt, b: mb, autoexpand: false}, width: ml + Wp + mr, height: mt + Hp + mb, autosize: false}, titles = [];
  panels.forEach((pn, k) => {
    const c = k % cols, r = Math.floor(k / cols);
    const x0 = c * (cw + gx) / Wp, x1 = x0 + cw / Wp, y1 = 1 - r * (ch + gy) / Hp, y0 = y1 - ch / Hp;
    lay['xaxis' + pn.sfx] = Object.assign(axisLayout(pn.xa, S.x, C.xlabel), {domain: [x0, x1], anchor: 'y' + pn.sfx, automargin: false});
    lay['yaxis' + pn.sfx] = Object.assign(axisLayout(pn.ya, S.y, C.ylabel), {domain: [y0, y1], anchor: 'x' + pn.sfx, automargin: false});
    titles.push({xref: 'paper', yref: 'paper', x: (x0 + x1) / 2, y: y1, xanchor: 'center', yanchor: 'bottom', yshift: 4, showarrow: false, text: '<b>' + esc(pn.key) + '</b>', font: {size: ts + 1}});
  });
  return {lay, titles, legendY: -(mb0 / Hp)};
}
function render(){
  const rows = [];
  for (let i = 0; i < P.n; i++){
    if (S.sub !== null && P.subplot.keys[i] !== S.sub) continue;
    if (S.grp !== null && P.group.keys[i] !== S.grp) continue;
    if (P.data[S.x][i] === null || P.data[S.y][i] === null) continue;
    rows.push(i);
  }
  const cs = colorSource(), ss = shapeSource();
  const clist = cs.kind === 'cat' ? uniqSorted(cs.keys) : [], slist = ss.kind === 'cat' ? uniqSorted(ss.keys) : [];
  let lo = Infinity, hi = -Infinity;
  if (cs.kind === 'cont') for (const v of cs.raw){ if (v !== null){ if (v < lo) lo = v; if (v > hi) hi = v; } }
  let panels = [{key: null, rows}];
  if (P.group && S.grp === null && S.gmode === 'split'){
    const by = new Map();
    rows.forEach(r => { const k = P.group.keys[r]; if (!by.has(k)) by.set(k, []); by.get(k).push(r); });
    const sp = P.group.values.filter(v => by.has(v)).map(v => ({key: v, rows: by.get(v)}));
    if (sp.length) panels = sp;
  }
  const split = panels[0].key !== null;
  let bar = false;
  const gr = gradRange(lo, hi), traces = [];
  panels.forEach((pn, k) => {
    pn.sfx = k ? String(k + 1) : '';
    pn.xa = axis(S.x, pn.rows, 'x', C.xlim, split && S.sharex ? rows : undefined);
    pn.ya = axis(S.y, pn.rows, 'y', C.ylim, split && S.sharey ? rows : undefined);
    const groups = new Map();
    pn.rows.forEach((r, j) => {
      const ck = cs.kind === 'cat' ? cs.keys[r] : '', sk = ss.kind === 'cat' ? ss.keys[r] : '';
      const o = override(r);
      if (hiddenRow(cs, ss, ck, sk, o)) return;
      const key = ck + '\u0001' + sk + '\u0001' + (o.color || '') + '\u0001' + (o.symbol || '');
      if (!groups.has(key)) groups.set(key, {ck, sk, o, x: [], y: [], t: [], c: []});
      const g = groups.get(key);
      g.x.push(pn.xa.vals[j]); g.y.push(pn.ya.vals[j]); g.t.push(hover(r)); g.c.push(cs.kind === 'cont' ? cs.raw[r] : 0);
    });
    groups.forEach(g => {
      const m = {size: S.size, opacity: 1, line: {width: 0}};
      if (g.o.color) m.color = g.o.color;
      else if (cs.kind === 'cat') m.color = colorFor(cs, g.ck, clist);
      else if (cs.kind === 'cont'){ Object.assign(m, {color: g.c, colorscale: gradScale(gr[0], gr[1]), cmin: gr[0], cmax: gr[1], showscale: !bar, colorbar: cbar(cs.name)}); bar = true; }
      else m.color = 'black';
      m.symbol = g.o.symbol || (ss.kind === 'cat' ? shapeFor(ss, g.sk, slist) : 'circle');
      const t = {type: 'scatter', mode: 'markers', x: g.x, y: g.y, text: g.t, hovertemplate: '%{text}<extra></extra>', marker: m, showlegend: false};
      if (pn.sfx){ t.xaxis = 'x' + pn.sfx; t.yaxis = 'y' + pn.sfx; }
      traces.push(t);
    });
  });
  clist.forEach(v => traces.push(dummy(v, 'color', cs.name, {color: colorFor(cs, v, clist), symbol: 'circle'}, {sec: 'color', key: v}, S.hide.color.has(v))));
  slist.forEach(v => traces.push(dummy(v, 'shape', ss.name, {color: 'gray', symbol: shapeFor(ss, v, slist)}, {sec: 'shape', key: v}, S.hide.shape.has(v))));
  LEG = {color: clist, shape: slist, cut: []};

  ['x', 'y'].forEach(slot => {
    if (!isNum(S[slot])) return;
    cutList(slot).forEach(c => {
      if (c.val === null || !(c.useC || c.useS)) return;
      traces.push(dummy(S[slot] + ' < ' + c.val, 'cutoff', 'Cutoff', {color: c.useC ? c.color : 'gray', symbol: c.useS ? c.shape : 'circle'}, {sec: 'cut', key: c.id}, S.hide.cut.has(c.id)));
      LEG.cut.push(c.id);
    });
  });
  const shapes = [], ann = [];
  const colCuts = split || S.grp !== null || S.sub !== null;
  const line = (o, color) => shapes.push(Object.assign({type: 'line', line: {color, width: 1.5, dash: 'dash'}}, o));
  panels.forEach(pn => {
    const xr = 'x' + pn.sfx, yr = 'y' + pn.sfx, xd = split ? xr + ' domain' : 'paper', yd = split ? yr + ' domain' : 'paper';
    if (!pn.xa.cat) cutList('x').forEach(c => { if (c.val !== null) line({xref: xr, yref: yd, x0: c.val, x1: c.val, y0: 0, y1: 1}, '#444'); });
    if (!pn.ya.cat) cutList('y').forEach(c => { if (c.val !== null) line({yref: yr, xref: xd, y0: c.val, y1: c.val, x0: 0, x1: 1}, '#444'); });
    if (colCuts) ['x', 'y'].forEach(slot => {
      const col = C[slot + 'cutcol'];
      if (!col || pn[slot + 'a'].cat) return;
      [...new Set(pn.rows.map(r => P.data[col][r]).filter(v => v !== null))].forEach(v => line(slot === 'x'
        ? {xref: xr, yref: yd, x0: v, x1: v, y0: 0, y1: 1} : {yref: yr, xref: xd, y0: v, y1: v, x0: 0, x1: 1}, '#444'));
    });
    if (!pn.ya.cat && C.cutoff !== null){
      line({yref: yr, xref: xd, y0: C.cutoff, y1: C.cutoff, x0: 0, x1: 1}, 'red');
      ann.push({xref: xd, yref: yr, x: 0, y: C.cutoff, xanchor: 'left', yanchor: 'bottom', showarrow: false, text: esc(C.cutoff_name), font: {color: 'red', size: S.tsize}});
    }
    if (S.yeqx && !pn.xa.cat && !pn.ya.cat){
      const a = Math.min(pn.xa.range[0], pn.ya.range[0]), b = Math.max(pn.xa.range[1], pn.ya.range[1]);
      line({xref: xr, yref: yr, x0: a, y0: a, x1: b, y1: b}, 'black');
    }
  });
  const sub = S.sub !== null ? esc(S.sub) : '';
  const title = C.title ? esc(C.title) + (sub ? '<br><sup>' + sub + '</sup>' : '') : sub;
  const dum = traces.filter(t => t.meta), bottom = C.legend === 'bottom';
  const chars = Math.max(0, ...dum.map(t => String(t.name).length + 3), ...dum.map(t => String(t.legendgrouptitle.text).length), cs.kind === 'cont' ? String(cs.name).length : 0);
  const sl = split ? layoutSplit(panels, bottom ? (cs.kind === 'cont' ? chars : 0) : (dum.length || cs.kind === 'cont' ? chars : 0), bottom && dum.length > 0, title) : null;
  const legend = bottom
    ? {orientation: 'h', x: 0.5, xanchor: 'center', y: split ? sl.legendY : -0.25, yanchor: 'top'}
    : {orientation: 'v', x: 1.02, xanchor: 'left', y: cs.kind === 'cont' ? 0.5 : 1, yanchor: 'top'};
  const layout = {title: title ? {text: title, x: 0.5} : undefined, shapes, annotations: ann, legend, hovermode: 'closest', plot_bgcolor: 'white', font: {size: S.tsize}};
  if (split){ Object.assign(layout, sl.lay); layout.annotations = ann.concat(sl.titles); }
  else Object.assign(layout, {xaxis: axisLayout(panels[0].xa, S.x, C.xlabel), yaxis: axisLayout(panels[0].ya, S.y, C.ylabel),
    autosize: S.pw === null && S.ph === null, width: S.pw ?? undefined, height: S.ph ?? undefined, margin: {t: title ? 70 : 30, r: 20}});
  const done = Plotly.react('plot', traces, layout, {responsive: true, displaylogo: false});
  const gd = $('plot');
  if (!wired && gd.on){
    wired = true;
    gd.on('plotly_legendclick', ev => legendClick(ev, false));
    gd.on('plotly_legenddoubleclick', ev => legendClick(ev, true));
  }
  return done;
}

function gear(kind, btn){
  const pop = $('pop'), isC = kind === 'color';
  const src = isC ? colorSource() : shapeSource();
  pop.innerHTML = '';
  if (src.kind !== 'cat'){
    if (src.kind === 'cont') gradGear(src);
    else pop.textContent = 'Choose a column in "' + (isC ? 'Dot color' : 'Dot shape') + '" first.';
  } else {
    const list = uniqSorted(src.keys), head = document.createElement('div');
    head.className = 'head';
    const reset = document.createElement('button');
    reset.textContent = 'Reset';
    reset.onclick = () => { delete (isC ? S.cmap : S.smap)[src.name]; instant(isC ? 'cmap' : 'smap'); gear(kind, btn); };
    head.innerHTML = '<b>' + esc(src.name) + '</b>';
    head.append(reset);
    pop.append(head);
    list.forEach(v => {
      const row = document.createElement('div'), lab = document.createElement('span');
      row.className = 'row'; lab.textContent = v;
      let ctl;
      if (isC){
        ctl = document.createElement('input'); ctl.type = 'color'; ctl.value = colorFor(src, v, list);
        ctl.onchange = () => { S.cmap[src.name][v] = ctl.value; instant('cmap'); };
      } else {
        ctl = document.createElement('select'); SYMS.forEach(s => ctl.add(new Option(s, s))); ctl.value = shapeFor(src, v, list);
        ctl.onchange = () => { S.smap[src.name][v] = ctl.value; instant('smap'); };
      }
      row.append(lab, ctl); pop.append(row);
    });
  }
  place(btn);
}
function gradGear(src){
  const pop = $('pop'), head = document.createElement('div'), reset = document.createElement('button'), bar = document.createElement('div'), note = document.createElement('div');
  const VIRIDIS = '#440154,#3b528b,#21918c,#5ec962,#fde725';
  let mn = Infinity, mx = -Infinity;
  for (const v of src.raw){ if (v !== null){ if (v < mn) mn = v; if (v > mx) mx = v; } }
  const paint = () => {
    const g = S.grad, r = gradRange(mn, mx), t = g.thr !== null && r[1] > r[0] ? (g.thr - r[0]) / (r[1] - r[0]) : null;
    const css = t !== null && t > 0 && t < 1 ? g.lo + ',' + g.mid + ' ' + (100 * t) + '%,' + g.hi : (g.on ? g.lo + ',' + g.hi : VIRIDIS);
    bar.style.background = 'linear-gradient(to right,' + css + ')';
  };
  head.className = 'head'; head.innerHTML = '<b>' + esc(src.name) + '</b>';
  reset.textContent = 'Reset (Viridis)';
  reset.onclick = () => { S.grad = newGrad(); instant('grad'); pop.innerHTML = ''; gradGear(src); };
  head.append(reset); pop.append(head); bar.className = 'bar'; pop.append(bar); paint();
  [['Low', 'lo', 'tlo', 'auto'], ['Mid', 'mid', 'thr', 'off'], ['High', 'hi', 'thi', 'auto']].forEach(([label, key, tkey, ph]) => {
    const row = document.createElement('div'), lab = document.createElement('span'), box = document.createElement('span');
    const col = document.createElement('input'), num = document.createElement('input');
    row.className = 'row'; lab.textContent = label; box.style.cssText = 'display:flex;gap:6px;align-items:center';
    col.type = 'color'; col.value = S.grad[key]; col.title = label + ' color';
    num.type = 'number'; num.step = 'any'; num.placeholder = ph; num.title = label + ' threshold (data value)'; num.value = S.grad[tkey] === null ? '' : S.grad[tkey];
    const setC = () => { S.grad[key] = col.value; if (key !== 'mid') S.grad.on = true; paint(); };
    const setT = () => { const v = parseFloat(num.value); S.grad[tkey] = Number.isNaN(v) ? null : v; paint(); };
    col.oninput = setC; col.onchange = () => { setC(); instant('grad'); };
    num.oninput = setT; num.onchange = () => { setT(); instant('grad'); };
    box.append(num, col); row.append(lab, box); pop.append(row);
  });
  note.className = 'note';
  note.textContent = mx >= mn ? 'Data range: ' + mn + ' to ' + mx + '. Low / High blank = that range; values beyond keep the end color. Mid inside the Low-High range bends the gradient there; blank = no bend.' : '';
  pop.append(note);
}
function place(btn){
  const pop = $('pop'), r = btn.getBoundingClientRect();
  pop.style.left = Math.max(4, Math.min(r.left, window.innerWidth - 300)) + 'px';
  pop.style.top = (r.bottom + 4) + 'px';
  pop.hidden = false;
}
function cutGear(slot, c, btn){
  const pop = $('pop');
  pop.innerHTML = '<div class="head"><b>' + esc(S[slot]) + ' &lt; ' + (c.val === null ? '(set a cutoff value)' : c.val) + '</b></div>';
  const add = (label, flag, ctl, prop) => {
    const row = document.createElement('div'), lab = document.createElement('label'), cb = document.createElement('input');
    row.className = 'row'; cb.type = 'checkbox'; cb.checked = c[flag];
    cb.onchange = () => { c[flag] = cb.checked; dirty(); };
    ctl[ctl.tagName === 'SELECT' ? 'onchange' : 'oninput'] = () => { c[prop] = ctl.value; c[flag] = cb.checked = true; dirty(); };
    lab.append(cb, ' ' + label); row.append(lab, ctl); pop.append(row);
  };
  const col = document.createElement('input'), sh = document.createElement('select');
  col.type = 'color'; col.value = c.color;
  SYMS.forEach(s => sh.add(new Option(s, s))); sh.value = c.shape;
  add('Color', 'useC', col, 'color'); add('Shape', 'useS', sh, 'shape');
  place(btn);
}
function optGear(btn){
  const pop = $('pop');
  pop.innerHTML = '<div class="head"><b>Plot options</b></div>';
  [['Dot size', 'size', 1, 60], ['Text size', 'tsize', 6, 48], ['Width (px)', 'pw', 200, 10000], ['Height (px)', 'ph', 200, 10000], ['Subplots per row', 'perrow', 1, 50]].forEach(([label, key, mn, mx]) => {
    const row = document.createElement('div'), lab = document.createElement('span'), inp = document.createElement('input'), auto = S[key] === null;
    row.className = 'row'; lab.textContent = label;
    inp.type = 'number'; inp.min = mn; inp.max = mx; inp.step = 1; inp.value = auto ? '' : S[key];
    if (auto) inp.placeholder = 'auto';
    inp.oninput = () => {
      const v = parseFloat(inp.value);
      if (Number.isNaN(v)){ if (auto || key === 'pw' || key === 'ph' || key === 'perrow'){ S[key] = null; dirty(); } }
      else { S[key] = Math.min(mx, Math.max(mn, v)); dirty(); }
    };
    row.append(lab, inp); pop.append(row);
  });
  [['Share X range', 'sharex'], ['Share Y range', 'sharey'], ['y=x line', 'yeqx']].forEach(([label, key]) => {
    const row = document.createElement('div'), lab = document.createElement('label'), cb = document.createElement('input');
    row.className = 'row'; cb.type = 'checkbox'; cb.checked = S[key];
    cb.onchange = () => { S[key] = cb.checked; dirty(); };
    lab.append(cb, ' ' + label); row.append(lab); pop.append(row);
  });
  const note = document.createElement('div');
  note.className = 'note'; note.textContent = 'Subplots per row (blank = auto) and Share X / Y range: used when the icon next to (All) in the group bar shows one subplot per group.';
  pop.append(note);
  place(btn);
}
function infoBtn(){ $('igear').innerHTML = 'Info (' + S.info.length + ') &#9662;'; }
function infoGear(btn){
  const pop = $('pop'), head = document.createElement('div'), clear = document.createElement('button');
  pop.innerHTML = '';
  head.className = 'head'; head.innerHTML = '<b>Hover info</b>';
  clear.textContent = 'Clear';
  clear.onclick = () => { S.info = []; infoBtn(); dirty(); infoGear(btn); };
  head.append(clear); pop.append(head);
  const note = document.createElement('div');
  note.className = 'note'; note.textContent = 'X, Y, dot color and dot shape columns are always shown.';
  pop.append(note);
  P.columns.forEach(c => {
    const lab = document.createElement('label'), cb = document.createElement('input'), row = document.createElement('div');
    row.className = 'row'; cb.type = 'checkbox'; cb.checked = S.info.includes(c);
    cb.onchange = () => { S.info = cb.checked ? [...S.info, c] : S.info.filter(k => k !== c); infoBtn(); dirty(); };
    lab.append(cb, ' ' + c); row.append(lab); pop.append(row);
  });
  place(btn);
}
function buildCuts(slot){
  const box = $(slot + 'cuts'), ok = isNum(S[slot]) && !C[slot + 'cutcol'], lab = document.createElement('b'), add = document.createElement('button');
  box.innerHTML = ''; lab.textContent = slot.toUpperCase() + ' cutoff' + (C[slot + 'cutcol'] ? ' (column ' + C[slot + 'cutcol'] + ')' : ''); box.append(lab);
  S.cut[slot].forEach(c => {
    const inp = document.createElement('input'), g = document.createElement('button'), rm = document.createElement('button');
    inp.type = 'number'; inp.step = 'any'; inp.disabled = g.disabled = !ok; inp.value = ok && c.val !== null ? c.val : '';
    inp.oninput = () => { const v = parseFloat(inp.value); c.val = Number.isNaN(v) ? null : v; dirty(); };
    g.className = 'gear'; g.innerHTML = '&#9881;'; g.title = 'Color / shape of points below this ' + slot.toUpperCase() + ' cutoff';
    g.onclick = e => cutGear(slot, c, e.currentTarget);
    rm.className = 'gear'; rm.innerHTML = '&times;'; rm.title = 'Remove this cutoff'; rm.disabled = !ok;
    rm.onclick = () => {
      const list = S.cut[slot];
      S.hide.cut.delete(c.id);
      if (list.length > 1) list.splice(list.indexOf(c), 1); else Object.assign(c, mkCut(), {id: c.id});
      $('pop').hidden = true; buildCuts(slot); dirty();
    };
    box.append(inp, g, rm);
  });
  add.className = 'gear'; add.textContent = '+'; add.title = 'Add another ' + slot.toUpperCase() + ' cutoff'; add.disabled = !ok;
  add.onclick = () => { S.cut[slot].push(mkCut()); buildCuts(slot); dirty(); };
  box.append(add);
}
function syncCut(){ ['x', 'y'].forEach(buildCuts); }

[['xsel', 'x', false], ['ysel', 'y', false], ['csel', 'color', true], ['ssel', 'shape', true]].forEach(([id, key, blank]) => {
  const el = $(id);
  if (blank) el.add(new Option('(none)', ''));
  P.columns.forEach(c => el.add(new Option(c, c)));
  el.value = S[key];
  el.onchange = () => {
    $('pop').hidden = true; $('pop').innerHTML = '';
    if (key === 'color' || key === 'shape'){ [S, A].forEach(st => { st[key] = el.value; st.hide[key].clear(); if (key === 'color') st.grad.tlo = st.grad.thr = st.grad.thi = null; }); draw(); return; }
    S[key] = el.value; S.cut[key].forEach(c => { S.hide.cut.delete(c.id); c.val = null; }); syncCut(); dirty();
  };
});
$('cgear').onclick = e => gear('color', e.currentTarget);
$('sgear').onclick = e => gear('shape', e.currentTarget);
$('ogear').onclick = e => optGear(e.currentTarget);
$('igear').onclick = e => infoGear(e.currentTarget);
$('prio').onchange = e => { S.prio = e.target.value; dirty(); };
$('apply').onclick = () => {
  const b = $('apply');
  b.disabled = true; b.textContent = 'Applying...'; b.classList.remove('dirty');
  A = structuredClone(S);
  setTimeout(async () => { try { await draw(); } finally { b.disabled = false; b.textContent = 'Apply'; } }, 30);
};
document.addEventListener('mousedown', e => { if (!$('pop').contains(e.target) && !e.target.classList.contains('gear')) $('pop').hidden = true; });

if (P.group){
  $('grptitle').textContent = P.group.name + ':';
  const box = $('grplist'), gm = document.createElement('button');
  gm.id = 'gmode'; gm.className = 'chip gm';
  const paintG = () => {
    gm.innerHTML = '<span class="' + (S.gmode === 'merge' ? 'on' : '') + '">&#9679;</span><span class="' + (S.gmode === 'split' ? 'on' : '') + '">&#9638;</span>';
    gm.title = S.gmode === 'merge' ? 'All groups merged in one plot - click for one subplot per group' : 'One subplot per group - click to merge all groups in one plot';
    gm.hidden = S.grp !== null;
  };
  gm.onclick = () => { S.gmode = S.gmode === 'merge' ? 'split' : 'merge'; paintG(); instant('gmode'); };
  [null, ...P.group.values].forEach(v => {
    const b = document.createElement('button');
    b.className = 'chip'; b.textContent = v === null ? '(All)' : v;
    b.onclick = () => { S.grp = A.grp = v; [...box.children].forEach(x => x.classList.toggle('on', x === b)); paintG(); draw(); };
    box.append(b);
  });
  box.firstChild.classList.add('on'); box.firstChild.after(gm); paintG();
  $('grpbar').hidden = false;
}
if (P.subplot){
  $('sidetitle').textContent = P.subplot.name;
  const ul = $('sublist');
  [null, ...P.subplot.values].forEach(v => {
    const li = document.createElement('li');
    li.textContent = v === null ? '(All)' : v;
    li.onclick = () => { S.sub = v; [...ul.children].forEach(x => x.classList.toggle('on', x === li)); dirty(); };
    ul.append(li);
  });
  ul.firstChild.classList.add('on');
} else {
  $('side').remove();
}
syncCut();
infoBtn();
draw();
</script>
</body></html>
'''


def render_html(payload, config, template):
    """Fill the template in a single pass with the JSON data, JSON options and the plotly.js bundle
    (taken from the installed plotly package, so the HTML file works offline) and return the page text."""
    dump = lambda obj: json.dumps(obj, allow_nan=False).replace('</', '<\\/')
    parts = {'PLOTLYJS': get_plotlyjs(), 'PAYLOAD': dump(payload), 'CONFIG': dump(config)}
    return re.sub(r'__(PLOTLYJS|PAYLOAD|CONFIG)__', lambda m: parts[m.group(1)], template)


def safe_name(value, used):
    """Turn a subplot value into a file name part: characters not allowed in file names and white space become '_';
    a repeated result gets a numeric suffix so two values never share a file. Added in 1.2b."""
    name = re.sub(r'[\\/:*?"<>|\s]+', '_', str(value)).strip('_') or 'subplot'
    base, k = name, 1
    while name in used:
        k += 1
        name = f'{base}_{k}'
    used.add(name)
    return name


def save_png(args, html_path, payload):
    """Render the saved page in headless Chromium (playwright) and save PNG file(s) next to the HTML page.

    <input name>_scatter.png is the plot in its start state; with --save-separate every --subplotcol value is also
    saved as <subplot value>_<input name>_scatter.png. A missing playwright / Chromium only prints how to install it,
    the HTML page is kept. Added in 1.2b.
    Update 1.3: the page draws its applied state A, so the script sets A.sub before drawing.
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print('ERROR: --save-png needs playwright. Run: pip install playwright  then: playwright install chromium')
        return
    stem, folder, used = Path(html_path).stem, Path(html_path).parent, set()
    jobs = [(None, f'{stem}.png')]
    if args.save_separate:
        jobs += [(v, f'{safe_name(v, used)}_{stem}.png') for v in payload['subplot']['values']]
    script = "async v => { A.sub = v; await draw(); return Plotly.toImage('plot', {format: 'png', scale: 2}); }"
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport={'width': 1600, 'height': 900})
            page.goto(Path(html_path).resolve().as_uri())
            page.wait_for_function("typeof draw === 'function' && document.getElementById('plot').data")
            for value, name in jobs:
                data_url = page.evaluate(script, value)
                (folder / name).write_bytes(base64.b64decode(data_url.split(',', 1)[1]))
                print(f'PNG written to: {os.path.abspath(folder / name)}')
            browser.close()
    except Exception as exc:
        print(f'ERROR: could not save PNG ({str(exc).splitlines()[0]}). If Chromium is missing run: playwright install chromium')


def check_png_args(args, payload):
    """Disable --save-png / --save-separate (with a warning) when their requirements are missing:
    --save-png needs --output, --save-separate needs --save-png and --subplotcol. Added in 1.2b."""
    if args.save_png and not args.output:
        print('WARNING: --save-png needs --output (directory); no PNG is saved.')
        args.save_png = False
    if args.save_separate and not args.save_png:
        print('WARNING: --save-separate only works with --save-png and --output; ignored.')
        args.save_separate = False
    if args.save_separate and not payload['subplot']:
        print('WARNING: --save-separate needs --subplotcol; only the full plot PNG is saved.')
        args.save_separate = False


def host_address():
    """Return the IP address other machines can use to reach this one (falls back to 127.0.0.1). Added in 1.3."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(('10.255.255.255', 1))
            return probe.getsockname()[0]
    except OSError:
        return '127.0.0.1'


def serve_page(html_path, port):
    """Serve the folder of the saved page over HTTP, print the URL with the port and block until Ctrl+C.

    port None -> the system gives any free port; a port that cannot be opened prints an error and returns.
    Added in 1.3 for --url / --port.
    """
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *_):
            pass
    handler = functools.partial(Quiet, directory=str(Path(html_path).parent))
    try:
        server = http.server.ThreadingHTTPServer(('0.0.0.0', port or 0), handler)
    except OSError as exc:
        print(f'ERROR: cannot open port {port}: {exc}')
        return
    name, port = quote(Path(html_path).name), server.server_address[1]
    print(f'Plot URL: http://{host_address()}:{port}/{name}')
    print(f'Same machine: http://localhost:{port}/{name}  (Ctrl+C to stop)')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nServer stopped.')
    finally:
        server.server_close()


def scatter_plotly(args):
    """Load the table, build the interactive HTML page and save it (--output) and/or open it (--show).

    When --output is None the page is written to a temporary folder and --show is enabled automatically.

    Update 1.2b: with --save-png the plot is also saved as PNG (and one PNG per subplot with --save-separate).
    Update 1.3: with --url the page is served over HTTP after saving (and --show is not forced when --output is None);
    --port without --url is ignored with a warning.
    """
    if args.output is None and not args.url:
        args.show = True
    if args.port is not None and not args.url:
        print('WARNING: --port only works with --url; ignored.')
    df = load_dataframe(args)
    payload = build_payload(df, args)
    check_png_args(args, payload)
    html = render_html(payload, build_config(df, args), get_html_template())
    if args.output:
        os.makedirs(args.output, exist_ok=True)
        path = os.path.join(args.output, Path(args.input).stem + '_scatter.html')
    else:
        path = os.path.join(tempfile.mkdtemp(), Path(args.input).stem + '_scatter.html')
    with open(path, 'w', encoding='utf-8') as handle:
        handle.write(html)
    print(f'Plot written to: {os.path.abspath(path)}')
    if args.save_png:
        save_png(args, path, payload)
    if args.show:
        webbrowser.open(Path(path).resolve().as_uri())
    if args.url:
        serve_page(path, args.port)


def main() -> None:
    """Parse the arguments and run scatter_plotly."""
    args = import_args()
    scatter_plotly(args)


if __name__ == '__main__':
    main()