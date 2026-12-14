--[[--------------------------------------------------------------------------
  nulabreport.lua — pandoc filter for the NU chemistry lab-report house style
  No version of its own: the package's one version lives in nulabreport.sty's
  \ProvidesPackage line (dropped from this header in v1.23.0 -- it had drifted
  to a stale "v1.0.0" once, and nothing but the .sty ever read it). A change
  here bumps that version, at patch level; see CHANGELOG.md.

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
  nulabreport.sty — a full ruled grid, caption below, matching the reference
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
  ----------------------------------------------------------------------------

  ADDENDUM, 2026-09-13: `tablestyle: grid` in a document's (or course's
  metadata.yaml) YAML front matter switches every ordinary markdown table in
  THIS build back to the pre-v1.7.0 convention this comment describes as
  superseded -- a full ruled grid (like the Chemicals table) with the caption
  BELOW, centred, not indented, instead of booktabs with the caption above.
  Default is unchanged (booktabs); this is genchem's own house style, not a
  reversal of the v1.7.0 decision for orgchem -- that comparison (a dense
  numeric table read as closer to illegible fully gridded) was made against
  orgchem's own corpus and still holds there. Genchem's reference corpus was
  never compared the same way because it was never typeset through this
  package before now: every genchem report on file was produced in Word,
  where a plain "Insert Table" is a full grid, and that is the house style
  genchem's own reports are expected to match, not orgchem's. Read via Meta()
  below rather than a LaTeX-side switch because this filter runs at the
  pandoc-AST stage, before the LaTeX side (`\usepackage[genchem]`) ever sees
  the document -- the two are separate pipeline stages and each needs its own
  configuration; see metadata.yaml for the key.
]]

local COLTYPE = {
  AlignLeft    = 'L',
  AlignRight   = 'R',
  AlignCenter  = 'C',
  AlignDefault = 'L',
}
-- Grid tables (genchem's `tablestyle: grid`) default an unmarked column
-- (AlignDefault -- what every column is unless the markdown source used
-- explicit `:---`/`---:`/`:---:` syntax, which none of this package's own
-- tables do) to CENTRED content, not left-ragged. Added 2026-09-13, reported
-- by the author: a full-width grid column is often much wider than its own content
-- (five reagent-volume columns sharing a page, say), and left-ragged text
-- inside a wide ruled cell reads as "not centred" even though the table
-- ITSELF already spans the full text width -- this is a per-cell content
-- alignment fix, not a table-block position fix. Genuine Word "Insert Table"
-- output centres this kind of short numeric/label content by default, which
-- is the house style genchem is meant to match; orgchem's booktabs path
-- (dense data tables, a deliberate v1.7.0 decision) is untouched -- it still
-- uses the plain COLTYPE map above via colspec(colspecs) with no `grid` arg.
local COLTYPE_GRID = {
  AlignLeft    = 'L',
  AlignRight   = 'R',
  AlignCenter  = 'C',
  AlignDefault = 'C',
}

-- Booktabs tables with at most this many body rows never break across a
-- page (see table_booktabs). Default 10; `tablekeep: N` in metadata.yaml sets
-- it for the document (0 = never forced whole), and a table's own caption
-- attributes override it for that table: `{.keep}` (always whole),
-- `{.nokeep}` (may break), `{keep=N}` (threshold N). Booktabs tables only: a
-- grid table (`tablestyle: grid`) always breaks wherever it falls, because
-- longtable allows a break after every `\hline` row and `\\*` cannot stop it.
local KEEP_WHOLE_ROWS = 10

-- What a table that may wait beside a side figure starts with (Table() and
-- DeferBarriers(), v1.32.0).
local DEFER_OPEN = '\\LabDefer{'
-- A grid table's first piece (header and first row) by the table's LaTeX, for
-- \LabTableNeed before headings directly above it (DeferBarriers, v1.32.0).
local PROBE_FOR = {}
local WIDE_FOR = {}          -- RawBlock text of a `{.wide}` table in multicols -> its code and reopening text

-- 'booktabs' (default, orgchem's house style) or 'grid' (genchem's), read
-- from the document/course metadata.yaml's `tablestyle` key.
--
-- Meta() and Table() are declared as TWO SEPARATE filter passes at the
-- bottom of this file (`return {{Meta=...}, {Table=...}}`), not as two
-- functions of one filter. Verified empirically, 2026-09-13: a single filter
-- defining both `Meta` and `Table` globally still calls Table() on every
-- table in the document BEFORE it calls Meta() — despite `meta` being the
-- Pandoc document's first field — so `table_style` was read as its stale
-- default on every table, every time, and genchem's `tablestyle: grid` had
-- no effect until this was split into a real two-pass sequence: pandoc runs
-- a list of filters as complete, independent passes in order, so pass 1
-- (Meta only) is guaranteed to finish — and `table_style` to already hold
-- the document's real value — before pass 2 (Table only) sees a single
-- table. This is pandoc's own documented fix for exactly this ordering
-- problem, not a workaround invented here.
local table_style = 'booktabs'
-- A slide deck of the kit mode nulabreport:pres (v1.33.0): its metadata sets `nulab-slides: true`, and a Beamer
-- build then takes the slide path below (SlideSource, table_slide). Every other build leaves it false.
local SLIDES = false
local function readMeta(meta)
  if meta['nulab-slides'] and pandoc.utils.stringify(meta['nulab-slides']) == 'true' then SLIDES = true end
  if SLIDES and FORMAT == 'beamer' then
    -- pdfmd has already read the kit's logo key. Suppress Beamer's second logo.
    meta.logo = nil
  end
  if meta.tablestyle then
    table_style = pandoc.utils.stringify(meta.tablestyle)
  end
  if meta.tablekeep then
    local n = tonumber(pandoc.utils.stringify(meta.tablekeep))
    if n then KEEP_WHOLE_ROWS = n end
  end
  -- PDF metadata from a folder is visible here even though pdfmd's latex-keys
  -- map only the document's own front matter. Append to the generated preamble.
  if meta['nulab-phys'] and FORMAT:match('latex') and meta.look then
    local look = pandoc.utils.stringify(meta.look)
    if look ~= 'latex' and look ~= 'word' then
      error('PHYS161 look must be latex or word')
    end
    local headers = meta['header-includes']
    if not headers then headers = pandoc.MetaList{}
    elseif pandoc.utils.type(headers) ~= 'List' then headers = pandoc.MetaList{headers} end
    headers:insert(pandoc.MetaBlocks{
      pandoc.RawBlock('latex', '\\renewcommand{\\LabPhysLook}{' .. look .. '}')
    })
    meta['header-includes'] = headers
  end
  -- A partial build (`pdfmd report#results`, a part's path: pdfmd sets
  -- `pdfmd-partial`) is for reading one section, so the cover -- the form
  -- block, the title page or the prelab title block -- is dropped (v1.27.6).
  -- Pandoc calls \maketitle only when the document has a title, and the style
  -- uses \@title nowhere but inside those blocks, so the title is taken out
  -- (kept as `title-meta` for the PDF properties). The author, date and
  -- experiment keys stay for the running header. `partial-title: true` in the
  -- front matter keeps the cover. (A \renewcommand{\maketitle} in
  -- header-includes would not do: the -H files pdfmd passes replace them.)
  local function flag(value)
    return value ~= nil and pandoc.utils.stringify(value) == 'true'
  end
  if flag(meta['pdfmd-partial']) and not flag(meta['partial-title']) and meta.title then
    if not meta['title-meta'] then
      meta['title-meta'] = pandoc.MetaString(pandoc.utils.stringify(meta.title))
    end
    meta.title = nil
  end
  return meta
end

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

-- The pre-citeproc filter stages a raw TeX block as raw segments and
-- citeable inlines. Reassemble it before the report's layout passes.
local function restore_cited_tex(div)
  if not div.classes:includes('nulab-tex-with-citations') or #div.content ~= 1
      or div.content[1].t ~= 'Plain' then return end
  local inlines = div.content[1].content
  if #inlines == 0 or inlines[1].t ~= 'RawInline' then return end
  local out = {}
  for _, inline in ipairs(inlines) do
    if inline.t == 'RawInline' then
      out[#out + 1] = inline.text
    elseif inline.t == 'Space' then
      out[#out + 1] = ' '
    else
      out[#out + 1] = blocks_to_latex({pandoc.Plain({inline})})
    end
  end
  return pandoc.RawBlock(inlines[1].format, table.concat(out))
end

-- Natural-width column letters, for a table whose source gave no widths.
local NATURAL = {
  AlignLeft = 'l', AlignRight = 'r', AlignCenter = 'c', AlignDefault = 'l',
}
-- Grid-table counterpart, same reasoning as COLTYPE_GRID above.
local NATURAL_GRID = {
  AlignLeft = 'l', AlignRight = 'r', AlignCenter = 'c', AlignDefault = 'c',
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
-- fencing by default (contrast the chemicalstable/labtabular `Q`-style specs,
-- which still do). Pass grid=true (genchem's `tablestyle: grid`) to fence
-- every column with `|`, for the same L/C/R column types, unchanged widths —
-- a grid table and a booktabs table built from the same source data occupy
-- exactly the same column widths, only the rules between them differ.
local function colspec(colspecs, grid)
  local n = #colspecs
  local widths, total, given = {}, 0, 0
  for i, cs in ipairs(colspecs) do
    local w = cs[2]
    if type(w) == 'number' and w > 0 then
      widths[i] = w; total = total + w; given = given + 1
    end
  end
  -- Pandoc measures a grid table's widths against the 72-column `--columns` default, so a short table
  -- (`+-------+-------+`) arrives as two 0.1111 columns that sum to far less than 1. When every column has
  -- a width, keep their proportions and scale them to the whole available width (\LabTblW). With only some
  -- columns given, the rest are sized from what is left (below), so those are used as they are.
  if given == n and total > 0 then
    for i = 1, n do widths[i] = widths[i] / total end
    total = 1
  end
  local pipe = grid and '|' or ''
  local natural_map = grid and NATURAL_GRID or NATURAL
  local coltype_map = grid and COLTYPE_GRID or COLTYPE

  if given == 0 then
    local spec = pipe
    for _, cs in ipairs(colspecs) do
      spec = spec .. (natural_map[cs[1]] or (grid and 'c' or 'l')) .. pipe
    end
    return spec, 'c'
  end

  local spec = pipe
  for i, cs in ipairs(colspecs) do
    local w = widths[i]
    if not w then
      local remaining = math.max(0.05, 1 - total)
      w = remaining / math.max(n - given, 1)
    end
    spec = spec .. string.format('%s{%.4f\\LabTblW}',
                                 coltype_map[cs[1]] or (grid and 'C' or 'L'), w) .. pipe
  end
  return spec, 'l'
end

local ROW_ALIGN = {l = '\\raggedright', c = '\\centering', r = '\\raggedleft'}

--- The AST lists only uncovered cells. Leave empty alignment slots for
--  continuations, with a blank multicolumn when several slots share a cell.
local function render_row(row, bold, grid, fixed, spans, colspecs)
  local cells, rules = {}, {}
  local col, index, rule_start = 1, 1, 1
  local joined = false
  while index <= #row.cells or spans[col] do
    local span = spans[col]
    local cols, rows, text, alignment
    if span then
      cols, rows, text = span.cols, span.rows, ''
    else
      local cell = row.cells[index]
      index = index + 1
      cols, rows = cell.col_span or 1, cell.row_span or 1
      text = blocks_to_latex(cell.contents)
      local width
      if rows > 1 then
        local natural = grid and NATURAL_GRID or NATURAL
        local column = natural[colspecs[col][1]]
        local letter = cell.alignment ~= 'AlignDefault' and natural[cell.alignment] or nil
        -- pdfmd can encode a natural-width cell's local alignment as raw
        -- \multicolumn{1}; it must stay outside \multirow's text box.
        local override, inner = text:match('^\\multicolumn{1}{([lcr])}{(.*)}$')
        if override then letter, text = override, inner end
        letter = letter or column
        if fixed and cols == 1 then
          -- multirow resets the column's paragraph settings inside its box.
          width = '='
        else
          if cols > 1 or letter ~= column then alignment = letter end
          width = '*'
        end
        if bold and text ~= '' then text = '\\textbf{' .. text .. '}' end
        if width == '=' then text = ROW_ALIGN[letter] .. ' ' .. text end
        text = string.format('\\multirow{%d}{%s}{%s}', rows, width, text)
      else
        if cols > 1 then alignment = NATURAL_GRID[cell.alignment] or 'c' end
        if bold and text ~= '' then text = '\\textbf{' .. text .. '}' end
      end
    end
    if cols > 1 or alignment then
      local spec = alignment or 'c'
      if grid then spec = (col == 1 and '|' or '') .. spec .. '|' end
      text = string.format('\\multicolumn{%d}{%s}{%s}', cols, spec, text)
    end
    if rows > 1 then
      spans[col] = {cols = cols, rows = rows - 1}
      joined = true
      if grid and rule_start < col then
        rules[#rules + 1] = string.format('\\cline{%d-%d}', rule_start, col - 1)
      end
      rule_start = col + cols
    else
      spans[col] = nil
    end
    cells[#cells + 1] = text
    col = col + cols
  end
  local line = table.concat(cells, ' & ') .. (joined and ' \\\\*' or ' \\\\')
  if grid then
    if not joined then
      line = line .. ' \\hline'
    else
      -- Draw the rule only in columns outside continuing row spans.
      if rule_start < col then
        rules[#rules + 1] = string.format('\\cline{%d-%d}', rule_start, col - 1)
      end
      if #rules > 0 then line = line .. ' ' .. table.concat(rules) end
    end
  end
  return line, joined
end

local function render_head(tbl, grid, fixed)
  local spans, out = {}, {}
  for _, row in ipairs(tbl.head.rows) do out[#out + 1] = render_row(row, true, grid, fixed, spans, tbl.colspecs) end
  return table.concat(out, '\n')
end

local function render_body(tbl, grid, fixed)
  local out, first_chunk, ends_group = {}, 1, {}
  local function append(rows, bold, spans)
    for _, row in ipairs(rows) do
      local line, joined = render_row(row, bold, grid, fixed, spans, tbl.colspecs)
      out[#out + 1] = line
      ends_group[#out] = not joined
      if joined and #out == first_chunk then first_chunk = first_chunk + 1 end
    end
  end
  for _, body in ipairs(tbl.bodies) do
    local spans = {}
    append(body.head, true, spans)
    append(body.body, false, spans)
  end
  append(tbl.foot.rows, false, {})
  return out, first_chunk, ends_group
end

--- The booktabs path (orgchem/qca/biochem default): caption ABOVE as the
--  table's own first row (see the long comment this replaced, kept verbatim
--  below it isn't lost) — \toprule/\midrule/\bottomrule, no vertical rules.
local function table_booktabs(tbl, ncols, caption_latex, keep_rows)
  local spec, placement = colspec(tbl.colspecs)
  local latex = {}
  -- \tabcolsep is 6pt (LaTeX's plain default) at this point -- labtabularbt
  -- only sets it to 5pt once its OWN \begingroup opens, a line below. Setting
  -- it here FIRST, not after, matters: \LabTblSetW reads \tabcolsep's
  -- CURRENT value to size \LabTblW, so computing it against the wrong
  -- (6pt) value left every fixed-width column undersized by 2*ncols*1pt,
  -- and the table short of the text's full width by that much -- confirmed
  -- by measuring an actual render (a claimed-full-width Table 1 fell 48pt
  -- short of \textwidth, exactly 2*8*(6pt-3pt) for the grid path's 3pt,
  -- caught 2026-09-13 by the author noticing the table wasn't actually flush right).
  latex[#latex + 1] = '\\tabcolsep=5pt\\relax'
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
  -- 2026-09-08).
  if caption_latex then
    latex[#latex + 1] = '\\caption{' .. caption_latex .. '}\\\\'
  end

  -- header rows repeat on a page break, exactly as the Word tables do
  local head = render_head(tbl, false, placement == 'l')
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

  -- A short table is kept whole (v1.18.0): every body row but the last ends
  -- `\\*`, longtable's no-page-break row end, so a table of up to
  -- KEEP_WHOLE_ROWS rows moves to the next page as one piece instead of
  -- splitting. Found on LR2 (2026-09-24): a 4-row data table broke 3 / 1,
  -- its last row alone under a repeated header on the next page. Longer
  -- tables still break normally -- a `\\*` run longer than a page would be
  -- forced through as an overfull page instead.
  local body_rows = render_body(tbl, false, placement == 'l')
  if #body_rows <= keep_rows then
    for i = 1, #body_rows - 1 do
      body_rows[i] = body_rows[i]:gsub('\\\\$', '\\\\*')
    end
  end
  if #body_rows > 0 then latex[#latex + 1] = table.concat(body_rows, '\n') end

  latex[#latex + 1] = '\\end{labtabularbt}'
  return latex
end

--- The grid path (genchem's `tablestyle: grid`): a full Word-style ruled
--  grid via the pre-v1.7.0 `labtabular` environment, caption BELOW, centred,
--  not indented — the same \captionof{table}{...} mechanism `labtable`
--  already uses for the hand-written Chemicals table, just driven from a
--  Lua-rendered string instead of a macro argument. `labtabular` already
--  opens with `\hline` and already does its own `\addtocounter{table}{-1}`
--  on close (see nulabreport.sty), so the counter is exactly right by the
--  time \captionof steps it here — no correction needed on this side.
-- A grid row whose rule the page may not break at: ` \\ \hline` becomes
-- ` \\* \LabHlineNobreak` (nulabreport.sty: longtable's \hline is itself a
-- page-break point, so `\\*` alone cannot hold grid rows together).
local function nobreak_row(line, variant)
  return (line:gsub(' \\\\ \\hline$', ' \\\\* \\LabHlineNobreak' .. (variant or '')))
end

local function table_grid(tbl, ncols, caption_latex, keep)
  local spec, placement = colspec(tbl.colspecs, true)
  local latex = {}
  -- See the identical comment in table_booktabs() above -- same bug, same
  -- fix, matching labtabular's OWN 3pt rather than labtabularbt's 5pt.
  latex[#latex + 1] = '\\tabcolsep=\\LabGridColsep\\relax'   -- 3pt, or what the course sets (biochem: 6pt)
  latex[#latex + 1] = string.format('\\LabTblSetW{%d}', ncols)
  latex[#latex + 1] = string.format('\\begin{labtabular}[%s]{%s}', placement, spec)

  -- The header repeats on every page the table runs onto, with its own top
  -- rule (v1.31.39). The first head's top rule is the `\hline` that
  -- labtabular writes right after \begin{longtable}, so it belongs to the
  -- first page only; the repeated head needs one of its own, as the
  -- Chemicals table's `\hline \LabChemHeader \endhead` and the booktabs
  -- path's `\toprule` have. Without it, a grid table split across pages
  -- went on with no rule above its header (CHEM341L Lab 5, Tables 1 and 2).
  --
  -- Where the page may break (v1.32.0, CHEM341L Lab 5's Table 1 left its
  -- last row alone on page 2): never before the last body row, so the last
  -- page of a split table has at least two rows; and not after the first
  -- one either, so the first page has two (\LabHlineNobreakFirst), EXCEPT
  -- right after a heading. longtable keeps a table's header with its first
  -- unbreakable piece and, when that does not fit, breaks before the table:
  -- with rows 1 and 2 tied, Lab 5's "3.1 Observations" heading was left
  -- alone at the bottom of page 2 (nulabreport.sty, \LabHlineNobreakFirst).
  -- The header itself needs nothing: longtable keeps it with the first row.
  -- `keep` is the table's own attribute, nil without one: `{.nokeep}` (0)
  -- breaks anywhere, as before; `{.keep}`, or `{keep=N}` with at most N
  -- rows, keeps it whole. The document's `tablekeep` stays a booktabs setting.
  local body_rows, first_chunk = render_body(tbl, true, placement == 'l')
  local n = #body_rows
  -- The rows longtable has to start with, before their endings change.
  local whole = keep ~= 0 and ((keep and n <= keep) or n == 2)
  local probe_rows = table.concat(body_rows, '\n', 1, whole and n or math.min(first_chunk, n))
  if keep ~= 0 then
    if keep and n <= keep then
      for i = 1, n - 1 do body_rows[i] = nobreak_row(body_rows[i]) end
    elseif n >= 2 then
      body_rows[n - 1] = nobreak_row(body_rows[n - 1])
      if n >= 3 then body_rows[1] = nobreak_row(body_rows[1], 'First') end
    end
  end

  local head = render_head(tbl, true, placement == 'l')
  -- What longtable must fit below a heading before it starts the table: the
  -- header and the first body row or group joined by row spans,
  -- or every row of a table kept whole.
  local probe = string.format('{%d}{%s}{%s}{%s}', ncols, spec, head, probe_rows)
  if head ~= '' then
    latex[#latex + 1] = head
    latex[#latex + 1] = '\\endfirsthead'
    latex[#latex + 1] = '\\hline'
    latex[#latex + 1] = head
    latex[#latex + 1] = '\\endhead'
  end
  if n > 0 then latex[#latex + 1] = table.concat(body_rows, '\n') end

  latex[#latex + 1] = '\\end{labtabular}'
  if caption_latex then
    -- \LabCaptionOf, not a bare \captionof — see its definition in
    -- nulabreport.sty for why: \captionof used right after \end{labtabular}
    -- with no enclosing \begin/\end environment (a bare \begingroup doesn't
    -- count) silently strips the indentation of every paragraph from here
    -- to the next heading, not just the next one.
    latex[#latex + 1] = '\\LabCaptionOf{table}{' .. caption_latex .. '}'
  end
  -- `labtable` (the hand-written equivalent of this environment) closes with
  -- exactly this `\par\vspace{0.3\baselineskip}` after its own \captionof —
  -- omitting it here (BUG, caught by the author, 2026-09-13) left \captionof's
  -- paragraph open, which silently ate the indent of whatever came next: not
  -- just the very next paragraph, but the first REAL paragraph after that,
  -- even across an intervening \subsubsection heading (the heading itself
  -- doesn't consume the dangling state the way a genuine new paragraph
  -- would). Two genchem tables in a row without this looked like an
  -- unrelated heading-indentation bug at first glance.
  latex[#latex + 1] = '\\par\\vspace{\\LabTableSkip}'
  return latex, probe
end

--- Inside multicols, use one measured tabular with possible cuts between
--  body row groups. The style uses the cuts only if it needs to split.
local function table_flat(tbl, ncols, caption_latex, keep)
  local grid = table_style == 'grid'
  local spec, placement = colspec(tbl.colspecs, grid)
  local latex = {string.format('\\begingroup\\footnotesize\\tabcolsep=%dpt\\relax', grid and 2 or 3),
                 string.format('\\LabTblSetWFrom{\\linewidth}{%d}', ncols)}
  local header = {grid and '\\hline' or '\\toprule'}
  local head = render_head(tbl, grid, placement == 'l')
  if head ~= '' then
    header[#header + 1] = head
    if not grid then header[#header + 1] = '\\midrule' end
  end
  local body_rows, _, ends_group = render_body(tbl, grid, placement == 'l')
  local body = {}
  local chunks = 0
  for i, row in ipairs(body_rows) do
    body[#body + 1] = row
    -- Rows joined by a vertical span must stay in the same chunk.
    if ends_group[i] then
      chunks = chunks + 1
      body[#body + 1] = '\\LabMulticolCut'
    end
  end
  local caption = caption_latex and '\\captionof{table}{' .. caption_latex .. '}' or ''
  local split = not keep or #body_rows > keep
  latex[#latex + 1] = string.format('\\LabMulticolTable{%s}{%d}{%s%s}{%s}{%s}{%s}{%s}',
    spec, split and chunks or 0, table.concat(header, '\n'),
    #body > 0 and '\n\\LabMulticolCut' or '',
    table.concat(body, '\n'), grid and '' or '\\bottomrule',
    grid and '' or caption, grid and caption or '')
  latex[#latex + 1] = '\\endgroup'
  return latex
end

--- What a `{.wide}` table reopens its columns with: the `\begin{multicols}{N}` of a raw block, nil when
--  the block has none. The optional [preface] is typeset text (often a heading), so it is not repeated
--  (the empty `[]` keeps the place of the second optional argument, [premulticols], which is kept).
local function multicols_open(text)
  local s, e = text:find('\\begin%s*{multicols%*?}')
  if not s then return nil end
  local arg_s, arg_e = text:find('^%s*%b{}', e + 1)
  if not arg_s then return nil end
  local open = text:sub(s, arg_e)
  local _, first_e = text:find('^%s*%b[]', arg_e + 1)
  if first_e then
    local second_s, second_e = text:find('^%s*%b[]', first_e + 1)
    if second_s then open = open .. '[]' .. text:sub(second_s, second_e):gsub('^%s+', '') end
  end
  return open
end

--- Marks every table between a raw \begin{multicols} and its \end{multicols}
--  (the begin/end each in their own ```{=latex} block) so Table() writes it
--  with table_flat. Runs before Table; descends into Divs (a pdfmd `.csv` block).
--  `inside` is false, or the text that opened the block (for a table with `{.wide}`). `grouped`:
--  the blocks sit in a Div the LaTeX writer wraps in an environment (`lang` -> otherlanguage, `dir`
--  -> RTL), where an \end{multicols} would end the wrong group.
local function mark_multicols(blocks, inside, grouped)
  for _, b in ipairs(blocks) do
    if b.t == 'RawBlock' and b.format:match('latex') then
      if b.text:match('\\begin%s*{multicols%*?}') then inside = multicols_open(b.text) or true
      elseif b.text:match('\\end%s*{multicols%*?}') then inside = false end
    elseif b.t == 'Table' and inside then
      b.attr.attributes.multicols = 'true'
      -- Only a `{.wide}` table needs it; other tables keep exactly the attributes they had.
      if inside ~= true and b.attr.classes:includes('wide') then
        b.attr.attributes.multicols_open = grouped and '' or inside
      end
    elseif b.t == 'Div' then
      local wrapped = grouped or b.attr.attributes.lang ~= nil or b.attr.attributes.dir ~= nil
      inside = mark_multicols(b.content, inside, wrapped)
    end
  end
  return inside
end

function MarkMulticols(doc)
  mark_multicols(doc.blocks, false)
  return doc
end

-- Slides (v1.33.0, Beamer with `nulab-slides`). A frame holds no longtable and needs no page-break logic, so a
-- table is a plain booktabs `tabular` inside \labfit (shrunk to the line only when wider): \toprule, a bold
-- header, \midrule, \bottomrule, no vertical rules, as the reports' booktabs tables. Columns with widths in the
-- markdown (dash lengths) keep their proportions across the whole line, as in the reports' colspec(); without
-- widths they are l/c/r from the alignment. The caption, if any, stands above in italics, unnumbered (a slide
-- has no list of tables to number for). The column types are spelt out (>{\raggedright...}p{...}) because the
-- reports' L/C/R types are defined in a part of nulabreport.sty that slides do not load.
local SLIDE_ALIGN = {
  AlignLeft = '\\raggedright', AlignRight = '\\raggedleft', AlignCenter = '\\centering', AlignDefault = '\\raggedright',
}
local function table_slide(tbl)
  local n = #tbl.colspecs
  if n == 0 then return nil end
  local widths, total, given = {}, 0, 0
  for i, cs in ipairs(tbl.colspecs) do
    local w = cs[2]
    if type(w) == 'number' and w > 0 then widths[i] = w; total = total + w; given = given + 1 end
  end
  local spec = {}
  for i, cs in ipairs(tbl.colspecs) do
    if given == n then
      spec[i] = string.format('>{%s\\arraybackslash}p{\\dimexpr%.4f\\linewidth-2\\tabcolsep\\relax}',
                              SLIDE_ALIGN[cs[1]] or '\\raggedright', widths[i] / total)
    elseif given > 0 then
      local w = widths[i] or math.max(0.05, 1 - total) / math.max(n - given, 1)
      spec[i] = string.format('>{%s\\arraybackslash}p{\\dimexpr%.4f\\linewidth-2\\tabcolsep\\relax}',
                              SLIDE_ALIGN[cs[1]] or '\\raggedright', w)
    else
      spec[i] = NATURAL[cs[1]] or 'l'
    end
  end
  local out = { '\\par{\\centering' }
  local caption = tbl.caption and tbl.caption.long
  if caption and #caption > 0 then
    out[#out + 1] = '{\\itshape ' .. blocks_to_latex(caption) .. '\\par}\\smallskip'
  end
  out[#out + 1] = '\\labfit{\\begin{tabular}{' .. table.concat(spec) .. '}'
  out[#out + 1] = '\\toprule'
  local head = render_head(tbl, false, given > 0)
  if head ~= '' then out[#out + 1] = head; out[#out + 1] = '\\midrule' end
  for _, line in ipairs(render_body(tbl, false, given > 0)) do out[#out + 1] = line end
  out[#out + 1] = '\\bottomrule'
  out[#out + 1] = '\\end{tabular}}\\par}'
  return { pandoc.RawBlock('latex', table.concat(out, '\n')) }
end

-- Slides: `::: source` holds the frame's source line, which \LabSlideSource sets in the bottom row.
function SlideSource(div)
  if not (FORMAT == 'beamer' and SLIDES and div.classes:includes('source')) then return nil end
  return pandoc.RawBlock('latex', '\\LabSlideSource{' .. blocks_to_latex(div.content) .. '}')
end

-- Slides: an HTML block (an `<!-- ... -->` comment) prints nothing in Beamer, but one before the first `#` heading
-- still opened an empty frame (the template's own comment did, v1.33.0). Dropped here, before the slides are cut.
function SlideDropHtml(raw)
  if FORMAT == 'beamer' and SLIDES and raw.format == 'html' then return {} end
  return nil
end

function Table(tbl)
  if FORMAT == 'beamer' and SLIDES then return table_slide(tbl) end
  -- LaTeX only: the rewrite below is raw LaTeX, which Word/HTML/Typst writers drop (the table with it).
  -- For those the table stays a Pandoc table: pdfmd turns it into a native, editable one (nulabreport-office.lua)
  if not (FORMAT and FORMAT:match('latex')) then
    -- the begin text MarkMulticols kept for a `{.wide}` table is not for another writer's attributes
    if tbl.attr and tbl.attr.attributes.multicols_open then
      tbl.attr.attributes.multicols_open = nil
      return tbl
    end
    return nil
  end
  local ncols = #tbl.colspecs
  if ncols == 0 then return nil end

  -- citeproc has already resolved any [@citation] in the caption by the time
  -- this filter runs (pandoc inserts --citeproc at its position on the
  -- command line, before --lua-filter here), so rendering it to a string now
  -- loses nothing — the resolved citation markers are ordinary inlines by
  -- this point, same as any other formatting.
  local caption = tbl.caption and tbl.caption.long
  local caption_latex = (caption and #caption > 0) and blocks_to_latex(caption) or nil

  -- A table's identifier (`{#tbl:id}` on a pipe table's caption line, or on a
  -- pdfmd `.csv` div) becomes a real \label so `\cref{tbl:id}` and
  -- `[text](#tbl:id)` resolve. It goes INSIDE the caption argument, the form
  -- that already worked when written by hand: the caption has stepped the
  -- table counter by then, so the label takes the printed number (both
  -- table_booktabs' \caption and table_grid's \captionof; labtabular's
  -- closing \addtocounter{table}{-1} runs before the grid caption, so the
  -- grid path is not off by one either). Without a caption nothing steps the
  -- counter, so a label would point at the previous table: warn, emit none.
  local id = tbl.attr and tbl.attr.identifier or ''
  if id ~= '' then
    if caption_latex then
      caption_latex = caption_latex .. '\\label{' .. id .. '}'
    else
      io.stderr:write('nulabreport.lua: table "' .. id
        .. '" has an identifier but no caption; no label written (a label needs the caption to number it)\n')
    end
  end

  -- Per-table override of the keep-whole threshold, from the attributes
  -- pandoc 3 reads off the caption line: `Table: caption {.keep}`,
  -- `{.nokeep}` or `{keep=6}`.
  local keep_rows = KEEP_WHOLE_ROWS
  local keep_own            -- the table's own attribute only (grid tables)
  local here = false
  local wide = false        -- `{.wide}`: full page width inside multicols
  local at = tbl.attr
  if at then
    for _, c in ipairs(at.classes) do
      if c == 'keep' then keep_rows = math.huge; keep_own = math.huge
      elseif c == 'nokeep' then keep_rows = 0; keep_own = 0
      elseif c == 'here' then here = true
      elseif c == 'wide' then wide = true end
    end
    local n = tonumber(at.attributes.keep or '')
    if n then keep_rows = n; keep_own = n end
  end

  -- `{.wide}` inside multicols (v2.3.15): the columns close, the table is written as it would be
  -- outside the block (full text width), and the same \begin{multicols} opens them again. Without
  -- multicols (or with a begin the filter cannot read) the class changes nothing.
  local reopen = wide and at.attributes.multicols and at.attributes.multicols_open
  if reopen == '' then reopen = nil end
  if wide and at.attributes.multicols and not reopen then
    io.stderr:write('nulabreport.lua: a {.wide} table stays in its column: its multicols block has no '
      .. 'readable \\begin{multicols}{N}, or the table sits in a div with a lang or dir attribute\n')
  end

  local latex, probe
  if at and at.attributes.multicols and not reopen then
    latex = table_flat(tbl, ncols, caption_latex, keep_own)
    return { pandoc.RawBlock('latex', table.concat(latex, '\n')) }
  elseif table_style == 'grid' then
    latex, probe = table_grid(tbl, ncols, caption_latex, keep_own)
  else
    latex = table_booktabs(tbl, ncols, caption_latex, keep_rows)
  end

  -- \LabDefer (v1.32.0): beside a side figure that is still hanging, the
  -- table waits for the next paragraph, which fills the lines beside the
  -- figure (nulabreport.sty, above \LabDefer). With no side figure it is
  -- placed at once, exactly as before. `{.here}` on the caption: never wait.
  local code = table.concat(latex, '\n')
  if reopen then
    -- No \LabDefer (no side figure hangs in a closed block) and no heading probe.
    local close = '\\end{' .. reopen:match('{(multicols%*?)}') .. '}'
    local text = close .. '\n' .. code .. '\n' .. reopen
    WIDE_FOR[text] = { code = code, open = reopen, close = close }
    return { pandoc.RawBlock('latex', text) }
  end
  if not here then code = DEFER_OPEN .. code .. '}' end
  if probe then PROBE_FOR[code] = probe end
  return { pandoc.RawBlock('latex', code) }
end

-- A `{.wide}` table next to the begin or end of its block would leave an empty multicols (a
-- `\begin{multicols}{2}` straight before the `\end{multicols}` the table wrote, extra space and
-- an empty box). Where the neighbour is such a bare begin or end, or another wide table, both
-- are dropped together. Runs after Table, on each block list.
local function trim(text) return (text:gsub('^%s+', ''):gsub('%s+$', '')) end

local function merge_wide(blocks)
  local out = pandoc.List()
  local pending = {}                    -- out index -> {code=, open=, close=bool, reopen=bool}
  for _, b in ipairs(blocks) do
    local rec = b.t == 'RawBlock' and WIDE_FOR[b.text]
    local last = out[#out]
    if rec then
      local info = pending[#out]
      if info and info.reopen then
        info.reopen = false
        rec = { code = rec.code, open = rec.open, shut = rec.close, close = false, reopen = true }
      elseif last and last.t == 'RawBlock' and trim(last.text) == rec.open and not pending[#out] then
        out[#out] = nil
        rec = { code = rec.code, open = rec.open, shut = rec.close, close = false, reopen = true }
      else
        rec = { code = rec.code, open = rec.open, shut = rec.close, close = true, reopen = true }
      end
      out:insert(b)
      pending[#out] = rec
    elseif b.t == 'RawBlock' and b.format:match('latex') and trim(b.text):match('^\\end%s*{multicols%*?}$')
        and pending[#out] and pending[#out].reopen then
      pending[#out].reopen = false      -- the user's \end{multicols} takes the place of ours
    else
      if b.t == 'Div' then b.content = merge_wide(b.content) end
      out:insert(b)
    end
  end
  for i, info in pairs(pending) do
    local parts = {}
    if info.close then parts[#parts + 1] = info.shut end
    parts[#parts + 1] = info.code
    if info.reopen then parts[#parts + 1] = info.open end
    out[i] = pandoc.RawBlock('latex', table.concat(parts, '\n'))
  end
  return out
end

function MergeWideTables(doc)
  if not (FORMAT and FORMAT:match('latex')) or next(WIDE_FOR) == nil then return nil end
  doc.blocks = merge_wide(doc.blocks)
  return doc
end

-- Above/below asymmetry around a display equation (`\begin{equation}` or a
-- bare `$$...$$`, which pandoc's own writer already turns into `\[...\]`
-- before this filter ever sees it as a Para/Math node) is a TeX-primitive-
-- level effect: automatic interline glue (baselineskip vs. \prevdepth)
-- stacks unevenly with \abovedisplayskip/\belowdisplayskip around the
-- transition into/out of a display, on top of a correctly-symmetric
-- \LabDisplaySkip (nulabreport.sty \S7a). See nulabreport.sty \S7b and
-- CHANGELOG v1.13.1 for the full measurement trail — short version: a
-- literal `\nointerlineskip` typed directly before `\begin{...}`/`\[` and
-- after `\end{...}`/`\]`, with NO intervening blank line (i.e. no `\par`
-- between it and the display), is the ONLY mechanism confirmed both safe
-- (compiles) and exact (adapts to any content height, unlike a guessed
-- `\vspace{-N\baselineskip}` correction, which was tried at the .sty level
-- and PROVEN UNSAFE: it overshot into a visible collision both between two
-- consecutive equations and for a single equation with a tall element like
-- a sum's limits). Patching `\equation`/`\[` themselves at the TeX macro
-- level to insert that `\nointerlineskip` automatically is ALSO unsafe on
-- this document's kernel (`\pretocmd`/`\apptocmd`/`\AtBeginEnvironment`/
-- even the kernel's own `\AddToHook{env/equation/before}` all either
-- corrupt `\equation`'s definition outright or fault with "You can't use
-- `\prevdepth' in horizontal/display math mode" — `\nointerlineskip` needs
-- strict vertical mode and none of these hooks reliably deliver it here).
--
-- This filter sidesteps all of that by inserting the literal, proven-safe
-- text INSTEAD of patching any TeX macro: pandoc, not LaTeX, does the work,
-- so there is no TeX mode to get wrong.
--
-- CORRECTED 2026-09-16 (same day, second pass — the author reported "nothing
-- changed" after the first version of this fix shipped): the first version
-- registered a `RawBlock` handler on the theory that a markdown paragraph
-- consisting of nothing but `\begin{equation}...\end{equation}` becomes a
-- top-level `RawBlock`. It compiled and the `$$` half of the fix genuinely
-- worked, which is exactly why "nothing changed" was surprising rather than
-- an obvious filter bug — the equation half silently did nothing, with no
-- error, because that theory was WRONG. Confirmed with a throwaway debug
-- filter dumping `pandoc.write(pandoc.Pandoc({el}), "native")` for every
-- Para/RawBlock: a bare `\begin{equation}...\end{equation}` markdown
-- paragraph is actually a `Para` containing exactly one `RawInline` (format
-- "tex"), never a `RawBlock` at all — `RawBlock` is what `\vspace{...}`-
-- style single-line raw commands or the Lua-generated table markup above
-- become, not a multi-line raw environment sitting in its own paragraph.
-- Lesson: a plausible-sounding assumption about pandoc's AST is not a
-- substitute for dumping the actual AST — do that FIRST for any future
-- filter targeting a specific raw-LaTeX shape, not after "it doesn't seem
-- to work."
--
-- `FixDisplaySpacing` below handles BOTH real shapes from one `Para`
-- handler: a `Para` of exactly one `RawInline` matching a complete
-- `\begin{equation}...\end{equation}` (or starred), and a `Para` of exactly
-- one `Math` `DisplayMath` node (what `$$...$$` becomes). Either way the
-- rewrite keeps the `\nointerlineskip` lines INSIDE the SAME returned
-- RawBlock, never as separate blocks pandoc's writer would then separate
-- with a blank-line \par — the identical trap `\LabCaptionBegin` hit, \S7
-- of CLAUDE.md.
--
-- `\par` before EVERY `\nointerlineskip` below, including the one right
-- after `\begin{equation}`/`\[` where the preceding blank line should
-- already guarantee vertical mode: found necessary the hard way for `\]`
-- specifically (a real report's `\[...\]`, unlike `\begin{equation}
-- ...\end{equation}`, resumes the SAME paragraph in HORIZONTAL mode after
-- `\]` — traditional mid-sentence display-math behaviour — so a bare
-- `\nointerlineskip` straight after `\]` faulted "You can't use `\prevdepth'
-- in horizontal mode" on a real report even though the equivalent
-- `\end{equation}\nointerlineskip` pattern had tested safe in isolation).
-- `\par` in vertical mode is a documented no-op, so this costs nothing on
-- the sides where it turns out not to be needed.
function FixDisplaySpacing(el)
  -- LaTeX only: for a Word/HTML/Typst build the wrapper would be raw LaTeX the writer drops, and the
  -- display equation with it (found building a report to .docx, v1.27.0)
  if not (FORMAT and FORMAT:match('latex')) then return nil end
  if #el.content ~= 1 then return nil end
  local c = el.content[1]

  if c.t == 'RawInline' and (c.format == 'tex' or c.format == 'latex') then
    local text = c.text
    local is_equation = text:match('^%s*\\begin{equation}.*\\end{equation}%s*$')
      or text:match('^%s*\\begin{equation%*}.*\\end{equation%*}%s*$')
    if is_equation then
      return pandoc.RawBlock('latex',
        '\\par\\nointerlineskip\n' .. text .. '\n\\par\\nointerlineskip')
    end
    return nil
  end

  if c.t == 'Math' and c.mathtype == 'DisplayMath' then
    return pandoc.RawBlock('latex',
      '\\par\\nointerlineskip\n\\[' .. c.text .. '\\]\n\\par\\nointerlineskip')
  end

  return nil
end

-- A number and its unit never split across a line (v1.20.0). The author
-- (LR4-5 review): "`1653 cm−1`: is it okay for value + unit to linebreak?"
-- It is not, and the fix belongs here rather than in every report as a
-- hand-typed `\ `: the space (or source line break) between a Str that
-- ends in a digit and a Str that is a unit becomes a no-break space, which
-- pandoc's LaTeX writer emits as `~`. "cm" covers cm^−1^ (the superscript
-- is a separate element after it). Trailing punctuation on the unit is
-- ignored ("g)," "mL."), as is anything after a slash ("g/mL") or a
-- trailing % ("mol%"). Deliberately NOT units here, being ordinary words
-- or table abbreviations as well: m, s, h, in, d, t.
local UNITS = {}
for u in ([[cm mm nm µm mL µL L g mg µg kg mol mmol µmol M mM µM °C %T %
           ppm Hz kHz MHz min rpm atm bar Pa kPa K]]):gmatch('%S+') do
  UNITS[u] = true
end
local NBSP = '\u{00A0}'

local function is_unit(text)
  local u = text:gsub('^([^/]+)/.*$', '%1')      -- g/mL -> g
  u = u:gsub('[%.,;:%)%]]+$', '')                  -- g), -> g
  if UNITS[u] then return true end
  local core = u:gsub('%%$', '')                   -- mol% -> mol
  return core ~= u and UNITS[core] == true
end

function NumberUnitSpace(inlines)
  for i = 1, #inlines - 2 do
    local a, sp, b = inlines[i], inlines[i + 1], inlines[i + 2]
    if a.t == 'Str' and a.text:match('%d$')
       and (sp.t == 'Space' or sp.t == 'SoftBreak')
       and b.t == 'Str' and is_unit(b.text) then
      inlines[i + 1] = pandoc.Str(NBSP)
    end
  end
  return inlines
end

-- `moved` blocks (v1.24.1). A fenced Div of class `moved` marks text that is
-- kept in the report but does not belong in the reader's path: in place it
-- becomes ONE short cross-reference paragraph, and its contents (untouched)
-- are collected, in document order, into `## Supplementary discussion
-- {#app-moved}` at the END of `# Appendix`, one `###` subsection per Div.
--
--   ::: {.moved #mv-id title="Heading text" reason="why it can be skipped"}
--   ...any blocks...
--   :::
--
-- Attributes: `id` (required: it is the anchor of the link and of the new
-- subsection), `title` (required unless the Div's first block is a heading,
-- see below), `reason` (optional; without it the "since ..." clause is
-- dropped), `stub` (optional template replacing MOVED_STUB for this Div).
--
-- If the Div's FIRST block is a heading, that heading moves with the text: it
-- becomes the `###` subsection heading (its text is the title), and the
-- in-place stub is a plain paragraph with no heading of its own (the Div id,
-- not the heading's automatic one, is the anchor). Otherwise the heading
-- stays in the body and the stub sits under it.
--
-- No `moved` Div anywhere -> this pass returns nil and the document is
-- untouched (LR2, LR3 and every older report build as before). A Div with no
-- `# Appendix` heading to receive it is an error, not a guess.
--
-- Pandoc runs citeproc BEFORE this filter, so citation numbers (the CSL
-- numbers by first appearance) are already fixed: moving the first citation
-- of a source to the end of the document leaves its number out of reading
-- order. Nothing here can renumber; check the citations of moved text.
local MOVED_SECTION_TITLE = 'Supplementary discussion'
local MOVED_SECTION_ID    = 'app-moved'

-- The ONE place the stub wording lives. Placeholders: {title}, {link} (the
-- title as a link to the moved text), {page} (" (p. N)", LaTeX only; not in
-- the default, which does not repeat the title or the page),
-- {since} (", since <reason>", empty without a reason), {reason}.
-- House rules for the wording: passive voice, British spelling, no first
-- person, nothing about length, review or the decision to move.
local MOVED_STUB =
  'The remainder of this discussion is given in {link}{since}.'

local function moved_fail(msg)
  error('nulabreport.lua (moved): ' .. msg, 0)
end

local function md_inlines(text)
  local blocks = pandoc.read(text, 'markdown').blocks
  if #blocks == 0 then return pandoc.Inlines({}) end
  return blocks[1].content
end

local function moved_stub(title, id, reason, template)
  local is_latex = FORMAT and FORMAT:match('latex') ~= nil
  local page = is_latex and ('`~(p.~\\pageref{' .. id .. '})`{=latex}') or ''
  local since = (reason and reason ~= '') and (', since ' .. reason) or ''
  -- {title} and {link} carry the title's own markup (`*trans*`), so they are
  -- parsed as inlines and swapped in AFTER the template is read: splicing the
  -- title into the text first would nest its asterisks inside the template's.
  local T, K = 'XXMOVEDTITLEXX', 'XXMOVEDLINKXX'
  local text = template
  -- function replacements: the values may contain `%` or other gsub magic
  text = text:gsub('{page}',   function() return page end)
  text = text:gsub('{since}',  function() return since end)
  text = text:gsub('{reason}', function() return reason or '' end)
  text = text:gsub('{link}',   function() return K end)
  text = text:gsub('{title}',  function() return T end)
  local para = pandoc.Para(md_inlines(text))
  local function swap(str)
    local pre, which, post = str.text:match('^(.-)XXMOVED(%u+)XX(.*)$')
    if not which then return nil end
    local out = pandoc.List({})
    if pre ~= '' then out:insert(pandoc.Str(pre)) end
    if which == 'LINK' then
      out:insert(pandoc.Link(md_inlines(title), '#' .. id))
    else
      out:extend(md_inlines(title))
    end
    if post ~= '' then out:insert(pandoc.Str(post)) end
    return out
  end
  return para:walk({ Str = swap })
end

local function collect_moved(doc)
  local items, seen = {}, {}
  local function handle(div)
    if not div.classes:includes('moved') then return nil end
    local id = div.identifier
    if id == '' then moved_fail('a `moved` Div needs an id (#mv-...)') end
    if seen[id] then moved_fail('two `moved` Divs share the id "' .. id .. '"') end
    seen[id] = true

    local contents = pandoc.List(div.content)
    local title = div.attributes['title']
    local heading
    if #contents > 0 and contents[1].t == 'Header' then
      heading = contents:remove(1)
      title = title or pandoc.utils.stringify(heading.content)
    end
    if not title or title == '' then
      moved_fail('`moved` Div "' .. id .. '" needs title="..." (or a heading as its first block)')
    end

    local head_inlines = heading and heading.content or md_inlines(title)
    items[#items + 1] = {
      id = id,
      header = pandoc.Header(3, head_inlines, pandoc.Attr(id)),
      contents = contents,
    }
    return moved_stub(title, id, div.attributes['reason'],
                      div.attributes['stub'] or MOVED_STUB)
  end
  local out = doc:walk({ Div = handle })
  return out, items
end

local function insert_moved(doc, items)
  local blocks = doc.blocks
  local app
  for i, b in ipairs(blocks) do
    if b.t == 'Header' and b.level == 1 and
       pandoc.utils.stringify(b.content) == 'Appendix' then
      app = i; break
    end
  end
  if not app then
    -- A partial parts-mode build (pdfmd sets `pdfmd-partial`) may leave the
    -- Appendix out. Previewing one section should not fail for want of it, so
    -- the moved text goes at the end under its usual heading instead; a full
    -- build keeps the strict error.
    if doc.meta['pdfmd-partial'] then
      io.stderr:write('nulabreport.lua (moved): partial build without `# Appendix`; ' ..
                      'moved text placed at the end\n')
      app = false
    else
      moved_fail('`moved` Divs exist but the document has no `# Appendix` heading to receive them')
    end
  end
  -- the Appendix ends at the next level-1 heading (# References) or, failing
  -- that, at citeproc's bibliography Div, or at the end of the document
  local at = #blocks + 1
  for i = (app or 0) + 1, #blocks do
    local b = blocks[i]
    -- without an Appendix (a partial build) only the reference list ends it
    local ends = (b.t == 'Header' and b.level <= 1 and
                  (app or pandoc.utils.stringify(b.content) == 'References'))
    if ends or (b.t == 'Div' and b.identifier == 'refs') then
      at = i; break
    end
  end
  local add = pandoc.List({
    pandoc.Header(2, pandoc.Inlines({ pandoc.Str(MOVED_SECTION_TITLE) }),
                  pandoc.Attr(MOVED_SECTION_ID)),
  })
  for _, it in ipairs(items) do
    add:insert(it.header)
    add:extend(it.contents)
  end
  for k = #add, 1, -1 do blocks:insert(at, add[k]) end
  return pandoc.Pandoc(blocks, doc.meta)
end

function MovedBlocks(doc)
  local has = false
  doc:walk({ Div = function(d)
    if d.classes:includes('moved') then has = true end
  end })
  if not has then return nil end
  local out, items = collect_moved(doc)
  return insert_moved(out, items)
end

-- A report whose last block is the `# References` heading. citeproc runs
-- before this filter (pdfmd passes --citeproc ahead of --lua-filter) and, when
-- the document ENDS in a heading, appends the bibliography Div right after it
-- and marks that heading `unnumbered` -- pandoc's rule for a trailing heading.
-- The house style numbers REFERENCES like any section ("VIII. REFERENCES"), and
-- the heading is numbered whenever anything follows it, so the same text came
-- out differently depending on a trailing comment or pdfmd's BUILD NOTES block.
-- Undo the mark: a level-1 heading directly before the `refs` Div is the
-- reference list's own heading. (Consequence: `# References {-}` is not
-- honoured; secnumbers=none already switches numbering off for everything.)
function NumberReferencesHeading(doc)
  local blocks, changed = doc.blocks, false
  for i = 1, #blocks - 1 do
    local h, nxt = blocks[i], blocks[i + 1]
    if h.t == 'Header' and h.level == 1 and nxt.t == 'Div' and
       nxt.identifier == 'refs' and h.classes:includes('unnumbered') then
      local keep = pandoc.List()
      for _, c in ipairs(h.classes) do
        if c ~= 'unnumbered' then keep:insert(c) end
      end
      h.classes = keep
      changed = true
    end
  end
  if changed then return pandoc.Pandoc(blocks, doc.meta) end
end

-- Two sequential passes — see the long comment above `table_style` for why
-- this can't be one filter defining both `Meta` and `Table` as globals.
-- NumberUnitSpace runs before Table, so table cells get it too.
-- MovedBlocks goes right after Meta so every later pass sees the final tree.
-- A table waiting beside a side figure (\LabDefer, v1.32.0) waits for ONE
-- paragraph: TeX places it at the end of the next paragraph. Anything else
-- that follows it at the top level (a heading, list, raw block, figure, code,
-- the references) gets a \LabFlushDeferred in front, so the table is placed
-- before it, below the side figure, and never ends up in the next section.
-- Only written where a table may be waiting; with nothing queued the command
-- does nothing anyway. Runs after Table, so a table is already raw LaTeX.
local function is_deferred(b)
  return b.t == 'RawBlock' and b.text:sub(1, #DEFER_OPEN) == DEFER_OPEN
end

local function contains_deferred(b)
  local found = false
  b:walk({ RawBlock = function(r) if is_deferred(r) then found = true end end })
  return found
end

--
-- And a heading (or a run of them) directly above a grid table gets
-- \LabTableNeed{headings}{probe} in front: longtable starts a table on the
-- next page when its header and first row do not fit, which leaves the
-- heading alone at the bottom of the page (CHEM341L Lab 5, "3.1 Observations
-- for each step" over Table 2); \LabTableNeed moves the heading along first.
function DeferBarriers(doc)
  if not (FORMAT and FORMAT:match('latex')) then return nil end
  local out, pending, changed = pandoc.List(), false, false
  local blocks = doc.blocks
  for i, b in ipairs(blocks) do
    if b.t == 'Header' and (i == 1 or blocks[i - 1].t ~= 'Header') then
      local j = i
      while blocks[j] and blocks[j].t == 'Header' do j = j + 1 end
      local nxt = blocks[j]
      local probe = nxt and nxt.t == 'RawBlock' and PROBE_FOR[nxt.text]
      if probe then
        if pending then
          out:insert(pandoc.RawBlock('latex', '\\LabFlushDeferred'))
          pending = false
        end
        out:insert(pandoc.RawBlock('latex', string.format('\\LabTableNeed{%d}', j - i) .. probe))
        changed = true
      end
    end
    if is_deferred(b) then
      pending = true
    elseif b.t == 'Para' or b.t == 'Plain' then
      pending = false
    else
      if pending then
        out:insert(pandoc.RawBlock('latex', '\\LabFlushDeferred'))
        changed = true
      end
      pending = contains_deferred(b)
    end
    out:insert(b)
  end
  if changed then return pandoc.Pandoc(out, doc.meta) end
end

return {
  { Div = restore_cited_tex },
  { Meta = readMeta },
  { Div = SlideSource, RawBlock = SlideDropHtml },
  { Pandoc = NumberReferencesHeading },
  { Pandoc = MovedBlocks },
  { Inlines = NumberUnitSpace },
  { Pandoc = MarkMulticols },
  { Table = Table },
  { Pandoc = MergeWideTables },
  { Para = FixDisplaySpacing },
  { Pandoc = DeferBarriers },
}
