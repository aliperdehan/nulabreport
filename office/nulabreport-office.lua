--[[ nulabreport-office.lua -- what the house style's own macros mean in a Word/OpenDocument file.

Used by pdfmd (>= 3.24) when a report is built to .docx or .odt (`pdfmd report.md -o report.docx`): pdfmd finds
this file, `nulabreport-office.yaml` (page styles, footer wording) and `nulabreport-reference.dotx` (the
department's Word template: logo header, page-number footer, heading and caption styles) beside the
package. Everything LaTeX can express that Word cannot is drawn by LaTeX in the report's own preamble and
embedded as a vector picture; this file only covers what is better as real Word text:

  * the cover (`titlepage`) or the Name / Date Performed / Experiment form, from the front matter and the
    per-course macros of preamble.tex (\LabCourse, \LabInstructor);
  * the house headings: "I.  INTRODUCTION", "Purpose:";
  * "[pre-lab 2]" / "[in-lab 3]" tags and the Figure / Table caption paragraphs.

Measure, never guess: every size here is the departmental template's (CHEM211L LR.dotx) or the LaTeX
cover's own (nulabreport.sty, \LabTitlePage).
]]

local stringify = pandoc.utils.stringify

---------------------------------------------------------------------------
-- small helpers

local function xml_escape(s)
  return (s:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"))
end

local function roman(n)
  local numerals = {{1000, "M"}, {900, "CM"}, {500, "D"}, {400, "CD"}, {100, "C"}, {90, "XC"}, {50, "L"},
                    {40, "XL"}, {10, "X"}, {9, "IX"}, {5, "V"}, {4, "IV"}, {1, "I"}}
  local out = ""
  for _, pair in ipairs(numerals) do
    while n >= pair[1] do out = out .. pair[2]; n = n - pair[1] end
  end
  return out
end

local MONTHS = {"January", "February", "March", "April", "May", "June", "July", "August", "September",
                "October", "November", "December"}

local function ordinal(n)
  local day = tonumber(n)
  if not day then return n end
  local suffix = "th"
  if day % 100 < 11 or day % 100 > 13 then
    suffix = ({[1] = "st", [2] = "nd", [3] = "rd"})[day % 10] or "th"
  end
  return n .. suffix
end

-- "17.09.2026" -> "17th September 2026"; "20 and 27 August, and 3 September 2026" gets its ordinals;
-- \today is today's date; anything else is printed as typed
local function long_date(text)
  if not text or text == "" then return "" end
  text = text:gsub("^%s+", ""):gsub("%s+$", "")
  if text == "\\today" then
    local now = os.date("*t")
    return ordinal(tostring(now.day)) .. " " .. MONTHS[now.month] .. " " .. now.year
  end
  local d, m, y = text:match("^(%d+)[%.%-/](%d+)[%.%-/](%d%d%d%d)$")
  if d and tonumber(m) and tonumber(m) >= 1 and tonumber(m) <= 12 then
    return ordinal(tostring(tonumber(d))) .. " " .. MONTHS[tonumber(m)] .. " " .. y
  end
  local y2, m2, d2 = text:match("^(%d%d%d%d)[%.%-/](%d+)[%.%-/](%d+)$")
  if y2 and tonumber(m2) and tonumber(m2) <= 12 then
    return ordinal(tostring(tonumber(d2))) .. " " .. MONTHS[tonumber(m2)] .. " " .. y2
  end
  -- day numbers before a month name or an "and" / comma get their ordinal
  local out = text:gsub("(%d+)(%s+and%f[%W])", function(n, rest) return ordinal(n) .. rest end)
  for _, month in ipairs(MONTHS) do
    out = out:gsub("(%d+)(%s+" .. month .. ")", function(n, rest) return ordinal(n) .. rest end)
  end
  out = out:gsub("(%d+)(,)", function(n, rest) if tonumber(n) and tonumber(n) <= 31 then return ordinal(n) .. rest end end)
  return out
end

local function numeric_date(text)
  if not text or text == "" then return "" end
  text = text:gsub("^%s+", ""):gsub("%s+$", "")
  if text == "\\today" then return os.date("%d.%m.%Y") end
  return text
end

local function run(text, props)
  props = props or {}
  local rpr = ""
  if props.bold then rpr = rpr .. "<w:b/><w:bCs/>" end
  if props.italic then rpr = rpr .. "<w:i/><w:iCs/>" end
  if props.size then rpr = rpr .. string.format('<w:sz w:val="%d"/><w:szCs w:val="%d"/>', props.size * 2, props.size * 2) end
  if props.underline then rpr = rpr .. '<w:u w:val="single"/>' end
  return string.format('<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>',
    rpr ~= "" and ("<w:rPr>" .. rpr .. "</w:rPr>") or "", xml_escape(text))
end

local function paragraph(runs, props)
  props = props or {}
  local ppr = ""
  if props.keep_next then ppr = ppr .. "<w:keepNext/>" end
  -- anchored to the foot of the text area (the cover's dates sit at the bottom of the page)
  if props.bottom then ppr = ppr .. '<w:framePr w:w="9026" w:hSpace="0" w:wrap="around" w:vAnchor="margin" w:hAnchor="margin" w:xAlign="center" w:yAlign="bottom"/>' end
  if props.rule then
    ppr = ppr .. string.format('<w:pBdr><w:%s w:val="single" w:sz="4" w:space="1" w:color="auto"/></w:pBdr>', props.rule)
  end
  if props.height then   -- an empty paragraph of exactly this height (pt): a gap
    ppr = ppr .. string.format('<w:spacing w:before="0" w:after="0" w:line="%d" w:lineRule="exact"/>', props.height * 20)
  else
    ppr = ppr .. string.format('<w:spacing w:before="%d" w:after="%d"/>', (props.before or 0) * 20, (props.after or 0) * 20)
  end
  if props.indent then ppr = ppr .. string.format('<w:ind w:left="%d" w:right="%d"/>', props.indent, props.indent) end
  if props.jc then ppr = ppr .. string.format('<w:jc w:val="%s"/>', props.jc) end
  return "<w:p><w:pPr>" .. ppr .. "</w:pPr>" .. (type(runs) == "table" and table.concat(runs) or runs) .. "</w:p>"
end

local function xml(...) return pandoc.RawBlock("openxml", table.concat({...})) end

---------------------------------------------------------------------------
-- what the report says about itself: front matter and the per-course macros

local function macro(preamble, name)
  local start = preamble:find("\\renewcommand%s*{\\" .. name .. "}%s*{")
  if not start then start = preamble:find("\\newcommand%s*{\\" .. name .. "}%s*{") end
  if not start then return "" end
  local open = preamble:find("{", select(2, preamble:find("{\\" .. name .. "}", start, true)) + 1, true)
  local depth, i = 0, open
  while i <= #preamble do
    local c = preamble:sub(i, i)
    if c == "{" then depth = depth + 1 elseif c == "}" then depth = depth - 1
      if depth == 0 then return preamble:sub(open + 1, i - 1) end end
    i = i + 1
  end
  return ""
end

local function plain(text)
  return (text:gsub("\\%-", ""):gsub("\\&", "&"):gsub("\\%%", "%%"):gsub("~", "\u{00A0}"):gsub("\\,", " "):gsub("%-%-", "–"))
end

local function meta_text(meta, key)
  local value = meta[key]
  if value == nil then return "" end
  return plain(stringify(value))
end

local function meta_list(meta, key)
  local value = meta[key]
  local out = {}
  if value == nil then return out end
  if value.t == "MetaList" then
    for _, item in ipairs(value) do out[#out + 1] = plain(stringify(item)) end
  else
    out[1] = plain(stringify(value))
  end
  return out
end

local function package_options(preamble)
  local options = preamble:match("\\usepackage%[([^%]]*)%]%s*{nulabreport}") or ""
  local set = {}
  for option in options:gmatch("[^,%s]+") do set[option] = true end
  return set
end

---------------------------------------------------------------------------
-- the cover and the form

local function cover(meta, preamble, helpers)
  local blocks = {}
  local function add(raw) blocks[#blocks + 1] = raw end
  local title = meta_text(meta, "title")
  local authors = meta_list(meta, "author")
  local course = plain(macro(preamble, "LabCourse"))
  local section = plain(macro(preamble, "LabSection"))
  local instructor = plain(macro(preamble, "LabInstructor"))
  local experiment = meta_text(meta, "experiment")
  local unknown = meta_text(meta, "unknown")
  local performed = meta_text(meta, "performed")
  local submitted = meta_text(meta, "date")
  local centred = {jc = "center"}
  add(xml(paragraph(run("Nazarbayev University", {bold = true, size = 17}), {jc = "center", before = 22, after = 20})))
  add(xml(paragraph(run("School of Sciences and Humanities", {bold = true, size = 14}), {jc = "center", after = 45})))
  local logo = helpers.fragment("block", "\\par\\centering\\includegraphics[height=\\LabTitleLogoH]{\\LabLogoFile}\\par")
  if logo then
    add(pandoc.Div({pandoc.Para({logo})}, pandoc.Attr("", {}, {{"custom-style", "PdfmdCentered"}})))
  end
  if course ~= "" then
    add(xml(paragraph(run(course .. (section ~= "" and ("; " .. section) or ""), {bold = true, size = 14}),
      {jc = "center", before = 40, after = 17})))
  end
  add(xml(paragraph("", {rule = "top", indent = 700, after = 7})))
  add(xml(paragraph(run("LABORATORY REPORT #" .. experiment, {bold = true, size = 17}), {jc = "center", after = 10})))
  add(xml(paragraph(run(title, {bold = true, size = 11}), {jc = "center", after = 10})))
  add(xml(paragraph("", {rule = "bottom", indent = 700, after = 22})))
  if #authors > 0 then
    add(xml(paragraph(run("Student:", {bold = true}), {jc = "center", after = 7})))
    for _, author in ipairs(authors) do add(xml(paragraph(run(author), {jc = "center"}))) end
    add(xml(paragraph("", {after = 14})))
  end
  if instructor ~= "" then
    add(xml(paragraph(run("Instructor in charge:", {bold = true}), {jc = "center", after = 6})))
    for name in instructor:gmatch("[^,]+") do add(xml(paragraph(run((name:gsub("^%s+", ""))), {jc = "center"}))) end
  end
  if unknown ~= "" then
    local label = (unknown:find(",", 1, true) and "Unknowns" or "Unknown")
    add(xml(paragraph(run(label .. ": " .. unknown), {jc = "center", bottom = true})))
  end
  if performed ~= "" then add(xml(paragraph(run("Performance Date: " .. long_date(performed)), {jc = "center", bottom = true}))) end
  if submitted ~= "" then add(xml(paragraph(run("Submission Date: " .. long_date(submitted)), {jc = "center", bottom = true}))) end
  add(xml('<w:p><w:r><w:br w:type="page"/></w:r></w:p>'))
  return blocks
end

-- the departmental form: Name / Date Performed, Experiment No. / Group, Title of Experiment
local function form(meta)
  local author = table.concat(meta_list(meta, "author"), ", ")
  local performed = meta_text(meta, "performed")
  local when = numeric_date(performed ~= "" and performed or meta_text(meta, "date"))
  local group = meta_text(meta, "group")
  local function cell(width, content, underline)
    local borders = underline and '<w:tcBorders><w:bottom w:val="single" w:sz="4" w:space="0" w:color="auto"/></w:tcBorders>' or ""
    return string.format('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>%s<w:vAlign w:val="bottom"/></w:tcPr>%s</w:tc>',
      width, borders, content)
  end
  local function p(text, props) return paragraph(text == "" and "" or run(text, props), {}) end
  local function row(cells) return "<w:tr>" .. table.concat(cells) .. "</w:tr>" end
  local widths = {2400, 2700, 1900, 2026}
  local rows = {
    row({cell(widths[1], p("Name:")), cell(widths[2], p(author), true), cell(widths[3], p("Date Performed:")),
         cell(widths[4], p(when), true)}),
    row({cell(widths[1], p("Experiment No.")), cell(widths[2], p(meta_text(meta, "experiment")), true),
         cell(widths[3], p(group ~= "" and "Group:" or "")), cell(widths[4], p(group), group ~= "")}),
  }
  local title_row = string.format('<w:tr><w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/><w:vAlign w:val="bottom"/></w:tcPr>%s</w:tc>' ..
    '<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/><w:gridSpan w:val="3"/><w:tcBorders><w:bottom w:val="single" w:sz="4" w:space="0" w:color="auto"/></w:tcBorders><w:vAlign w:val="bottom"/></w:tcPr>%s</w:tc></w:tr>',
    widths[1], p("Title of Experiment:"), widths[2] + widths[3] + widths[4], p(meta_text(meta, "title")))
  local grid = string.format('<w:tblGrid><w:gridCol w:w="%d"/><w:gridCol w:w="%d"/><w:gridCol w:w="%d"/><w:gridCol w:w="%d"/></w:tblGrid>',
    widths[1], widths[2], widths[3], widths[4])
  return {xml('<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:tblLayout w:type="fixed"/></w:tblPr>', grid,
    table.concat(rows), title_row, "</w:tbl>"), xml(paragraph("", {after = 6}))}
end

---------------------------------------------------------------------------
-- headings and caption paragraphs

local function upper_inlines(inlines)
  return inlines:walk({Str = function(s) return pandoc.Str(pandoc.text.upper(s.text)) end})
end

local function house_headings(doc)
  local count = 0
  return doc:walk({
    Header = function(h)
      if h.level == 1 then
        count = count + 1
        local content = upper_inlines(h.content)
        table.insert(content, 1, pandoc.Str(roman(count) .. ".\u{00A0}\u{00A0}"))
        h.content = content
        return h
      elseif h.level == 2 then
        local text = stringify(h.content)
        if not text:match("[:?]$") then table.insert(h.content, pandoc.Str(":")) end
        return h
      end
    end,
  })
end

local function is_marker(inline, class)
  return inline.t == "Span" and inline.classes:includes(class)
end

-- \LabCaptionBegin{figure} text... \LabCaptionEnd  ->  "Figure N. text" in the template's caption style
local function caption_paragraphs(doc, helpers)
  local counters = {figure = 0, table = 0}
  return doc:walk({
    Para = function(p)
      local first, last = p.content[1], p.content[#p.content]
      if first and last and is_marker(first, "lab-caption-begin") and is_marker(last, "lab-caption-end") then
        local kind = (first.attributes["kind"] or "figure"):lower()
        if kind ~= "table" then kind = "figure" end
        counters[kind] = counters[kind] + 1
        local inlines = {}
        for i = 2, #p.content - 1 do inlines[#inlines + 1] = p.content[i] end
        while #inlines > 0 and (inlines[1].t == "Space" or inlines[1].t == "SoftBreak") do table.remove(inlines, 1) end
        table.insert(inlines, 1, pandoc.Str((kind == "table" and "Table" or "Figure") .. "\u{00A0}" .. counters[kind] .. ".\u{00A0}"))
        local style = (kind == "table") and "Table Caption" or "Image Caption"
        return pandoc.Div({pandoc.Para(inlines)}, pandoc.Attr("", {}, {{"custom-style", style}}))
      end
    end,
  })
end

-- A Pandoc table (nulabreport.lua leaves it alone for Word) as the PDF draws it: booktabs rules with the
-- caption above (the default), or a full grid with the caption below (`tablestyle: grid`), headers in bold.
local function table_blocks(doc)
  local grid = pandoc.utils.stringify(doc.meta.tablestyle or "") == "grid"
  return doc:walk({
    Table = function(t)
      if t.attr.attributes["custom-style"] then return nil end   -- an equation's own table
      for _, row in ipairs(t.head.rows) do
        for _, cell in ipairs(row.cells) do
          for _, block in ipairs(cell.contents) do
            if (block.t == "Plain" or block.t == "Para") and #block.content > 0 then
              block.content = {pandoc.Strong(block.content)}
            end
          end
        end
      end
      local gap = xml(paragraph("", {height = 6}))   -- LaTeX leaves room after a table
      if not grid then
        t.attr.attributes["custom-style"] = "PdfmdBooktabs"
        return {t, gap}
      end
      local caption = t.caption.long
      if #caption == 0 then return {t, gap} end
      t.caption = pandoc.Caption({})
      return {t, pandoc.Div(caption, pandoc.Attr("", {}, {{"custom-style", "Table Caption"}})), gap}
    end,
  })
end

local function tag(prefix)
  return function(args)
    return {pandoc.Strong({pandoc.Str("[" .. prefix .. "\u{00A0}" .. (args[1] or "") .. "]")})}
  end
end

local function marker(class)
  return function(args)
    return {pandoc.Span({}, pandoc.Attr("", {class}, {{"kind", args[1] or "figure"}}))}
  end
end

return {
  name = "nulabreport",
  ignore = {"LabCaptionSkip", "vspace", "FloatBarrier", "clearpage"},
  commands = {
    prelab = tag("pre-lab"),
    inlab = tag("in-lab"),
    LabCaptionBegin = marker("lab-caption-begin"),
    LabCaptionEnd = function() return {pandoc.Span({}, pandoc.Attr("", {"lab-caption-end"}))} end,
  },
  pandoc = function(doc, helpers)
    local preamble = helpers.preamble()
    local options = package_options(preamble)
    local meta = doc.meta
    doc = caption_paragraphs(doc, helpers)
    doc = table_blocks(doc)
    if not (options.latexheadings) then doc = house_headings(doc) end
    local front = {}
    if options.prelab then
      front = {}
    elseif options.titlepage then
      front = cover(meta, preamble, helpers)
    else
      front = form(meta)
    end
    if #front > 0 then
      for _, key in ipairs({"title", "author", "date"}) do doc.meta[key] = nil end
      local blocks = {}
      for _, b in ipairs(front) do blocks[#blocks + 1] = b end
      for _, b in ipairs(doc.blocks) do blocks[#blocks + 1] = b end
      doc.blocks = blocks
    end
    return doc
  end,
}
