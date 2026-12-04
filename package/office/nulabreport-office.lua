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
  if props.tab then ppr = ppr .. string.format('<w:tabs><w:tab w:val="left" w:pos="%d"/></w:tabs>', props.tab) end
  local leading = props.height and string.format(' w:line="%d" w:lineRule="exact"', props.height * 20) or ""
  ppr = ppr .. string.format('<w:spacing w:before="%d" w:after="%d"%s/>',
    (props.before or 0) * 20, (props.after or 0) * 20, leading)
  if props.indent then ppr = ppr .. string.format('<w:ind w:left="%d" w:right="%d"/>', props.indent, props.indent) end
  if props.jc then ppr = ppr .. string.format('<w:jc w:val="%s"/>', props.jc) end
  if props.section then ppr = ppr .. props.section end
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
  -- Pandoc hands a metadata list over as a plain `List` (type "List"), with no `.t == "MetaList"`
  if value.t == "MetaList" or pandoc.utils.type(value) == "List" then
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

-- Port of nulabreport.sty's \__lab_date_parse:N, used by \Lab@termfrom.
-- Parse the WHOLE value, filling missing months/years backwards; the first date
-- decides the term. Slashes and non-date prose are deliberately not recognised.
local function first_date(text)
  if text == "\\today" then
    local now = os.date("*t")
    return now.day, now.month, now.year
  end
  local months = {jan=1, january=1, feb=2, february=2, mar=3, march=3, apr=4, april=4,
    may=5, jun=6, june=6, jul=7, july=7, aug=8, august=8, sep=9, sept=9, september=9,
    oct=10, october=10, nov=11, november=11, dec=12, december=12}
  -- Pandoc's smart reader inserts a no-break space after abbreviations such as Aug.
  text = pandoc.text.lower(text):gsub("\u{00A0}", " "):gsub("–", "-")
  for _, suffix in ipairs({"st", "nd", "rd", "th"}) do
    text = text:gsub("(%d)" .. suffix .. "%f[%W]", "%1")
  end
  text = text:gsub("(%a+%.?)%s+(%d%d?)%s*,%s*(%d%d%d%d)", function(m, d, y)
    return months[m:gsub("%.$", "")] and (d .. " " .. m .. " " .. y) or (m .. " " .. d .. ", " .. y)
  end)
  local dates, range = {}, false
  local function fill(key, value)
    for _, date in ipairs(dates) do if not date[key] then date[key] = value end end
  end
  local function push(d, m, y)
    dates[#dates + 1] = {d=tonumber(d), m=tonumber(m), y=tonumber(y)}
    if m then fill("m", tonumber(m)) end
    if y then fill("y", tonumber(y)) end
    range = false
  end
  while text ~= "" do
    local gap = text:match("^[%s,&]+") or text:match("^and")
    if gap then text = text:sub(#gap + 1)
    else
      local token, d, m, y
      token, d, m, y = text:match("^((%d%d?)%.(%d%d?)%.(%d%d%d%d))")
      if not token then
        token, y, m, d = text:match("^((%d%d%d%d)%-(%d%d?)%-(%d%d?))")
      end
      if not token then token, d, m, y = text:match("^((%d%d?)%-(%d%d?)%-(%d%d%d%d))") end
      if not token then token, d, m = text:match("^((%d%d?)%.(%d%d?))") end
      if token then push(d, m, y)
      else
        token = text:match("^%d%d%d%d")
        if token then
          local missing = false
          for _, date in ipairs(dates) do if not date.y then missing = true end end
          if not missing then return nil end
          fill("y", tonumber(token))
        else
          token = text:match("^%d%d?")
          if token then push(token)
          elseif text:sub(1, 1) == "-" then
            if range or #dates == 0 then return nil end
            token, range = "-", true
          else
            local month
            for name, number in pairs(months) do
              local found = text:match("^" .. name .. "%.?")
              if found and (not token or #found > #token) then token, month = found, number end
            end
            if not month then return nil end
            local missing = false
            for _, date in ipairs(dates) do if not date.m then missing = true end end
            if not missing then return nil end
            fill("m", month)
          end
        end
      end
      text = text:sub(#token + 1)
    end
  end
  if range or #dates == 0 then return nil end
  for _, date in ipairs(dates) do
    if not date.m or not date.y or date.d < 1 or date.d > 31 or date.m < 1 or date.m > 12 then return nil end
  end
  return dates[1].d, dates[1].m, dates[1].y
end

local function biochem_running_head(meta, preamble, helpers)
  local course = meta.course ~= nil and meta_text(meta, "course") or plain(macro(preamble, "LabCourse"))
  if course == "" then course = "CHEM341L" end  -- \LabBiochemCourseDefault
  local term = meta_text(meta, "term")
  if term == "" then
    local date = meta_text(meta, "performed")
    if date == "" then date = meta.date ~= nil and meta_text(meta, "date") or "\\today" end
    local d, m, y = first_date(date)
    if d then
      -- Registrar-calendar break midpoints; same measured boundaries as \Lab@termfrom.
      local md = 100 * m + d
      if md >= 1226 then term = "Spring " .. (y + 1)
      elseif md >= 805 then term = "Fall " .. y
      elseif md >= 520 then term = "Summer " .. y
      else term = "Spring " .. y end
    else
      helpers.warn("the term cannot be worked out from `" .. date .. "'; set `term:'")
    end
  end
  meta["nulab-running-head"] = pandoc.MetaString(course .. (term ~= "" and (" " .. term) or ""))
  -- Word names the requested font; availability/substitution is the reader's font system's job.
  if meta_text(meta, "headfont") == "" then meta.headfont = pandoc.MetaString("Algerian") end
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
  -- both spellings fill \LabUnknown in the PDF (latex-keys in nulabreport.kit), `unknowns` after `unknown`: so `unknowns` wins
  local unknown = meta_text(meta, "unknowns")
  if unknown == "" then unknown = meta_text(meta, "unknown") end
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

-- The PHYS161 reference's A4 dimensions and 1 in margins, in twips.
local PHYS_PAGE_WIDTH, PHYS_PAGE_HEIGHT, PHYS_MARGIN = 11906, 16838, 1440

local function phys_cover_end(word)
  -- The v1.34.9 LaTeX cover's university line starts at 169.11 PDF points on
  -- the PHYS161 sample (pdftotext -bbox). Word has no stretch to balance the
  -- block with, so the first Word line box gets that page origin.
  local top = word and PHYS_MARGIN or 3382
  local edges = {}
  for _, edge in ipairs({"top", "left", "bottom", "right"}) do
    -- Same half-point rule and 24 pt page-edge inset as the PHYS161 reference.
    edges[#edges + 1] = string.format('<w:%s w:val="nil" w:sz="4" w:space="24" w:color="000000"/>', edge)
  end
  local section = string.format(
    '<w:sectPr><w:type w:val="nextPage"/><w:pgSz w:w="%d" w:h="%d"/>' ..
    '<w:pgMar w:top="%d" w:right="%d" w:bottom="%d" w:left="%d" w:header="0" w:footer="0" w:gutter="0"/>' ..
    '<w:pgBorders w:offsetFrom="page">%s</w:pgBorders><w:vAlign w:val="%s"/></w:sectPr>',
    PHYS_PAGE_WIDTH, PHYS_PAGE_HEIGHT, top, PHYS_MARGIN, PHYS_MARGIN, PHYS_MARGIN,
    table.concat(edges), word and "center" or "top")
  -- The section break needs a paragraph. Use the minimum nonzero line height
  -- (one twip) so the empty paragraph scarcely affects vertical centring.
  return xml(paragraph("", {height = 1 / 20, section = section}))
end

local function phys_date_table(dates)
  local width = PHYS_PAGE_WIDTH - 2 * PHYS_MARGIN
  -- An editable floating table sits on the lower text margin, with no cell
  -- padding. The PDF date baselines are 11.96 pt apart (10 pt article).
  return xml(string.format(
    '<w:tbl><w:tblPr><w:tblpPr w:horzAnchor="margin" w:vertAnchor="margin" w:tblpXSpec="center" w:tblpYSpec="bottom"/>' ..
    '<w:tblW w:w="%d" w:type="dxa"/><w:tblLayout w:type="fixed"/>' ..
    '<w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="0" w:type="dxa"/>' ..
    '<w:bottom w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar></w:tblPr>' ..
    '<w:tblGrid><w:gridCol w:w="%d"/></w:tblGrid><w:tr><w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>' ..
    '</w:tcPr>%s</w:tc></w:tr></w:tbl>', width, width, width, table.concat(dates)))
end

-- PHYS161 reports shown by the author, 2026-11-25. The cover uses the PDF's
-- article type scale and existing NU mark (0.88 in high).
local function phys_cover(meta, preamble, word)
  local function field(key, name)
    local value = meta_text(meta, key)
    return value ~= "" and value or plain(macro(preamble, name))
  end
  local function slash_date(value)
    if value == "\\today" then return os.date("%d/%m/%Y") end
    local day, month, year = value:match("^(%d%d?)[./%-](%d%d?)[./%-](%d%d%d%d)$")
    if not day then year, month, day = value:match("^(%d%d%d%d)%-(%d%d?)%-(%d%d?)$") end
    if day then return string.format("%02d/%02d/%d", tonumber(day), tonumber(month), tonumber(year)) end
    return value
  end

  local title = meta_text(meta, "title")
  local experiment = field("experiment", "LabExperiment")
  local course, section = field("course", "LabCourse"), field("section", "LabSection")
  local authors = meta_list(meta, "author")
  local submitted = slash_date(meta_text(meta, "date"))
  local blocks = {}
  local function line(text, face, layout)
    layout = layout or {}
    layout.jc = "center"
    blocks[#blocks + 1] = xml(paragraph(run(text, face), layout))
  end
  local bold = {bold = true}
  local title_face = {bold = true, size = 17}
  if not word then
    line("Nazarbayev University", {bold = true, size = 14})
    line("School of Sciences and Humanities", {bold = true, size = 12}, {after = 12})
  end
  -- pdfmd 3.34.432 and later pass its private settings as writer variables, never as document metadata (a
  -- document must not be able to name the profile); older pdfmd put them in the metadata.
  local variables = PANDOC_WRITER_OPTIONS and PANDOC_WRITER_OPTIONS.variables
  local profile = variables and variables["pdfmd-office-profile"] and tostring(variables["pdfmd-office-profile"])
    or stringify(meta["pdfmd-office-profile"] or "")
  if profile ~= "" then
    local logo = pandoc.path.join({pandoc.path.directory(profile), "nulabreport-logo-black.png"})
    local image = pandoc.Image({}, logo, "", pandoc.Attr("", {}, {height = "0.88in"}))
    blocks[#blocks + 1] = pandoc.Div({pandoc.Para({image})}, pandoc.Attr("", {}, {["custom-style"] = "PdfmdCentered"}))
  end

  if word then
    line("Laboratory Report " .. experiment, title_face, {before = 12, after = 6})
    line(title, {bold = true, size = 14}, {after = 12})
    if section ~= "" then line("Section " .. section, nil, {after = 6}) end
    for _, author in ipairs(authors) do line(author) end
    if submitted ~= "" then line(submitted, nil, {before = 12}) end
  else
    local course_line = course .. (course ~= "" and section ~= "" and "; " or "") .. section
    if course_line ~= "" then line(course_line, nil, {before = 12, after = 12}) end
    line("LABORATORY REPORT " .. experiment, title_face, {rule = "top", before = 6, after = 6})
    line(title, {bold = true, size = 12}, {rule = "bottom", after = 12})
    if #authors > 0 then line("Student Name", bold) end
    for index, author in ipairs(authors) do line(index .. ". " .. author) end
    local instructor = field("instructor", "LabInstructor")
    if instructor ~= "" then line("LA in charge: " .. instructor, nil, {before = 12}) end
    local performed = slash_date(field("performed", "LabPerformed"))
    local dates = {}
    local date_layout = {jc = "center", height = 12}
    if performed ~= "" then
      dates[#dates + 1] = paragraph(run("Performance Date : " .. performed, bold), date_layout)
    end
    if submitted ~= "" then
      dates[#dates + 1] = paragraph(run("Submission Date : " .. submitted, bold), date_layout)
    end
    if #dates > 0 then blocks[#blocks + 1] = phys_date_table(dates) end
  end
  blocks[#blocks + 1] = phys_cover_end(word)
  return blocks
end

-- the departmental form: Name / Date Performed, Experiment No. / Group, Title of Experiment
local function form(meta)
  local author = table.concat(meta_list(meta, "author"), ", ")
  local performed = meta_text(meta, "performed")
  local when = numeric_date(performed ~= "" and performed or meta_text(meta, "date"))
  local group = meta_text(meta, "group")
  local function cell(width, content, underline, span)
    local borders = underline and '<w:tcBorders><w:bottom w:val="single" w:sz="4" w:space="0" w:color="auto"/></w:tcBorders>' or ""
    return string.format('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>%s%s<w:vAlign w:val="bottom"/></w:tcPr>%s</w:tc>',
      width, span and string.format('<w:gridSpan w:val="%d"/>', span) or "", borders, content)
  end
  local function p(text, props, ppr) return paragraph(text == "" and "" or run(text, props), ppr or {}) end
  local function row(cells) return "<w:tr>" .. table.concat(cells) .. "</w:tr>" end
  -- the grid of the LaTeX form (nulabreport.sty, \LabTitleBlock): label | Experiment No. value | rest of the
  -- Name value | gap | "Date Performed:" | its value. The Experiment number's rule is as short as there, the
  -- Name and Title rules as long, and the title label spans the first two columns like its wider box.
  local widths = {1829, 691, 2261, 893, 1915, 1440}
  local name_value = widths[2] + widths[3]
  local rows = {
    row({cell(widths[1], p("Name:")), cell(name_value, p(author), true, 2), cell(widths[4], p("")),
         cell(widths[5], p("Date Performed:")), cell(widths[6], p(when), true)}),
    row({cell(widths[1], p("Experiment No.")), cell(widths[2], p(meta_text(meta, "experiment"), nil, {jc = "center"}), true),
         cell(widths[3], p("")), cell(widths[4], p("")),
         cell(widths[5], p(group ~= "" and "Group:" or "")), cell(widths[6], p(group), group ~= "")}),
    row({cell(widths[1] + widths[2], p("Title of Experiment:"), false, 2),
         cell(widths[3] + widths[4] + widths[5] + widths[6], p(meta_text(meta, "title")), true, 4)}),
  }
  local grid = "<w:tblGrid>"
  for _, width in ipairs(widths) do grid = grid .. string.format('<w:gridCol w:w="%d"/>', width) end
  grid = grid .. "</w:tblGrid>"
  return {xml('<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:tblLayout w:type="fixed"/></w:tblPr>', grid,
    table.concat(rows), "</w:tbl>"), xml(paragraph("", {after = 6}))}
end

-- the `biochem` form (nulabreport.sty, \LabBiochemTitleBlock): a centred bold underlined title, ONE line with the name at the
-- left margin and the student ID from `\LabBiochemIDpos` (0.63) of the text width, both bold, "Date performed" under it
-- when `performed:` is set, and a rule under the last line. No logo, no cover, no Experiment No. or Group fields.
local BIOCHEM_ID_POS = 0.63        -- \LabBiochemIDpos of nulabreport.sty (measured on the Word reports)
local TEXT_WIDTH = 9026            -- twips, the template's text width (the same figure as the cover's framePr)
local function biochem_form(meta, helpers)
  local authors = table.concat(meta_list(meta, "author"), ", ")
  local id = meta_text(meta, "studentid")
  if id == "" then id = meta_text(meta, "id") end
  if id == "" then
    helpers.warn("biochem needs a student ID: add `studentid: \"...\"' to the front matter")
  end
  local performed = meta_text(meta, "performed")
  local subtitle = meta_text(meta, "subtitle")
  local blocks = {}
  local function add(raw) blocks[#blocks + 1] = xml(raw) end
  add(paragraph(run(meta_text(meta, "title"), {bold = true, underline = true, size = 14}), {jc = "center", after = 4}))
  if subtitle ~= "" then add(paragraph(run(subtitle, {size = 12}), {jc = "center", after = 4})) end
  local has_performed = performed ~= ""
  local line = paragraph({run("Name: " .. authors, {bold = true}), '<w:r><w:tab/></w:r>', run("ID: " .. id, {bold = true})},
    {before = 6, after = has_performed and 2 or 6, rule = (not has_performed) and "bottom" or nil,
     tab = math.floor(TEXT_WIDTH * BIOCHEM_ID_POS + 0.5)})
  blocks[#blocks + 1] = xml(line)
  if has_performed then
    add(paragraph(run("Date performed: " .. long_date(performed), {bold = true}), {after = 6, rule = "bottom"}))
  end
  return blocks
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

-- `biochem` numbers its own headings, arabic: "1.  INTRODUCTION", "1.1 Theory:" (nulabreport.sty,
-- \Lab@headings@biochem). A heading the author numbered by hand ("1. Introduction") is left as typed, not numbered twice.
local function biochem_headings(doc)
  local section, subsection = 0, 0
  local function typed(content) return stringify(content):match("^%s*%d+[%.%d]*[%.%)]?%s") ~= nil end
  return doc:walk({
    Header = function(h)
      if h.level == 1 then
        section, subsection = section + 1, 0
        local content = upper_inlines(h.content)
        if not typed(h.content) then table.insert(content, 1, pandoc.Str(section .. ".\u{00A0}\u{00A0}")) end
        h.content = content
        return h
      elseif h.level == 2 then
        subsection = subsection + 1
        local text = stringify(h.content)
        if not text:match("[:?]$") then table.insert(h.content, pandoc.Str(":")) end
        if not typed(h.content) then table.insert(h.content, 1, pandoc.Str(section .. "." .. subsection .. "\u{00A0}")) end
        return h
      end
    end,
  })
end

local function phys_headings(doc)
  local counters = {0, 0, 0}
  return doc:walk({
    Header = function(h)
      if h.level > #counters or h.classes:includes("unnumbered") then return end
      counters[h.level] = counters[h.level] + 1
      for level = h.level + 1, #counters do counters[level] = 0 end
      h.content:insert(1, pandoc.Str(table.concat(counters, ".", 1, h.level) .. "\u{00A0}"))
      return h
    end,
  })
end

local function is_marker(inline, class)
  return inline.t == "Span" and inline.classes:includes(class)
end

-- The figure and table numbers, all sources together and in document order. pdfmd has numbered the native tables, the
-- figures and the chemicals tables already (from LaTeX's own numbers where it has them: `helpers.labels()`); this
-- pass walks the document once, top-down, and
--   * numbers each `\LabCaptionBegin{figure|table} text... \LabCaptionEnd` paragraph ("Figure N. text" in the
--     template's caption style) from the label inside it, or else as the next number of its kind, and
--   * numbers the native captions again the same way, so a standalone caption in between moves the later ones on
--     instead of repeating a number (a caption pdfmd left alone for pandoc-crossref only moves the count).
-- Where LaTeX gave a number (the report's .aux), that number is the one printed, as in number_caption of pdfmd.
local function caption_paragraphs(doc, helpers)
  local known = helpers.labels()
  local counters = {figure = 0, table = 0}
  local function label_in(blocks, inlines)
    local found
    pandoc.Blocks(blocks or {pandoc.Plain(inlines or {})}):walk({Span = function(span)
      if not found and span.classes:includes("pdfmd-anchor") then found = span.identifier end
    end})
    return found or ""
  end
  local function number_of(kind, identifier)
    local entry = identifier ~= "" and known[identifier] or nil
    local number
    if entry and entry.num and entry.num ~= "" then
      number = entry.num
      counters[kind] = tonumber(number) or counters[kind] + 1
    else
      counters[kind] = counters[kind] + 1
      number = tostring(counters[kind])
    end
    return number
  end
  -- a numbered native caption: its first inline is pdfmd's "Table\u{00A0}3. " (or pandoc-crossref's own, kept)
  local function native(el, kind)
    local caption = el.caption
    if not caption or not caption.long or #caption.long == 0 then return nil end
    local first = caption.long[1]
    if first.t ~= "Plain" and first.t ~= "Para" then return nil end
    local changed = false
    local title = (kind == "table") and "Table" or "Figure"
    local lead = first.content[1]
    local identifier = el.identifier or (el.attr and el.attr.identifier) or ""
    if identifier == "" then identifier = label_in(caption.long) end
    local text = lead and lead.t == "Str" and lead.text or ""
    local label, _, sep = text:match("^(%a+)\u{00A0}(%d+)(.*)$")
    if label == title and sep then
      first.content[1] = pandoc.Str(title .. "\u{00A0}" .. number_of(kind, identifier) .. sep)
      changed = true
    elseif identifier:match(kind == "figure" and "^fig:" or "^tbl:") then
      local own = stringify(first.content):gsub("\u{00A0}", " ")
      local number = own:match("^" .. title .. "%s*(%d+)")
      if number then counters[kind] = tonumber(number) end     -- numbered by pandoc-crossref: counted, not changed
    end
    return changed and el or nil
  end
  return doc:walk({
    traverse = "topdown",
    Table = function(t) return native(t, "table") end,
    Figure = function(f) return native(f, "figure") end,
    Para = function(p)
      local first, last = p.content[1], p.content[#p.content]
      if first and last and is_marker(first, "lab-caption-begin") and is_marker(last, "lab-caption-end") then
        local kind = (first.attributes["kind"] or "figure"):lower()
        if kind ~= "table" then kind = "figure" end
        local inlines = {}
        for i = 2, #p.content - 1 do inlines[#inlines + 1] = p.content[i] end
        while #inlines > 0 and (inlines[1].t == "Space" or inlines[1].t == "SoftBreak") do table.remove(inlines, 1) end
        while #inlines > 0 and (inlines[#inlines].t == "Space" or inlines[#inlines].t == "SoftBreak") do
          table.remove(inlines)
        end
        local number = number_of(kind, label_in(nil, inlines))
        table.insert(inlines, 1, pandoc.Str((kind == "table" and "Table" or "Figure") .. "\u{00A0}" .. number .. ".\u{00A0}"))
        local style = (kind == "table") and "Table Caption" or "Image Caption"
        return pandoc.Div({pandoc.Para(inlines)}, pandoc.Attr("", {}, {{"custom-style", style}}))
      end
    end,
  })
end

---------------------------------------------------------------------------
-- \chemicals{id, id[form]}{Caption}: the compound table, native and editable, from the same library the PDF uses
-- (\DeclareChemical entries of chemicals.tex, \input by the preamble), the house widths and a grid.

-- nulabreport.sty's column type Q is .150 .068 .066 .078 .082 .155 .120 .281 of the width LaTeX leaves for text
-- (the text width less the cell padding and rules, about .886 of it); a Word column is that plus its own padding.
-- Compound is .012 wider (Times is wider than the PDF's font and "Phenolphthalein" must fit), Hazards .012 narrower.
local CHEM_WIDTHS = {}
for i, fraction in ipairs({0.162, 0.068, 0.066, 0.078, 0.082, 0.155, 0.120, 0.269}) do
  CHEM_WIDTHS[i] = fraction * 0.886 + 0.0133
end
local CHEM_HEADER = {{"Compound"}, {"MM,", "g/mol"}, {"m.p.,", "\u{00B0}C"}, {"b.p.,", "\u{00B0}C"},
                     {"Dens-", "ity,", "g/mL"}, {"Solubility", "in water"}, {"Flamma-", "bility"}, {"Toxicity,", "Hazards"}}

-- the top-level pieces of `text` between `separator` (commas outside braces and square brackets)
local function split_top(text, separator, helpers)
  local parts, depth, start = {}, 0, 1
  local i = 1
  while i <= #text do
    local c = text:sub(i, i)
    if c == "\\" then i = i + 1
    elseif c == "{" or c == "[" then depth = depth + 1
    elseif c == "}" or c == "]" then depth = depth - 1
    elseif c == separator and depth == 0 then
      parts[#parts + 1] = helpers.trim(text:sub(start, i - 1))
      start = i + 1
    end
    i = i + 1
  end
  parts[#parts + 1] = helpers.trim(text:sub(start))
  return parts
end

local function uncomment(text)
  return (text:gsub("\n[ \t]*%%[^\n]*", "\n"):gsub("^[ \t]*%%[^\n]*\n", ""):gsub("([^\\])%%[^\n]*", "%1"))
end

local library
local function chemical_library(helpers)
  if library then return library end
  library = {}
  local seen = {}
  local function scan(text, depth)
    text = uncomment(text)
    local position = 1
    while true do
      local at = text:find("\\DeclareChemical%s*{", position)
      if not at then break end
      local key, after = helpers.group(text, at)
      local body, finished = helpers.group(text, after or 1)
      if not key or not body then break end
      local fields = {}
      for _, item in ipairs(split_top(body, ",", helpers)) do
        local name, value = item:match("^(%a+)%s*=%s*(.*)$")
        if name then
          local inner = value:match("^{(.*)}$")
          fields[name] = helpers.trim(inner or value)
        end
      end
      library[helpers.trim(key)] = fields
      position = finished
    end
    if depth < 3 then
      for name in text:gmatch("\\input%s*{([^}]+)}") do
        if not seen[name] then
          seen[name] = true
          local content = helpers.read_file(name)
          if content then scan(content, depth + 1) end
        end
      end
    end
  end
  scan(helpers.preamble(), 0)
  if next(library) == nil then
    local content = helpers.read_file("chemicals")
    if content then scan(content, 1) end
  end
  return library
end

local function chemicals_table(args, helpers)
  local ids, caption = args[1], args[2]
  if not ids or not caption then return nil end
  local compounds = chemical_library(helpers)
  if next(compounds) == nil then return nil end    -- no library found: the PDF's own table is drawn instead
  local function cell(inlines, bold, span)
    if bold then inlines = {pandoc.Strong(inlines)} end
    return pandoc.Cell({pandoc.Div({pandoc.Para(inlines)}, pandoc.Attr("", {}, {{"custom-style", "PdfmdSmall"}}))},
      pandoc.AlignDefault, 1, span or 1)
  end
  local function text_cell(tex, span)
    local inlines = tex ~= "" and (helpers.inlines(tex) or {pandoc.Str(tex)}) or {}
    return cell(inlines, false, span)
  end
  local head = {}
  for _, lines in ipairs(CHEM_HEADER) do
    local inlines = {}
    for n, line in ipairs(lines) do
      if n > 1 then inlines[#inlines + 1] = pandoc.LineBreak() end
      inlines[#inlines + 1] = pandoc.Str(line)
    end
    head[#head + 1] = cell(inlines, true)
  end
  local rows = {}
  for _, item in ipairs(split_top(ids, ",", helpers)) do
    local key, form = item:match("^([^%[]+)%[(.*)%]$")
    key = helpers.trim(key or item)
    local entry = compounds[key]
    if key ~= "" then
      if not entry then
        helpers.warn("unknown chemical `" .. key .. "' (declare it with \\DeclareChemical in chemicals.tex)")
        local cells = {cell({pandoc.Strong({pandoc.Str("?? unknown chemical `" .. key .. "'")})}, false, 1)}
        for _ = 2, 8 do cells[#cells + 1] = cell({}, false, 1) end
        rows[#rows + 1] = pandoc.Row(cells)
      else
        local name = helpers.inlines(entry.name or key) or {pandoc.Str(entry.name or key)}
        if form and form ~= "" then
          name = {table.unpack(name)}
          name[#name + 1] = pandoc.LineBreak()
          for _, inline in ipairs(helpers.inlines(form) or {pandoc.Str(form)}) do name[#name + 1] = inline end
        end
        local cells = {cell(name, false), text_cell(entry.mm or "")}
        if entry.mpbp and entry.mpbp ~= "" then
          cells[#cells + 1] = text_cell(entry.mpbp, 2)
        else
          cells[#cells + 1] = text_cell(entry.mp or "")
          cells[#cells + 1] = text_cell(entry.bp or "")
        end
        for _, field in ipairs({"density", "solubility", "flammability", "hazards"}) do
          cells[#cells + 1] = text_cell(entry[field] or "")
        end
        rows[#rows + 1] = pandoc.Row(cells)
      end
    end
  end
  local label = caption:match("\\label%s*{([^}]*)}") or ""
  local words = helpers.inlines((caption:gsub("\\label%s*{[^}]*}", ""))) or {pandoc.Str(caption)}
  local specs = {}
  for _, width in ipairs(CHEM_WIDTHS) do specs[#specs + 1] = {pandoc.AlignLeft, width} end
  local tbl = pandoc.Table(pandoc.Caption({pandoc.Plain(words)}), specs, pandoc.TableHead({pandoc.Row(head)}),
    {pandoc.TableBody(rows)}, pandoc.TableFoot({}), pandoc.Attr(label, {"lab-grid"}))
  return {helpers.number_caption(tbl, "table") or tbl}
end

-- A Pandoc table (nulabreport.lua leaves it alone for Word) as the PDF draws it: booktabs rules with the
-- caption above (the default), or a full grid with the caption below (`tablestyle: grid`), headers in bold.
local function table_blocks(doc)
  local grid = pandoc.utils.stringify(doc.meta.tablestyle or "") == "grid"
  return doc:walk({
    Table = function(t)
      local chemicals = t.classes:includes("lab-grid")            -- the chemicals table is always a grid
      if t.attr.attributes["custom-style"] and not chemicals then return nil end   -- an equation's own table
      local ruled = grid or chemicals
      for _, row in ipairs(t.head.rows) do
        if chemicals then break end
        for _, cell in ipairs(row.cells) do
          for _, block in ipairs(cell.contents) do
            if (block.t == "Plain" or block.t == "Para") and #block.content > 0 then
              block.content = {pandoc.Strong(block.content)}
            end
          end
        end
      end
      local gap = xml(paragraph("", {height = 6}))   -- LaTeX leaves room after a table
      if not ruled then
        t.attr.attributes["custom-style"] = "PdfmdBooktabs"
        return {t, gap}
      end
      t.attr.attributes["custom-style"] = "PdfmdGrid"            -- ruled all round, tight padding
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
    chemicals = function(args, raw, helpers) return chemicals_table(args, helpers) end,
    prelab = tag("pre-lab"),
    inlab = tag("in-lab"),
    LabCaptionBegin = marker("lab-caption-begin"),
    LabCaptionEnd = function() return {pandoc.Span({}, pandoc.Attr("", {"lab-caption-end"}))} end,
  },
  pandoc = function(doc, helpers)
    local preamble = helpers.preamble()
    local options = package_options(preamble)
    local meta = doc.meta
    local phys = options.phys or meta_text(meta, "nulab-phys") == "true"
    local look = meta_text(meta, "look")
    local word = look == "word"
    if phys then
      if look ~= "" and look ~= "latex" and not word then helpers.warn("PHYS161 look must be latex or word") end
      meta["nulab-phys-font"] = pandoc.MetaString(word and "Times New Roman" or "Latin Modern Roman")
      meta["nulab-phys-border"] = pandoc.MetaString(word and "single" or "nil")
      doc.meta = meta
    end
    doc = caption_paragraphs(doc, helpers)
    doc = table_blocks(doc)
    -- Capture date before the form/partial-build code removes Pandoc's title metadata.
    if options.biochem then biochem_running_head(doc.meta, preamble, helpers) end
    if phys then doc = phys_headings(doc)
    elseif options.biochem then doc = biochem_headings(doc)
    elseif not options.latexheadings then doc = house_headings(doc) end
    local front = {}
    -- a partial build (`report#results`) has no cover, as in the PDF: `partial-title: true` brings it back
    local partial = meta_text(meta, "pdfmd-partial") == "true" and meta_text(meta, "partial-title") ~= "true"
    if partial then
      for _, key in ipairs({"title", "author", "date"}) do doc.meta[key] = nil end
    elseif phys and meta_text(meta, "title") ~= "" then
      front = phys_cover(meta, preamble, word)
    elseif phys or options.prelab then
      front = {}
    elseif options.titlepage then
      front = cover(meta, preamble, helpers)
    elseif options.biochem then
      front = biochem_form(meta, helpers)
    else
      front = form(meta)
    end
    if #front > 0 then
      for _, key in ipairs({"title", "author", "date", options.biochem and "subtitle" or "title"}) do doc.meta[key] = nil end
      local blocks = {}
      for _, b in ipairs(front) do blocks[#blocks + 1] = b end
      for _, b in ipairs(doc.blocks) do blocks[#blocks + 1] = b end
      doc.blocks = blocks
    end
    return doc
  end,
}
