--[[--------------------------------------------------------------------------
  nulabreport.lua — pandoc filter for the NU chemistry lab-report house style
  v1.0.0 (2026-09-02)

  Purpose: let you write ORDINARY markdown tables and get the house style for
  a data table — booktabs rules (\toprule/\midrule/\bottomrule, no vertical
  lines), bold header row, centred italic caption ABOVE the table — without a
  single line of LaTeX in your source.

      | Compound | MM, g/mol | m.p., °C |
      |:---------|----------:|---------:|
      | Water    | 18.02     | 0        |

      : Physical constants of the solvents used [@palleros2000]

  This is deliberately NOT what the Materials/Chemicals table uses. That one
  is built by \chemicals{...}/\begin{chemicalstable} directly in
  nulabreport.sty — a full ruled grid, caption below, matching the graded
  Word corpus exactly — and this filter never touches it; the two tables in
  a report answer different questions (a short reference lookup vs. a run of
  data) and were deliberately given different rules after a side-by-side
  comparison (LR1-2, 2026-09-08). The ruled-grid machinery (`labtabular`,
  `\LabCaptionBegin` used below the table) is untouched and still there for
  hand-written use if a future table needs it — nothing was deleted, this
  filter just no longer reaches for it by default.

  What it does, and why it does it this way:

  * pandoc's own LaTeX writer emits booktabs already, but the column
    specification it generates is internal to the writer, not held in the
    document tree — so there is no way to restyle the result from a filter
    without replacing the whole table. Hence this filter converts each Table
    into raw LaTeX for the `labtabularbt` environment defined in
    nulabreport.sty, which is the package's own booktabs longtable wrapper
    (measured column widths honoured, page-break head repeated, one
    \bottomrule at the very end regardless of how many pages the table runs
    across).

  * The CAPTION is baked directly INTO that raw block, as a real \caption{...}
    placed as the table's own first row, ahead of the header — not as a
    separate paragraph before it (tried first, abandoned; see the long
    comment on Table() below for why: nothing tied a standalone caption
    paragraph to the table that followed it, so a page break could land
    between them). Putting the caption inside means longtable's own
    page-break test — the one that already keeps a continuing table's header
    glued to its next row — treats caption+header+first row as one
    inseparable unit for free. citeproc has already resolved any [@citation]
    in the caption by the time this filter runs, since --citeproc is given
    before --lua-filter on the pdfmd/smoke-test command line (pandoc inserts
    citeproc into the filter chain at that position), so nothing is lost by
    rendering the caption to a string here rather than leaving it in the
    document tree.

  * Column widths come from the source table when it specifies them (a pandoc
    grid table does; a simple pipe table does not). Where they are absent the
    columns are shared out equally. Alignment maps onto the L/C/R column types
    from the package.

  Known limits: a citation inside a table CELL is rendered at filter time, so
  it only resolves if citeproc has already run (pdfmd orders it that way).
  Row spans are passed through as plain cells.
----------------------------------------------------------------------------]]

local COLTYPE = {
  AlignLeft    = 'L',
  AlignRight   = 'R',
  AlignCenter  = 'C',
  AlignDefault = 'L',
}

--- Render a list of blocks to a LaTeX string.
local function blocks_to_latex(blocks)
  if not blocks or #blocks == 0 then return '' end
  local doc = pandoc.Pandoc(blocks)
  local out = pandoc.write(doc, 'latex')
  -- collapse the paragraph breaks a multi-block cell would otherwise produce
  out = out:gsub('%s*\n%s*\n%s*', ' \\newline ')
  out = out:gsub('^%s+', ''):gsub('%s+$', '')
  return out
end

-- Natural-width column letters, for a table whose source gave no widths.
local NATURAL = {
  AlignLeft = 'l', AlignRight = 'r', AlignCenter = 'c', AlignDefault = 'l',
}

--- Build the column specification.
--  Returns the spec and the placement ("l" or "c").
--
--  A pandoc GRID table carries relative column widths, and those are honoured
--  as fractions of \LabTblW so the table fills the text block exactly as the
--  Word ones do. A plain PIPE table carries none — and stretching such a table
--  across the full width is what leaves a two-column table of short numbers
--  sprawling with half the row empty. So when no widths are given the columns
--  are sized to their contents instead (l/c/r) and the table is centred.
-- No vertical rules in a booktabs table, so the column spec carries no `|`
-- fencing (contrast the chemicalstable/labtabular `Q`-style specs, which
-- still do — they're a different, untouched code path; see §9/§10).
local function colspec(colspecs)
  local n = #colspecs
  local widths, total, given = {}, 0, 0
  for i, cs in ipairs(colspecs) do
    local w = cs[2]
    if type(w) == 'number' and w > 0 then
      widths[i] = w; total = total + w; given = given + 1
    end
  end

  if given == 0 then
    local spec = ''
    for _, cs in ipairs(colspecs) do
      spec = spec .. (NATURAL[cs[1]] or 'l')
    end
    return spec, 'c'
  end

  local spec = ''
  for i, cs in ipairs(colspecs) do
    local w = widths[i]
    if not w then
      local remaining = math.max(0.05, 1 - total)
      w = remaining / math.max(n - given, 1)
    end
    spec = spec .. string.format('%s{%.4f\\LabTblW}',
                                 COLTYPE[cs[1]] or 'L', w)
  end
  return spec, 'l'
end

--- One table row as LaTeX. No trailing rule — booktabs draws \toprule,
--  one \midrule after the header, and \bottomrule; nothing between rows.
local function render_row(row, bold)
  local cells = {}
  for _, cell in ipairs(row.cells) do
    local text = blocks_to_latex(cell.contents)
    if bold and text ~= '' then text = '\\textbf{' .. text .. '}' end
    if cell.col_span and cell.col_span > 1 then
      text = string.format('\\multicolumn{%d}{c}{%s}', cell.col_span, text)
    end
    cells[#cells + 1] = text
  end
  return table.concat(cells, ' & ') .. ' \\\\'
end

local function render_rows(rows, bold)
  local out = {}
  for _, row in ipairs(rows) do out[#out + 1] = render_row(row, bold) end
  return table.concat(out, '\n')
end

function Table(tbl)
  local ncols = #tbl.colspecs
  if ncols == 0 then return nil end

  local spec, placement = colspec(tbl.colspecs)
  local latex = {}
  latex[#latex + 1] = string.format('\\LabTblSetW{%d}', ncols)
  latex[#latex + 1] = string.format('\\begin{labtabularbt}[%s]{%s}', placement, spec)

  -- The caption is a real \caption{...} — the same \caption the figure
  -- macros use, governed by \captionsetup in nulabreport.sty — placed as
  -- the table's own first row (longtable requires the trailing \\) rather
  -- than as a separate paragraph before \begin{labtabularbt}. That was
  -- tried first and abandoned: nothing tied a preceding paragraph to the
  -- table that followed it, so a page that ran out of room right there
  -- could break between a caption and its table, or — patched with
  -- \needspace — push a table that fit fine to the next page anyway. Caption
  -- placed here is protected by longtable's OWN page-break test instead,
  -- the same one that already keeps a continuing table's header from
  -- separating from its next row (nulabreport.sty, labtabularbt, v1.7.2,
  -- 2026-09-08). blocks_to_latex runs the caption through pandoc's writer
  -- directly rather than leaving it in the document tree, but citeproc has
  -- already resolved any [@citation] by the time this filter runs (pandoc
  -- inserts --citeproc at its position on the command line, before
  -- --lua-filter here), so nothing is lost — the resolved citation markers
  -- are ordinary inlines by this point, same as any other formatting.
  local caption = tbl.caption and tbl.caption.long
  if caption and #caption > 0 then
    latex[#latex + 1] = '\\caption{' .. blocks_to_latex(caption) .. '}\\\\'
  end

  -- header rows repeat on a page break, exactly as the Word tables do
  local head = render_rows(tbl.head.rows, true)
  if head ~= '' then
    latex[#latex + 1] = '\\toprule'
    latex[#latex + 1] = head
    latex[#latex + 1] = '\\midrule'
    latex[#latex + 1] = '\\endfirsthead'
    latex[#latex + 1] = '\\toprule'
    latex[#latex + 1] = head
    latex[#latex + 1] = '\\midrule'
    latex[#latex + 1] = '\\endhead'
  end

  for _, body in ipairs(tbl.bodies) do
    local rows = render_rows(body.body, false)
    if rows ~= '' then latex[#latex + 1] = rows end
  end
  local foot = render_rows(tbl.foot.rows, false)
  if foot ~= '' then latex[#latex + 1] = foot end

  latex[#latex + 1] = '\\end{labtabularbt}'

  return { pandoc.RawBlock('latex', table.concat(latex, '\n')) }
end
