# 2D_scatter_plotly.py

Interactive 2D scatter plot builder. It reads a CSV, TSV or XLSX table and writes **one self-contained HTML page** (plotly.js is embedded, so the page works offline). Columns, colors, shapes, groups and cutoffs are all adjusted on the page itself.

Current version: **2.2**

## Features

- **X / Y dropdowns** offer every column of the table. Initial values can be set with `-x` / `-y`.
- **Dot color and dot shape dropdowns** with a gear icon per column to change the color or shape of each value. A numeric color column with many values becomes a gradient (Viridis by default) with adjustable low, mid and high colors and thresholds.
- **Subplot list** (`--subplotcol`): unique values are listed on the right. Click one to show its plot; `(All)` shows every row.
- **Group list** (`--groupcol`): unique values are listed under the controls. An icon next to `(All)` switches between one merged plot and one square subplot per group, arranged in a grid.
- **X / Y cutoffs**: dashed reference lines with a gear to recolor or reshape points below the cutoff. Several cutoffs per axis are allowed. `--xcutoffcol` / `--ycutoffcol` take cutoff values from a column instead.
- **Hover info**: extra columns can be added to the hover text, either with `--info` or ticked on the page.
- **Clickable legend**: click an entry to hide or show it, double-click to keep only that entry.
- **Plot options** (three-bar icon): dot size, text size, plot width and height, subplots per row, shared X / Y range, and a black `y = x` line.
- **Apply button**: most changes wait until Apply is pressed, so large plots stay responsive. Dot color, dot shape, group list and their gears act immediately.
- **Black frame** around the plot area.
- **PNG export** (optional) of the plot, and of each subplot separately.
- **Server mode** (`--url`) to serve the page over HTTP from a remote machine.

## Requirements

Python 3.10 or newer (the script uses `match` statements).

| Package | Needed for |
|---------|------------|
| `pandas` | Reading the data (always) |
| `plotly` | Supplies the plotly.js bundle embedded in the page (always) |
| `openpyxl` | Reading `.xlsx` input only |
| `playwright` | `--save-png` only |

Install the core packages:

```bash
pip install pandas plotly openpyxl
```

For PNG export:

```bash
pip install playwright
playwright install chromium
```

## Usage

```bash
# Basic: write data.csv's plot to out_dir
python 2D_scatter_plotly.py -i data.csv -o out_dir

# Tab-separated input, one subplot per Group value, open in browser
python 2D_scatter_plotly.py -i data.tsv --subplotcol Group --title "My plot" --show

# Preselect X and Y, add hover info
python 2D_scatter_plotly.py -i data.csv -x Sample -y Value --info Sample --info Batch -o out_dir

# Excel input with groups, a cutoff line and the y = x line
python 2D_scatter_plotly.py -i data.xlsx --sheet Sheet1 --groupcol Class --cutoff 0.5 --yeqx -o out_dir --show

# Cutoff values read from columns
python 2D_scatter_plotly.py -i data.csv --groupcol Class --xcutoffcol X_cut --ycutoffcol Y_cut -o out_dir

# Save a PNG of the start state (needs playwright)
python 2D_scatter_plotly.py -i data.csv -o out_dir --save-png

# Save a PNG of the whole plot and one PNG per subplot value
python 2D_scatter_plotly.py -i data.csv --subplotcol Group -o out_dir --save-png --save-separate

# Serve the page on a server, on any free port or a fixed one
python 2D_scatter_plotly.py -i data.csv -o out_dir --url
python 2D_scatter_plotly.py -i data.csv -o out_dir --url --port 8050
```

Stop the server with `Ctrl+C`.

## Output

- `<output>/<input name>_scatter.html`: the interactive page.
- With `--save-png`: `<input name>_scatter.png` in the output directory.
- With `--save-png --save-separate`: `<subplot value>_<input name>_scatter.png` for each subplot value. Characters not allowed in file names are replaced by `_`.

If `--output` is not given, the page is written to a temporary folder and opened in the browser (`--show` is turned on automatically). With `--url` and no `--output`, the browser is not opened.

## Arguments

### IO_group

| Argument | Required | Default | Description |
|----------|----------|---------|-------------|
| `-i`, `--input` | yes | | Input file: csv, tsv or xlsx |
| `-o`, `--output` | no | None | Output directory |
| `--sheet` | no | `Sheet1` | Sheet to read from an xlsx file |
| `--save-png` | no | off | Save the start-state plot as PNG (needs `--output` and playwright) |
| `--save-separate` | no | off | Also save one PNG per `--subplotcol` value (needs `--save-png`, `--output` and `--subplotcol`) |
| `--url` | no | off | Serve the page over HTTP and print its address |
| `--port` | no | any free port | Port for `--url` (ignored without `--url`) |

### Plot_group

| Argument | Default | Description |
|----------|---------|-------------|
| `-x`, `--xcol` | first column | Column selected in the X dropdown on open |
| `-y`, `--ycol` | first numeric column other than the first | Column selected in the Y dropdown on open |
| `--xcutoffcol` | none | Numeric column with the X cutoff value of each row. Disables the manual X cutoff rows |
| `--ycutoffcol` | none | Same as `--xcutoffcol`, for the Y axis |
| `--groupcol` | none | Column(s) to group by, comma separated. Values are listed on top. Groups do not color the dots |
| `--subplotcol`, `--subplot` | none | Column(s) whose unique values are listed on the right, comma separated |
| `--title` | none | Plot title |
| `--xlabel` | selected X column | Fixed X-axis label |
| `--ylabel` | selected Y column | Fixed Y-axis label |
| `--info` | none | Column ticked by default in the Hover info list. Repeat for several columns |
| `--show` | off | Open the page in the default browser |

Several columns in `--groupcol` or `--subplotcol` (for example `A,B`) form composite values such as `A | B`.

### Config_group

| Argument | Default | Description |
|----------|---------|-------------|
| `--xlim` | 10% above the highest X value | Maximum X value (numeric X only) |
| `--ylim` | 10% above the highest Y value | Maximum Y value (numeric Y only) |
| `--cutoff` | none | Horizontal cutoff line in red (numeric Y only). Initial value of the Y cutoff row |
| `--cutoff-name` | `∆Signal threshold` | Label of the cutoff line |
| `--yeqx` | off | Start with the `y = x line` option ticked |
| `--legend` | `right` | Legend position: `right` or `bottom` |

## Version history

| Version | Change |
|---------|--------|
| 1.0 | Script created: matplotlib/seaborn replaced by plotly. Interactive page with X / Y / dot color / dot shape dropdowns, per-value gears and subplot list |
| 1.1 | `--groupcol` list on top. X / Y cutoff rows with dashed lines and per-cutoff styling. "Below both" priority select |
| 1.2 | Clickable legend. Fixed overlap between the gradient colorbar and the legend |
| 1.2a | `--info` argument for hover text |
| 1.2b | `--save-png` and `--save-separate` |
| 1.3 | `-x` / `--xcol` and `-y` / `--ycol`. Black plot frame. Plot options for dot size and text size. Hover info list. Apply button. `--url` and `--port` |
| 1.4 | Group list, dot color and dot shape act immediately. Plot width and height options. Custom low and high gradient colors |
| 1.5 | Gradient threshold with a mid color |
| 1.6 | Low, mid and high thresholds for the gradient |
| 1.7 | Group split view: one subplot per group. Shared X / Y range options |
| 2.0 | Several cutoffs per axis. `--xline` and `--yline` removed |
| 2.1 | `--xcutoffcol` and `--ycutoffcol` |
| 2.1a | "Subplots per row" plot option |
| 2.2 | "y = x line" checkbox in the plot options. `--yeqx` now sets it ticked on open; the line is black |

## Notes

- Categorical X or Y columns are placed at category positions with a small random jitter (fixed seed, so the result is repeatable).
- A numeric color column with more than 12 unique values is shown as a continuous gradient. Otherwise each value gets its own color.
- The `y = x` line is drawn only when both X and Y are numeric.
- The cutoff lines drawn from `--xcutoffcol` / `--ycutoffcol` appear on each group subplot, and on the merged plot only when a group or subplot value is selected.
- When `--save-png` is used, the script waits for the page to render before saving. If Chromium is missing, the script prints the install command and keeps the HTML page.