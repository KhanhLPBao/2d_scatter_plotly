# 2D_scatter_plotly.py — build log

`Claude khanhle2's Python script making, version: 2.1`

Feed this file back to Claude with `/python-scriptmaking` to replicate the job. Plot request, so it is delegated to `python-plotscriptmaking` (handoff token `PLOTSKILL_HANDOFF`, sub-skill version 1.1).

## 1. Original request (verbatim)

> rewrite this script, use /python-scriptmaking skill. Set version to 1.0
>
> * change plot library to plotly
> * In case of --subplot declared, list all unique value of column --subplot to the right, when click to the value show its plot. If no value be declared, show the plot without declare --subplot (all values)
> * deprecated --xcol and  --ycol, have dropdown options to select value for x and y columns from all columns recorded on CSV or TSV files
> * deprecated all plot configurations of mathplotlib
> * dotshape and dotcolor has configuration icon with dropdown list like --xcol and --ycol. Configuration icon allow to adjust color or dot shape of each value
> * script name is 2D_scatter_plotly.by
> * Export both the script and the log file

Input file: `2_D_scatter_plot_2.py` (matplotlib + seaborn, 596 lines, no functions, no `import_args`).

## 2. Steps and conversation

| # | Step | What happened |
|---|------|---------------|
| 1 | Skill start | Printed the initial message from `Config/initials.md`; read `Rules/1.md`, `2.md`, `3.md`; recognised a plot request and delegated to `python-plotscriptmaking` (default plotting args table). |
| 2 | Analyse original script | Listed every original arg and feature (xcol/ycol, colorcol, colorcol-value, dotshape, dotshape-value, subplot grid, subplot spacing, legend, cutoff, yeqx, enable-number, xlim/ylim, categorical x with jitter). |
| 3 | Conflicts found | Three questions asked (below). Filename `2D_scatter_plotly.by` read as `2D_scatter_plotly.py`. |
| 4 | Clarification answers | See table below. |
| 5 | Build | Drafted script; line count = 103 lines of code (< 200), so ONE script, no component scripts. |
| 6 | Test | Python side run with a stub of `plotly.offline` (real plotly not installable in the sandbox); page logic driven in headless Chromium with a stub `Plotly.react`. |
| 7 | Export | Script + this log. |

### Clarification Q&A

| Question | Answer |
|----------|--------|
| Default plot arg `--valcol` is required but x/y now come from dropdowns | **Remove it** (dropdowns replace it) |
| Old `--colorcol`, `--colorcol-value`, `--dotshape`, `--dotshape-value` (and `--enable-number`, which needs `--colorcol`) | **Remove them all**; UI only (`--enable-number` and `--number-size` dropped too) |
| Which matplotlib args are deprecated | **Keep `--legend` (right/bottom)**, remove only `--legend-ncol` |

## 3. Decisions taken without a question (review these)

1. Filename typo `.by` -> `.py`.
2. Always removed as matplotlib-only / meaningless with one plot at a time: `--plotconfig_top/bottom/left/right/w_space/h_space`, `--subplot-left/right/top/bottom/wspace/hspace`, `--xplotlim`, `--yplotlim`, `--subplotmaxcol`, `--subplotmaxrow`.
3. `--export-plot` removed: it was never used by the original script; saving is now `--output`.
4. `--output` is a directory (default-args rule); file name `<input stem>_scatter.html`. `--output` None -> nothing saved, `--show` enabled (page written to a temp folder to be opened).
5. `--subplotcol` is the default-args flag; `--subplot` kept as an alias. Several columns (`A,B`) form composite values `A | B`.
6. Right-hand list has an extra `(All)` entry (selected at start) so the full plot can be restored; no `--subplotcol` -> no list, all rows plotted.
7. `--groupcol` (default arg, kept): each group gets its own color until a column is chosen in the Dot color dropdown (since 1.1 its values are also listed on top, see section 6).
8. Dot color column: numeric column with more than 12 unique values -> continuous Viridis colorbar (no per-value gear); values that are all `#hex` or red/blue/green/white/black/gray are used directly as colors; otherwise a categorical HSL palette. No color column -> black dots.
9. Dot shape: 14 plotly symbols selectable per value; default order circle, x, square, triangle-up, triangle-down, diamond, pentagon, star, hexagon, hexagon2, ...
10. Initial dropdown selection: X = first column, Y = first numeric column other than X.
11. `--xlim` / `--ylim` default = 10% above the highest value (default-args rule; original used 5%). Lower bound stays 0 unless the data has negative values.
12. Categorical x or y column: points placed on category positions with seeded jitter (sd 0.04), as the original did for x.
13. Legend: merged legend with bold headers per type (dot color / dot shape) kept; since 1.2 legend items are clickable (see section 7).
14. `--xline`/`--yline` (default args) added next to the original `--cutoff`/`--cutoff-name`/`--yeqx`, which are kept (since 1.1 they are the initial values of the X / Y cutoff inputs).
15. The plotly.js bundle is taken from the installed `plotly` Python package and embedded, so the HTML works offline.

## 4. Final command line

| Group | Argument | Required | Default |
|-------|----------|----------|---------|
| IO_group | `-i/--input` | yes | None (xlsx, csv, tsv) |
| IO_group | `-o/--output` | no | None (directory) |
| IO_group | `--sheet` | no | Sheet1 |
| IO_group | `--url` | no | False (serve the page over HTTP, print URL with port, Ctrl+C to stop) |
| IO_group | `--port` | no | None (any free port; only used with `--url`) |
| Plot_group | `-x/--xcol`, `-y/--ycol` | no | None (column selected in the X / Y dropdown on open; default first column / first numeric column) |
| Plot_group | `--groupcol` | no | None (values listed on top, click to show one group; (All) = everything) |
| Plot_group | `--subplotcol` / `--subplot` | no | None |
| Plot_group | `--title`, `--xlabel`, `--ylabel` | no | None (`--xlabel` / `--ylabel` no longer have short flags since 1.3) |
| Plot_group | `--info` (repeatable) | no | None (columns ticked by default in the Hover info list, added to the hover text) |
| Plot_group | `--show` | no | False |
| Config_group | `--xlim`, `--ylim` | no | 10% above highest value |
| Config_group | `--cutoff`, `--cutoff-name` | no | None, `∆Signal threshold` |
| Config_group | `--yeqx` | no | False |
| Config_group | `--legend` | no | right (right/bottom) |

Removed in 2.0: `--xline` and `--yline` (the X / Y cutoffs are set on the page, several per axis).

Non-native libraries: `pandas`, `plotly`, `openpyxl` (xlsx only) -> `pip install pandas plotly openpyxl`.

## 5. Replication prompt

`/python-scriptmaking` Rewrite `2_D_scatter_plot_2.py` as `2D_scatter_plotly.py`, version 1.0, using plotly. Output is one self-contained HTML page. Dropdowns choose X, Y, dot color and dot shape columns from all table columns (csv/tsv/xlsx). Gear icons beside dot color and dot shape adjust the color / shape of each value. `--subplotcol` (alias `--subplot`) lists its unique values on the right; clicking one shows its plot, `(All)` shows everything. Remove `--xcol`, `--ycol`, `--valcol`, `--colorcol`, `--colorcol-value`, `--dotshape`, `--dotshape-value`, `--enable-number`, `--number-size`, `--legend-ncol`, `--export-plot`, all matplotlib plot-config / subplot-grid args. Keep `--legend`, `--cutoff`, `--cutoff-name`, `--yeqx`, `--xlim`, `--ylim`, `--xlabel`, `--ylabel`, `--title`, `--show`, plus the default plot args. Apply decisions in section 3.

Update 1.1 prompt: `/python-scriptmaking` update `2D_scatter_plotly.py`: (a) `--groupcol` unique values on top, under the X / Y / dot color / dot shape controls, behaving like `--subplot` (click one to show it, `(All)` for everything); (b) next to dot shape add X cutoff and Y cutoff inputs, disabled when the selected column is not numeric, each drawing a dashed line (initial value from `--xline` / `--yline`) and each with a gear to set color and/or dot shape for values under the cutoff of that column; (c) next to the cutoffs add a select for which style wins when a point is below both (answer given: add the option; default Y). Apply decisions in section 6.

Update 1.2 prompt: `/python-scriptmaking` update `2D_scatter_plotly.py`: (a) fix the overlap between the dot color gradient bar and the dot shape legend; (b) legend entries can be deselected (not for gradient color, which has none) so only chosen unique values stay on the plot. Apply decisions in section 7.

Update 1.2a prompt: `/python-scriptmaking` update `2D_scatter_plotly.py`: include `--info` to add the information of the column declared by this arg to the hover text of each dot; it can be called multiple times. Apply decisions in section 8.

Update 1.3 prompt: `/python-scriptmaking` update `2D_scatter_plotly.py`: (a) `--xcol`/`-x` and `--ycol`/`-y` set the default X / Y dropdown columns on open (short flags of `--xlabel` / `--ylabel` dropped); (b) black line around the plot; (c) option icon next to the dot shape gear to adjust dot size and text size; (d) "Hover info" dropdown with a tick list of all columns, `--info` = default ticks; (e) an "Apply" button, nothing is redrawn before it is pressed (dropdowns, gears, cutoffs, group / subplot lists, legend clicks, size settings); (f) `--url` serves the page and prints the URL with the port, `--port` fixes the port, otherwise any free port. Apply decisions in section 9.

Update 1.4 prompt: `/python-scriptmaking` update `2D_scatter_plotly.py`: (a) the Apply button does not hold back the `--groupcol` selection, the Dot color / Dot shape dropdowns and their per-value gears: those act at once; (b) plot options also adjust plot width and height, applied only on Apply (blank = fit the window); (c) when the dot color is a Viridis gradient, the Dot color gear sets custom low and high gradient colors. Apply decisions in section 10.

Update 1.5 prompt: `/python-scriptmaking` update `2D_scatter_plotly.py`: when the dot color is a gradient, the Dot color gear also sets a threshold where the color changes. Answers given: the gradient bends at the threshold through a mid color (low -> mid -> high); set on the page only, no command-line argument. Apply decisions in section 11.

Update 1.6 prompt: `/python-scriptmaking` update `2D_scatter_plotly.py`: the Dot color gear of a gradient color also sets thresholds for the low, mid and high color (a data value for each). Apply decisions in section 12.

Update 1.7 prompt: `/python-scriptmaking` update `2D_scatter_plotly.py`: (a) `--groupcol` no longer colors the dots, they stay black unless a column is chosen in Dot color; (b) an icon next to `(All)` on the group bar switches between one merged plot of all groups and one subplot per group value (titled with the value, next to each other). Answers given: wrapped grid with as many subplots per row as fit the window width or the plot width option, subplots square by default, black line around each; "Share X range" / "Share Y range" in the plot options. Apply decisions in section 13.

Update 2.0 prompt: `/python-scriptmaking` update `2D_scatter_plotly.py`: (a) the X and Y cutoff section on the plot allows several cutoffs per axis; (b) `--xline` and `--yline` are removed. Answer given: a point below several cutoffs of one axis takes the style of the lowest cutoff it is below. Apply decisions in section 14.

Update 2.1 prompt: `/python-scriptmaking` update `2D_scatter_plotly.py`: add `--xcutoffcol` and `--ycutoffcol`; when declared, the manual X / Y cutoff setup on the plot is disabled and the cutoff values come from that column, for each subplot or when one member of `--groupcol` is selected, not shown on the (All) tab. Answers given: also when one `--subplotcol` value is selected (hidden on both (All)); one dashed line per distinct value. Apply decisions in section 15.

Update 2.2 prompt: `/python-scriptmaking` update `2D_scatter_plotly.py`: add to the plot options a choice to draw a black line of the equation y=x, named "y=x line". Apply decisions in section 17.

## 6. Update 1.1 — request, answers and decisions

### Request (verbatim)

> update:
>
> * add --groupcol to select the value on that column as group. Unique value of --groupcol will be on top, under selection of X, Y,dotshape and color config
> * Next to dotshape is x and y cutoff value. Disabled if the column selected cannot set cutoff. Have configuration to set color or dotshape if value under the cutoff value of that column

### Clarification Q&A

| Question | Answer |
|----------|--------|
| How should the --groupcol values on top behave when clicked? | like --subplot |
| Do the new X/Y cutoff inputs also draw a line on the plot? | Yes, draw a dashed line at each cutoff (initial value from --xline / --yline) |
| A point can be below both the X cutoff and the Y cutoff. Which style wins? | Add option next to cutoff for X and Y |

### Decisions taken without a question (review these)

1. "like --subplot" = single-select list with an extra `(All)` entry (selected at start); it sits in a bar under the dropdown row and combines with the right-hand subplot list (a row must match both).
2. `--groupcol` still colors the groups until a column is chosen in the Dot color dropdown (kept from 1.0).
3. The "Below both" select (X / Y, default **Y**) sits right after the two cutoff inputs. Styles are layered: the losing cutoff is applied first, then the winning one overrides only the properties (color / shape) it has switched on.
4. "Under the cutoff" = value strictly lower than the cutoff. Rows with an empty value never match.
5. Each cutoff gear has two checkboxes (Color, Shape), each with its own picker; changing a picker switches its checkbox on. Nothing is restyled until one is on.
6. Cutoff values belong to the X / Y slot: choosing another column for that slot resets the value to `--xline` / `--yline` (or empty); the color / shape settings are kept. A non-numeric column disables the input, the gear and its line.
7. Restyled points get a legend entry (`<column> < <value>`) under a bold "Cutoff" header.
8. Version moved 1.0 -> 1.1: plot values (points restyled, groups filtered) and legend components changed, no new required argument.

## 7. Update 1.2 — request and decisions

### Request (verbatim)

> update:
>
> * dot color and dot shape legend overlap each other when dot color is gradient color
> * add ability to deselect a legend (not worked on gradient color) to only select certain type of unique value on the plot

No clarification needed; decisions taken (review these):

1. Overlap fix: with a gradient dot color and `--legend right`, the colorbar is placed in the upper part of the right margin (45% of plot height) and the legend starts at mid-height below it. With `--legend bottom` the colorbar stays at the right and the legend at the bottom (they did not share a position). Not checked with real plotly.js rendering.
2. Legend click hides / shows that value; double-click keeps only that value, a second double-click restores all (plotly's usual legend behavior, rebuilt on the page because the legend entries are separate helper traces). Hidden entries are greyed.
3. Works for dot color values, dot shape values and the "Cutoff" entries (hides points below that cutoff). The gradient color has no entries, so nothing to deselect; dot shape entries still work with a gradient color.
4. Hidden values are removed from the plot but axis ranges are kept, so the view does not jump. Choosing another column in Dot color / Dot shape, or another X / Y column for a cutoff, clears the matching hidden entries.
5. Version 1.1 -> 1.2: legend components and plotted values changed, no new argument.

## 8. Update 1.2a — request and decisions

### Request (verbatim)

> update:
>
> * include --info to add information on the column declared by this args to the information appeared when hover the mouse to the dot. Can be called multiple times

No clarification needed; decisions taken (review these):

1. `--info` uses `action='append'`; each use may also hold `col1,col2` (same convention as the other column args). Unknown column names stop the run and list the valid names.
2. Hover order: X, Y, dot color, dot shape, then the `--info` columns; a column already shown is not repeated. Empty values show `NA` (this also applies to the existing hover lines).
3. Version 1.2 -> 1.2a (third character): optional argument, no change to plotted values, legends or required arguments; earlier commands give the same result.

## 9. Update 1.3 — request, answers and decisions

### Request (verbatim)

> read the .md for log file and adjust the script to include:
>
> * --xcol or -x; --ycol or -y: to setup default x and y value on open the plot on browser
> * The plot is covered with black line around
> * Have configuration to adjust dot size and text size, marked as option icon on top right, next to dotshape icon
> * Have a dropdown and tick list to including value on those columns to the plot (similar to --info, with --info now set the default chosen value)
> * Set a button "Apply" to only apply any changes to the plot when press this, not automatically apply to prevent the case the adjustment is too heavy and broke the browser
> * Set --url. When declared, show the url with ports to the terminal, used when on server.

### Clarification Q&A

| Question | Answer |
|----------|--------|
| `-x` / `-y` are already the short flags of `--xlabel` / `--ylabel`; how to resolve? | Drop the short flags of `--xlabel` and `--ylabel` |
| What should the Apply button hold back? | Everything: dropdowns, gears, cutoffs, group / subplot lists, legend clicks, size settings |
| How should `--url` work on a server? | Ports run randomly / any free port is found if `--port` is not declared |

### Decisions taken without a question (review these)

1. `--url` is a flag; `--port` (int) is a separate IO_group argument. The page is served from the folder holding the HTML (`--output`, or the temp folder) on `0.0.0.0`; the terminal prints `http://<server ip>:<port>/<file>` and the `localhost` form, and blocks until Ctrl+C. A `--port` that cannot be opened prints an error and the script ends (no silent fallback). `--port` without `--url` is ignored with a warning.
2. With `--url` and no `--output`, `--show` is no longer forced on (a server has no browser); `--show` still works if given. `--save-png` runs before the server starts.
3. `--xcol` / `--ycol` take exactly one column; unknown names list the valid columns. Without them the 1.2 defaults stay.
4. "Black line around" = a 1 px black frame on the plot area (axis lines mirrored on all four sides), not a border on the dots.
5. Option icon = a three-bar button placed right after the dot shape gear (not the far right of the page); its panel has Dot size (default 9, 1-60) and Text size (default 12, 6-48; applies to axis titles, ticks, legend, title and the cutoff label).
6. "Hover info" is a button with a tick list of all columns; `--info` columns are ticked at start. X, Y, dot color and dot shape columns stay in the hover text always. Hover order: X, Y, dot color, dot shape, then the ticked columns in tick order.
7. Apply: controls edit a pending state; Apply copies it to the applied state and redraws. The Apply button turns solid blue while changes are pending and shows "Applying..." during the redraw. A legend click only greys / restores that legend entry until Apply (points and axes change on Apply). The PNG export (`--save-png`) draws the start state as before.
8. Version 1.2b -> 1.3: plotted frame, legend / hover behavior and interaction changed (second number). The removed `-x` / `-y` short flags of `--xlabel` / `--ylabel` mean an old command using them must be edited, which is a judgement call - bump to 2.0 if you consider that a breaking input change.
9. The log had no entry for 1.2b (`--save-png`, `--save-separate`), although the script already contained it; nothing was written for it here.

## 10. Update 1.4 — request, answers and decisions

### Request (verbatim)

> update:
>
> * Apply button not apply to --group selection and Colorcol and dotshape
> * On the option, including adjust plot height and width, they will only adjusted after press apply button
> * Also if available allow adjust gradient color in case of Viridis scale

### Clarification Q&A

| Question | Answer |
|----------|--------|
| Which controls act at once, with no Apply press? | The group list, the Dot color dropdown, the Dot shape dropdown and the per-value color and shape gears |
| How should the Viridis gradient be adjustable? | Custom low and high color pickers |

### Decisions taken without a question (review these)

1. At-once controls redraw only their own fields; every other pending change (X / Y, cutoffs, sizes, hover info, subplot list, legend clicks) stays pending and the Apply button stays blue until pressed.
2. The subplot list on the right, the cutoff gears, and the "Below both" select are not in the at-once list and still wait for Apply.
3. Plot width / height (px, 200-10000) sit in the option panel next to dot and text size; blank = fit the window, and they only change on Apply. A fixed size can exceed the window, so the plot area scrolls.
4. Gradient: the Dot color gear of a numeric column with more than 12 unique values shows a Viridis preview bar plus Low / High color pickers. Choosing a color switches the scale to a two-color gradient (low -> high, no Viridis mid tones); "Reset (Viridis)" returns to Viridis. One gradient setting is shared by every gradient column. Color pickers redraw when the picker is committed, not on every drag step.
5. The script file on disk already held a partial 1.3a (at-once group / color / shape, width / height, new text in the manual) that was not made in this log; it was kept and completed rather than replaced. Version set to 1.4 (second number): plotted values, legend behavior and plot size changed, no new argument.

## 11. Update 1.5 — request, answers and decisions

### Request (verbatim)

> In case dotcolor is gradient, allow to setup threshold for color change

### Clarification Q&A

| Question | Answer |
|----------|--------|
| What should the threshold do to the gradient dot color? | Midpoint: the gradient bends at the threshold (low color, mid color at the threshold, high color) |
| How should the threshold be set? | On the page only (number input in the Dot color gear) |

### Decisions taken without a question (review these)

1. The Dot color gear of a gradient (numeric column, more than 12 unique values) gets a **Mid color (at threshold)** picker (default `#21918c`, the Viridis mid tone) and a **Threshold** number input (blank = off, placeholder `off`). The preview bar shows the bend, and a note lists the data range of the column.
2. Color scale with a threshold `t`: low color at 0, mid color at `(t - min) / (max - min)`, high color at 1, smooth between the stops. A threshold equal to or outside the data range cannot bend the scale and is ignored (the scale stays as before, Viridis or low -> high).
3. With a threshold and no custom colors, the low / high colors are the Viridis end colors (`#440154`, `#fde725`), so the bar is a three-color scale, not full Viridis. Changing the mid color alone does not switch off Viridis; it only matters once a threshold is set.
4. Same rules as the other gradient settings of 1.4: acts at once (no Apply press, other pending changes stay pending); one setting shared by every gradient column; "Reset (Viridis)" clears colors and threshold; the number input redraws when committed (change / Enter / leave the field), the preview bar follows typing.
5. Because a threshold value belongs to one column's data range, choosing another Dot color column **clears the threshold** (colors are kept). Any open gear panel is also closed and emptied when a dropdown changes, so a late field event cannot write the old value back.
6. No new command-line argument, no `--save-png` change (the PNG draws the applied state, which holds the threshold).
7. Version 1.4 -> 1.5 (second number): the plotted gradient can change (only when a threshold is used; without one every earlier command gives the same plot). Third character `1.4a` would also be defensible - bump as you see fit.
8. Tested with a stub of `plotly.offline` and a stub `Plotly.react` in headless Chromium (color scale stops, range, reset, column change, categorical gear and Apply regression); real plotly.js rendering of the bend was not checked.

## 12. Update 1.6 — request and decisions

### Request (verbatim)

> can you make a update allow me to setup threhold for low, mid and high threshold?

No clarification asked; the reading below is a judgement call, review it (if you meant something else, e.g. hard color bands, say so and it will be changed).

### Decisions taken without a question (review these)

1. Reading: each of Low / Mid / High color in the Dot color gear gets a number input, the **data value** where that color sits on the gradient. Low threshold = value shown with the low color, High threshold = value shown with the high color, Mid threshold = the bend of 1.5.
2. Low / High blank = lowest / highest value of the column (placeholder `auto`); values below the low or above the high threshold keep the end color (plotly color min / max), and the colorbar shows the Low-High range. Mid blank = no bend (placeholder `off`).
3. Invalid input is ignored, not corrected: Low >= High falls back to the column range; a Mid outside the Low-High range cannot bend the scale (as in 1.5).
4. Same rules as 1.4 / 1.5: acts at once (other pending changes stay pending), one setting shared by every gradient column, number inputs redraw when committed, preview bar follows typing, "Reset (Viridis)" clears colors and thresholds. Setting only Low / High thresholds keeps the Viridis scale and just changes its range.
5. Choosing another Dot color column clears all three thresholds (colors kept), because the values belong to one column's range.
6. No new command-line argument. Version 1.5 -> 1.6 (second number): the plotted gradient range can change when thresholds are used; without them every earlier command gives the same plot.
7. Tested with a stub of `plotly.offline` and a stub `Plotly.react` in headless Chromium (range, scale stops, invalid input, reset, column change, categorical gear and Apply regression); real plotly.js rendering was not checked.

## 13. Update 1.7 — request, answers and decisions

### Request (verbatim)

> update:
>
> * If --group be declared, not set it as default for dotcolor, keep every dots black if no column be selected on dotcolor
> * Selection (All) on group bar will have icon to show merged value of all group (current plot) or make subplots with title is value of --group column next to each other

### Clarification Q&A

| Question | Answer |
|----------|--------|
| How should the group subplots be arranged next to each other? | Wrapped grid, as many per row as fit the window width or the width set in the options; all subplots square by default, with a black line around each |
| Should all subplots share the same X and Y axis range? | Setup options "Share X range" and "Share Y range" in the options section |

### Decisions taken without a question (review these)

1. `--groupcol` no longer colors the dots: no Dot color column = black dots and no color legend. This replaces decision 7 of section 3 and decision 2 of section 6. The group column is not added to the hover text on its own (tick it in Hover info if wanted).
2. Icon: a two-symbol toggle (● merged, ▦ subplots, the active one highlighted) right after the `(All)` chip, visible only while `(All)` is selected. Default merged. It acts at once (like the rest of the group bar), without Apply.
3. Subplots: one per group value that has rows after the right-hand subplot list filter, in the order of the group list; groups without rows are skipped. Titled with the value in bold above each plot.
4. Grid: a cell needs at least 320 px, so columns = as many as fit the window width (or the Width option), never more than the groups. Cells are square and at most 640 px when no Width is set; a Width option fixes the total width; a Height option fits the rows into that height and the cells stop being square.
5. Each subplot has its own axis titles / ticks and the black frame (axis lines on all four sides) of earlier versions.
6. "Share X range" / "Share Y range" are in the plot options (default **on**), wait for Apply, and only matter in the subplot view. Shared = range (or categories) of all shown rows; not shared = each subplot's own rows. `--xlim` / `--ylim` still apply.
7. One color scale (same min / max on every subplot) and one colorbar / legend for all subplots. Cutoff lines, the `--cutoff` line and `y=x` are drawn on every subplot; in the merged view they are drawn as before.
8. Subplot view uses fixed margins so the squares stay square; the right margin is estimated from the longest legend text, so a very long legend text can be cut.
9. `--save-png` still draws the start state (merged); `--save-separate` unchanged.
10. Version 1.6 -> 1.7 (second number): the plotted dots of a `--groupcol` command change (black instead of grouped colors) and the plot can be split. Tested with a stub of `plotly.offline` and a stub `Plotly.react` in headless Chromium (black dots, icon, five square panels in a wrapped grid, titles, share options, width / height options, group click back to one plot, gradient in subplots); real plotly.js rendering (domain references in shapes / annotations, margins) was not checked.

## 14. Update 2.0 — request, answers and decisions

### Request (verbatim)

> update:
>
> * x and y cutoff section on plot be adjusted to allow set multiple cutoffs
> * --xline and --yline deprecated

(Prompted by the question why `--yline 3.5 --yline 2.0` marked only 2.0: the argument took one number and argparse kept the last one.)

### Clarification Q&A

| Question | Answer |
|----------|--------|
| A point below several cutoffs of the same axis (e.g. Y < 3.5 and Y < 2.0): which cutoff's style does it take? | The lowest cutoff it is below (below 2.0 = style of 2.0, between 2.0 and 3.5 = style of 3.5) |

### Decisions taken without a question (review these)

1. "Deprecated" is read as **removed** (as in the first request of this log): `--xline` / `--yline` no longer exist, so a command that still uses them stops with an argparse "unrecognized arguments" error. There is no command-line way to preset cutoffs any more (page only). This overrides decision 14 of section 3 and the `--xline` / `--yline` parts of sections 6 and 9.
2. Each axis shows its cutoff rows: value input, gear (color / shape of points below it), a cross to remove it, and a "+" button after the last row to add another. The page starts with one empty row per axis, as before. Removing the only row clears it instead of deleting it.
3. Style rule, applied per property: the cutoffs the point is below are applied from the highest value down to the lowest, so the lowest wins; a property the lowest cutoff leaves off (color or shape not ticked) comes from the next cutoff up. Only cutoffs with a value and at least one of color / shape ticked take part. "Below" stays strictly lower; a point equal to the cutoff is not below it.
4. "Below both" (X / Y, default Y) still decides which axis wins when a point has a style from both axes (the losing axis first, the winning one overrides the properties it has ticked).
5. Every cutoff with a value draws its own dashed line (on every subplot in the subplot view) and, when it has a style, its own legend entry `<column> < <value>` under the "Cutoff" header. Clicking the entry hides the points that took that cutoff's style (the lowest cutoff they are below), and still waits for Apply like other legend clicks.
6. Choosing another X / Y column clears all values of that axis (the rows and their color / shape settings stay), because the values belong to one column's data; a non-numeric column disables the inputs, gears and "+" of its axis.
7. Cutoff edits (values, gears, "+", crosses) wait for Apply, as in 1.3 - 1.4.
8. Version 1.7 -> 2.0 (first number): removed arguments mean earlier commands that use them can no longer run. Tested with a stub of `plotly.offline` and a stub `Plotly.react` in headless Chromium (add / remove rows, two bands with colors and a shape, legend entries, hide a band, X / Y priority, column change, categorical column, `--yline` error, and regressions of the gradient, group subplots and categorical gear); real plotly.js rendering was not checked.

## 15. Update 2.1 — request, answers and decisions

### Request (verbatim)

> read the .md file as log and update the python script:
>
> * add args --xcutoffcol and --ycutoffcol. If they are declared, disabled setup cutoff on X and Y on the plot. They will set cutoff value for each subplot or when select specific member of --groupcol. Not appeared when on All tab.

### Clarification Q&A

| Question | Answer |
|----------|--------|
| Which views should draw the cutoff line read from the column? | `--groupcol` and `--subplotcol`: also when one `--subplotcol` value is selected; hidden on both (All) |
| If the cutoff column holds several different values inside one group, what is drawn? | One dashed line per distinct value |

### Decisions taken without a question (review these)

1. `--xcutoffcol` / `--ycutoffcol` (Plot_group, optional) each take exactly one **numeric** column; an unknown or non-numeric column stops the run with a message.
2. Declaring one of them disables only that axis' manual cutoff rows (value input, gear, cross, "+"); their label shows `(column <name>)`. Manual cutoffs of a disabled axis are ignored in the plot: no line, no recolor / reshape, no legend entry. The other axis keeps its manual rows. This is why the cutoff gears (color / shape) are also off for that axis: the column only draws lines.
3. Lines are dashed `#444` like the manual cutoffs, drawn only while the axis column is numeric (not on a categorical axis). X column value -> vertical line, Y column value -> horizontal line.
4. Where lines show: every panel of the group subplot view (even with `(All)` selected there), the merged plot when one `--groupcol` chip is selected, and the merged plot when one `--subplotcol` value is selected. The merged plot with `(All)` in both lists draws none. Values are taken from the rows of that panel (rows with an empty X / Y are not counted); empty cells are skipped.
5. `--subplotcol` selection still waits for Apply (as before), so its lines appear after Apply; the group chip and group subplot icon act at once, so do their lines.
6. `--cutoff` / `--cutoff-name` and `--yeqx` are unchanged. `--save-png` draws the start state (merged, no lines); `--save-separate` sets each `--subplotcol` value, so its PNGs carry the lines.
7. Version 2.0 -> 2.1 (second number): new optional arguments, but the plotted lines change when they are used; without them every earlier command gives the same plot (2.0a would also be defensible).
8. Tested with a stub of `plotly.offline` and a stub `Plotly.react` in headless Chromium (5-row sample: (All) merged 0 lines; one group 2; group subplots 7; one `--subplotcol` value merged 4; manual rows disabled; non-numeric column error). Real plotly.js rendering was not checked.

## 16. Update 2.1a (scatter) — request and decisions

### Request (verbatim)

> update for both script:
>
> * In plot options section, add option to choose how many subplots per row in subplot view

### Decisions taken without a question (review these)

1. Page option only (no command line argument): numeric field "Subplots per row" in the plot options, 1-50, blank = automatic fit (the previous behavior). It acts in the group subplot view and waits for Apply like the other options; decimals are rounded and the value is limited to the number of subplots.
2. A value larger than the window fits does not shrink the panels below 60 px: the plot becomes wider than the window and scrolls (set Width px to control it). The panel width is still capped at 640 px in automatic width.
3. The subplot view here is the group view (icon next to `(All)`); the `--subplotcol` list shows one plot at a time, so it is not affected.
4. Version 2.1 -> 2.1a (third character: no new argument, default behavior unchanged).
5. Tested with a stub of `plotly.offline` and a stub `Plotly.react` in headless Chromium (7 groups: auto 3 per row; 2 -> 4 rows; 4 -> 2 rows; blank -> auto). Real plotly.js rendering was not checked.

## UPDATE

### [1.0] - [23/10/2026 11:24]

**Version change:** Script created

**Update summary:** Matplotlib/seaborn script rewritten for plotly as a single script (103 lines of code). Interactive page with x/y/dot color/dot shape dropdowns, per-value gear panels and a right-hand subplot list. Default plotting args applied, matplotlib configs and replaced args removed.

**Details**

| Line of code | Reason for changing | Type of change | Changelogs |
|--------------|---------------------|----------------|------------|
| 1-18 | Version and instruction manual required by rules | Add | Version variable on first line; manual lists non-native libraries and launch examples. |
| 19-31 | New library set | Modify | Matplotlib, seaborn and numpy replaced by pandas and plotly; stdlib modules added for HTML writing. |
| 34-64 | Use argparse with default plotting args | Modify | Arguments grouped into IO_group, Plot_group, Config_group; xcol/ycol, color/shape args, matplotlib layout args removed; `--subplotcol` with `--subplot` alias, `--groupcol`, `--xline`, `--yline` added. |
| 65-98 | Read table and validate columns | Modify | Loads csv/tsv/xlsx with string column names; column arguments are validated with a list of valid names. |
| 99-142 | Data for the page | Add | Composite subplot/group labels, typed JSON column data, seeded jitter for categorical axes. |
| 143-156 | Initial page state and options | Add | Passes labels, lines, limits, legend position and first x/y dropdown choice to the page. |
| 157-370 | Replace matplotlib drawing with plotly | Add | Page with dropdowns, gear panels for per-value color/shape, right-hand subplot list, merged legend, cutoff / x / y / y=x lines, 10% axis padding, categorical axes with jitter, continuous color scale. |
| 371-378 | Produce offline HTML | Add | Fills the page with data, options and the plotly.js bundle in one pass. |
| 379-399 | Main workflow and output | Modify | Loads, renders, writes `<input>_scatter.html` to the output directory or a temp folder, opens the browser with `--show` (forced when no output). |
| 400-407 | Required structure | Modify | `main()` parses arguments and runs `scatter_plotly`. |

**Tokens consumed (estimated; exact counts are not available to Claude)**

| Part | Number of token |
|------|-----------------|
| Read skills, rules and original script | 15,000 |
| Analyse request and ask clarification | 4,500 |
| Write script (main + first split into components) | 11,000 |
| Merge to single script, line count, tests | 7,000 |
| Write log and export | 3,500 |
| TOTAL | 41,000 |

### [1.1] - [23/10/2026 11:47]

**Version change:** 1.0 -> 1.1

**Update summary:** Added the `--groupcol` value list on top (works like `--subplotcol`) and X / Y cutoff inputs next to dot shape with dashed lines, a gear for color / shape of points below each cutoff, and a "Below both" priority select. No command-line argument added or removed; `--groupcol`, `--xline`, `--yline` help texts and meaning extended.

**Details**

| Line of code | Reason for changing | Type of change | Changelogs |
|--------------|---------------------|----------------|------------|
| 1-22 | New version and manual | Modify | Version set to 1.1; manual describes the group list and the cutoff controls. |
| 37-67 | Argument meaning changed | Modify | Help texts of `--groupcol`, `--xline`, `--yline` describe the new behavior. |
| 126-148 | Group list needs its values | Modify | The `--groupcol` data block also carries the ordered unique values. |
| 163-453 | Page behavior | Modify | Page layout is a full-height column; group bar added under the controls; cutoff inputs, gears and priority select added; rows filtered by the chosen group; points below a cutoff recolored / reshaped; cutoff legend entries; dashed lines now follow the cutoff inputs; gear panel positioning shared. |

**Tokens consumed (estimated; exact counts are not available to Claude)**

| Part | Number of token |
|------|-----------------|
| Analyse update and ask clarification | 4,500 |
| Patch script (group list, cutoffs, priority) | 7,500 |
| Tests in headless browser | 4,500 |
| Log and export | 2,000 |
| TOTAL | 18,500 |

### [1.2] - [23/10/2026 11:58]

**Version change:** 1.1 -> 1.2

**Update summary:** Colorbar of a gradient dot color and the legend no longer overlap; legend entries can be clicked to hide / show a value and double-clicked to keep only one value.

**Details**

| Line of code | Reason for changing | Type of change | Changelogs |
|--------------|---------------------|----------------|------------|
| 1-23 | New version and manual | Modify | Version set to 1.2; manual describes the clickable legend and the colorbar placement. |
| 165-491 | Overlap fix | Modify | Colorbar moved to the upper right, legend moved below it when the color is a gradient. |
| 165-491 | Legend deselect | Add | Hidden-value sets for color, shape and cutoff entries; legend click / double-click handlers; hidden entries greyed; hidden values removed from the plot while axis ranges stay; sets cleared when the related column changes. |

**Tokens consumed (estimated; exact counts are not available to Claude)**

| Part | Number of token |
|------|-----------------|
| Analyse update | 2,500 |
| Patch script (legend click, colorbar placement) | 4,500 |
| Tests in headless browser | 3,500 |
| Log and export | 1,500 |
| TOTAL | 12,000 |

### [1.2a] - [23/10/2026 16:03]

**Version change:** 1.2 -> 1.2a

**Update summary:** New repeatable `--info` argument adds the values of the declared column(s) to the hover text of every dot.

**Details**

| Line of code | Reason for changing | Type of change | Changelogs |
|--------------|---------------------|----------------|------------|
| 1-25 | New version and manual | Modify | Version set to 1.2a; manual and launch examples mention `--info`. |
| 41-73 | New argument | Add | `--info` (append, repeatable) in Plot_group. |
| 155-172 | Pass columns to the page | Modify | `--info` columns are validated and sent to the page options. |
| 173-500 | Hover text | Modify | Hover lists X, Y, dot color, dot shape and the `--info` columns without repeats; empty values read NA. |

**Tokens consumed (estimated; exact counts are not available to Claude)**

| Part | Number of token |
|------|-----------------|
| Re-read versioning rule, analyse update | 2,000 |
| Patch script | 2,000 |
| Tests | 1,500 |
| Log and export | 1,500 |
| TOTAL | 7,000 |

### [1.3] - [28/10/2026 04:38]

**Version change:** 1.2b -> 1.3

**Update summary:** `--xcol/-x` and `--ycol/-y` set the starting X / Y columns; black frame around the plot; option icon for dot size and text size; "Hover info" tick list (`--info` = default ticks); "Apply" button holds back every change until pressed; `--url` / `--port` serve the page and print the URL with the port.

**Details**

| Line of code | Reason for changing | Type of change | Changelogs |
|--------------|---------------------|----------------|------------|
| 1-40 | New version and manual | Modify | Version set to 1.3; manual describes the new controls and arguments, launch examples added. |
| 56-84 | New arguments | Add / Modify | `--url`, `--port` (IO_group), `--xcol/-x`, `--ycol/-y` (Plot_group); short flags of `--xlabel` / `--ylabel` removed. |
| 140-150, 195-205 | Starting columns | Add / Modify | `pick_col` checks the single column; `build_config` uses it for the initial X / Y selection. |
| 215-560 (page) | Page behavior | Modify | Black frame; option icon and panel; Hover info tick list; pending / applied state with Apply button; legend click only marks entries until Apply; dot and text size used by the plot. |
| 570-640 | PNG export | Modify | Export script sets the applied state before drawing. |
| 660-700 | Serve the page | Add | `host_address` and `serve_page` start an HTTP server on the chosen or any free port and print the URL. |
| 700-725 | Main workflow | Modify | `--show` not forced with `--url`; `--port` without `--url` warns; server starts after saving. |

**Tokens consumed (estimated; exact counts are not available to Claude)**

| Part | Number of token |
|------|-----------------|
| Read skills, rules, log and script | 22,000 |
| Analyse request and ask clarification | 3,000 |
| Write script | 14,000 |
| Tests in headless browser (stubbed plotly.js) and line count | 8,000 |
| Log and export | 4,000 |
| TOTAL | 51,000 |

### [1.4] - [28/10/2026 04:45]

**Version change:** 1.3 -> 1.4 (the file found on disk was marked 1.3a)

**Update summary:** Group list, Dot color / Dot shape dropdowns and the per-value gears act at once while other changes wait for Apply; plot options gain width and height (Apply); Dot color gear sets low / high gradient colors for a numeric column.

**Details**

| Line of code | Reason for changing | Type of change | Changelogs |
|--------------|---------------------|----------------|------------|
| 1-45 | New version and manual | Modify | Version set to 1.4; manual lists the at-once controls, width / height and gradient colors. |
| 225-640 (page) | Apply scope | Modify | Group list and Dot color / Dot shape dropdowns redraw at once without applying other pending changes; per-value color / shape gears do the same. |
| 225-640 (page) | Plot size | Modify | Width and height inputs in the option panel, applied with Apply, blank = fit the window; plot area scrolls when larger than the window. |
| 225-640 (page) | Gradient colors | Add | Low / High color pickers with a preview bar in the Dot color gear for a gradient color; reset returns to Viridis. |

**Tokens consumed (estimated; exact counts are not available to Claude)**

| Part | Number of token |
|------|-----------------|
| Analyse update, clarification, compare with file on disk | 5,000 |
| Patch script | 5,000 |
| Tests in headless browser (stubbed plotly.js) and line count | 5,000 |
| Log and export | 2,500 |
| TOTAL | 17,500 |

### [1.5] - [29/10/2026 06:34]

**Version change:** 1.4 -> 1.5

**Update summary:** The Dot color gear of a gradient color gains a Threshold input and a Mid color picker; the gradient bends at the threshold (low -> mid -> high). Page only, no new command-line argument.

**Details**

| Line of code | Reason for changing | Type of change | Changelogs |
|--------------|---------------------|----------------|------------|
| 1-19 | New version and manual | Modify | Version set to 1.5; manual describes the threshold and the mid color. |
| 234-237 | Template docstring | Modify | Update 1.5 note recorded in `get_html_template`. |
| 311, 315 | Gradient state | Add / Modify | `newGrad()` holds low / high / mid colors, on flag and threshold; initial pending state uses it. |
| 357-361, 456 | Color scale | Add / Modify | `gradScale` builds the three-stop scale when the threshold lies inside the data range; the plot uses it instead of the fixed low / high or Viridis scale. |
| 534-564 | Dot color gear | Modify | Mid color picker, Threshold input and data-range note added; preview bar shows the bend; reset restores `newGrad()`; changes redraw at once. |
| 638-639 | Dropdown handler | Modify | Choosing another Dot color column clears the threshold; open gear panel is emptied when a dropdown changes. |

**Tokens consumed (estimated; exact counts are not available to Claude)**

| Part | Number of token |
|------|-----------------|
| Read skills, rules, log and script | 30,000 |
| Analyse request and ask clarification | 3,000 |
| Patch script | 5,000 |
| Tests in headless browser (stubbed plotly.js) and line count | 7,000 |
| Log and export | 4,000 |
| TOTAL | 49,000 |

### [1.6] - [29/10/2026 06:44]

**Version change:** 1.5 -> 1.6

**Update summary:** The Dot color gear of a gradient color gains a threshold (data value) input beside each of the Low / Mid / High colors; Low / High set the range of the color scale, Mid bends the gradient. Page only, no new command-line argument.

**Details**

| Line of code | Reason for changing | Type of change | Changelogs |
|--------------|---------------------|----------------|------------|
| 1-20 | New version and manual | Modify | Version set to 1.6; manual describes the Low / Mid / High thresholds. |
| 235-238 | Template docstring | Modify | Update 1.6 note recorded in `get_html_template`. |
| 316 | Gradient state | Modify | `newGrad()` also holds the low and high thresholds. |
| 362-365, 461, 466 | Color range | Add / Modify | `gradRange` gives the color range (thresholds or column min / max); the plot uses it for the color min / max and the mid stop position. |
| 549-570 | Dot color gear | Modify | Each color row gets a threshold input; preview bar follows the range and the bend; note explains blank / out-of-range input; changes redraw at once. |
| 646 | Dropdown handler | Modify | Choosing another Dot color column clears the three thresholds. |

**Tokens consumed (estimated; exact counts are not available to Claude)**

| Part | Number of token |
|------|-----------------|
| Analyse request | 2,000 |
| Patch script | 4,000 |
| Tests in headless browser (stubbed plotly.js) and line count | 5,000 |
| Log and export | 3,000 |
| TOTAL | 14,000 |

### [1.7] - [29/10/2026 07:03]

**Version change:** 1.6 -> 1.7

**Update summary:** `--groupcol` no longer colors the dots (black unless Dot color is chosen); an icon next to `(All)` on the group bar switches between one merged plot and one square subplot per group value in a wrapped grid; plot options gain "Share X range" / "Share Y range". No new command-line argument.

**Details**

| Line of code | Reason for changing | Type of change | Changelogs |
|--------------|---------------------|----------------|------------|
| 1-10, 96 | New version, manual and `--groupcol` help | Modify | Version set to 1.7; manual and help text describe black dots, the icon and the subplot grid. |
| 237-241 | Template docstring | Modify | Update 1.7 note recorded in `get_html_template`. |
| 286-287, 328 | Style and state | Add / Modify | Icon style; pending state gets `gmode`, `sharex`, `sharey`. |
| 351 | Group no longer colors | Delete | `colorSource` has no group fallback; no Dot color column = black dots. |
| 379-389 | Axis range | Modify | `axis` can take a reference row set for its range / categories (used by the share options). |
| 445-552 | Subplots | Add / Modify | `layoutSplit` places square panels in a wrapped grid with titles; `render` builds one panel per group value (own axes, traces, cutoff / y=x lines) or one merged panel. |
| 662-670 | Plot options | Add | "Share X range" and "Share Y range" checkboxes (Apply). |
| 729-743 | Group bar | Add / Modify | Merged / subplots icon after `(All)`, shown only while `(All)` is selected, redraws at once. |

**Tokens consumed (estimated; exact counts are not available to Claude)**

| Part | Number of token |
|------|-----------------|
| Analyse request and ask clarification | 4,000 |
| Patch script | 9,000 |
| Tests in headless browser (stubbed plotly.js) and line count | 9,000 |
| Log and export | 4,000 |
| TOTAL | 26,000 |

### [2.0] - [29/10/2026 07:52]

**Version change:** 1.7 -> 2.0

**Update summary:** The X / Y cutoffs on the page became lists: several cutoffs per axis, each with its own dashed line, color / shape gear and legend entry; a point below several cutoffs of one axis takes the style of the lowest one. `--xline` and `--yline` removed.

**Details**

| Line of code | Reason for changing | Type of change | Changelogs |
|--------------|---------------------|----------------|------------|
| 1-13 | New version and manual | Modify | Version set to 2.0; manual describes the cutoff rows, "+" / remove and the lowest-cutoff rule. |
| 106, 227 | Remove arguments | Delete | `--xline` and `--yline` removed from `import_args` and from the page options. |
| 236-239 | Template docstring | Modify | Update 2.0 note recorded in `get_html_template`. |
| 289, 314-315 | Cutoff section | Modify | Fixed X / Y cutoff inputs replaced by one container per axis; row style. |
| 330-333 | Cutoff state | Modify | Each axis holds a list of cutoff objects (`mkCut`, unique id, value, color / shape settings). |
| 413-426 | Point styling | Modify | `override` layers the cutoffs a point is below from highest to lowest; `hiddenRow` hides by the cutoff that styled the point. |
| 528-540 | Legend and lines | Modify | One legend entry and one dashed line per cutoff (per subplot in the subplot view). |
| 640-641, 701-723, 733 | Controls | Add / Modify | `cutGear` works on one cutoff; `buildCuts` draws rows with value, gear, remove cross and "+"; changing the X / Y column clears the values of that axis. |
| 739 | Old handlers | Delete | Handlers of the two fixed inputs and gears removed. |

**Tokens consumed (estimated; exact counts are not available to Claude)**

| Part | Number of token |
|------|-----------------|
| Analyse request and ask clarification | 4,000 |
| Patch script | 7,000 |
| Tests in headless browser (stubbed plotly.js) and line count | 8,000 |
| Log and export | 4,000 |
| TOTAL | 23,000 |

### [2.1] - [05/11/2026 00:00]

**Version change:** 2.0 -> 2.1

**Update summary:** New optional `--xcutoffcol` / `--ycutoffcol`: the cutoff values come from a column, the manual cutoff rows of that axis are disabled, and one dashed line per distinct value is drawn on each group subplot or when a `--groupcol` / `--subplotcol` value is selected (none on the merged (All) plot).

**Details**

| Line of code | Reason for changing | Type of change | Changelogs |
|--------------|---------------------|----------------|------------|
| 1-16, 48 | New version and manual | Modify | Version set to 2.1; manual describes the two arguments; launch example added. |
| 78, 101-105 | New arguments | Add | `--xcutoffcol`, `--ycutoffcol` in Plot_group. |
| 228-246 | Validate and pass columns | Modify | `build_config` checks one numeric column each and sends `xcutcol` / `ycutcol` to the page. |
| 254-257 | Template docstring | Modify | Update 2.1 note recorded in `get_html_template`. |
| 362, 438, 552, 563-564 | Manual cutoffs off | Modify | `cutList` returns no manual cutoffs for an axis with a cutoff column (styling, legend entries and lines). |
| 559, 565-571 | Column cutoff lines | Add | One dashed line per distinct column value on each group subplot, or on the merged plot when a group / subplot value is selected. |
| 700-740 (`buildCuts`) | Disabled controls | Modify | Rows, gear, cross and "+" disabled and label shows the column when a cutoff column is declared. |

**Tokens consumed (estimated; exact counts are not available to Claude)**

| Part | Number of token |
|------|-----------------|
| Read skills, rules, log and script | 32,000 |
| Analyse request and ask clarification | 3,000 |
| Patch script | 4,000 |
| Tests in headless browser (stubbed plotly.js) | 4,000 |
| Log and export | 3,000 |
| TOTAL | 46,000 |

### [2.1a] - [05/11/2026 00:00]

**Version change:** 2.1 -> 2.1a

**Update summary:** New plot option "Subplots per row" (blank = auto): sets the number of columns of the subplot grid in the group subplot view. No new command line argument.

**Details**

| Line of code | Reason for changing | Type of change | Changelogs |
|--------------|---------------------|----------------|------------|
| Version line and manual | New version | Modify | Version set to 2.1a; manual and update notes mention the option. |
| `S` (page state) | New state | Add | `perrow` (null = auto) added to the page state. |
| `optGear` | Option field | Add | Numeric field "Subplots per row" (1-50) in the plot options; waits for Apply. |
| `layoutSplit` | Grid layout | Modify | The number of columns is the chosen value (limited to the number of subplots) instead of the automatic fit. |

**Tokens consumed (estimated; exact counts are not available to Claude)**

| Part | Number of token |
|------|-----------------|
| Read scripts and layout code | 8,000 |
| Patch both scripts | 3,000 |
| Tests in headless browser (stubbed plotly.js) | 3,000 |
| Log and export | 2,000 |
| TOTAL | 16,000 |

### [2.2] - [19/11/2026 00:00]

**Version change:** 2.1a -> 2.2

**Update summary:** New checkbox "y=x line" in the plot options (option icon): when ticked and applied, a black y = x line is drawn on the plot (on every subplot in the group split view). `--yeqx` is kept and only sets the checkbox ticked when the page opens. No other part touched.

**Details**

| Line of code | Reason for changing | Type of change | Changelogs |
|--------------|---------------------|----------------|------------|
| 1, 20-21 | New version and manual | Modify | Version set to 2.2; manual describes the "y=x line" option and the new role of `--yeqx`. |
| 125 | Argument help | Modify | `--yeqx` help says it starts with the option ticked (behavior of the flag unchanged). |
| 257-258 | Template docstring | Modify | Update 2.2 note recorded in `get_html_template`. |
| 364 (`S`) | New state | Add | `yeqx` added to the page state, starting from `--yeqx`. |
| 584-586 (`render`) | Draw from the option | Modify | The y=x line is drawn when `S.yeqx` is on (instead of reading `--yeqx` directly) and is black instead of gray. |
| 710 (`optGear`) | Option control | Modify | "y=x line" checkbox added next to "Share X range" / "Share Y range"; it waits for Apply. |

## 17. Update 2.2 - request and decisions

### Request (verbatim)

> read the .md file and add those updates to .py file, do not try to change parts that not affect the update:
>
> * Add to option panel the choice to enable draw a black line of equation y=x. Name this option (y=x line)

No clarification needed; decisions taken (review these):

1. The option is a checkbox in the plot options panel, after "Share Y range", and waits for the Apply button like the other options there.
2. `--yeqx` is kept (not asked to remove): it now sets the checkbox ticked at start, so old commands still draw the line.
3. The line was gray before; it is now black as requested, so a command with `--yeqx` gives a black line instead of a gray one. Dash style and width are unchanged.
4. Still drawn only when X and Y are both numeric; with a categorical axis nothing is drawn (the checkbox stays ticked).
5. Version 2.1a -> 2.2 (second number): the plot gained an option and the line color changed (plot is an important part), output structure unchanged.
6. Tested: the page script passes a JavaScript syntax check and the Python side runs with a stub of `plotly.offline`; real plotly.js rendering and the checkbox click were not tested in a browser.

**Tokens consumed (estimated; exact counts are not available to Claude)**

| Part | Number of token |
|------|-----------------|
| Read skills, rules, log and script | 30,000 |
| Analyse request | 2,000 |
| Patch script | 2,000 |
| Tests (stubbed plotly, JS syntax check) | 3,000 |
| Log and export | 3,000 |
| TOTAL | 40,000 |

