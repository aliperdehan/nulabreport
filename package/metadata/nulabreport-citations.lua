-- Lift Pandoc citation spans out of TeX caption arguments before citeproc.
-- nulabreport.lua restores the raw block after citeproc resolves the spans.
local CAPTION_COMMANDS = {chemicals = true, prelabphysical = true, prelabhazards = true}
local LITERAL_ENVIRONMENTS = {
  verbatim = true, ['verbatim*'] = true, Verbatim = true, lstlisting = true, minted = true,
}

local function control(text, pos)
  local name, next_pos = text:match('^\\([%a@]+)()', pos)
  if name == 'verb' then
    if text:sub(next_pos, next_pos) == '*' then next_pos = next_pos + 1 end
    local delimiter = text:sub(next_pos, next_pos)
    local close = delimiter ~= '' and text:find(delimiter, next_pos + 1, true)
    if close then return name, close + 1 end
  end
  return name, next_pos or pos + 2
end

local function after_comment(text, pos)
  return (text:find('\n', pos, true) or #text) + 1
end

-- Return the opening and closing braces of one TeX argument. Control
-- symbols such as \{ and braces inside TeX comments do not affect depth.
local function argument(text, pos)
  repeat
    pos = text:match('^%s*()', pos)
    if text:sub(pos, pos) ~= '%' then break end
    pos = after_comment(text, pos)
  until pos > #text
  if text:sub(pos, pos) ~= '{' then return end

  local start, depth = pos, 1
  pos = pos + 1
  while pos <= #text do
    local char = text:sub(pos, pos)
    if char == '\\' then
      local _, next_pos = control(text, pos)
      pos = next_pos
    elseif char == '%' then
      pos = after_comment(text, pos)
    else
      if char == '{' then depth = depth + 1 end
      if char == '}' then depth = depth - 1 end
      if depth == 0 then return start, pos end
      pos = pos + 1
    end
  end
end

local function caption_citations(raw, first, last, spans)
  local text, pos = raw.text, first
  while pos <= last do
    local char = text:sub(pos, pos)
    if char == '\\' then
      local _, next_pos = control(text, pos)
      pos = next_pos
    elseif char == '%' then
      pos = after_comment(text, pos)
    else
      if char == '[' then
        local bracketed = text:match('^%b[]', pos)
        if bracketed and pos + #bracketed - 1 <= last and bracketed:find('@', 1, true) then
          local blocks = pandoc.read(bracketed, 'markdown').blocks
          local inlines = #blocks == 1 and blocks[1].t == 'Para' and blocks[1].content
          if inlines and #inlines == 1 and inlines[1].t == 'Cite' then
            -- Citeproc replaces the display text. If it is disabled, keep the original TeX.
            local cite = pandoc.Cite({pandoc.RawInline(raw.format, bracketed)}, inlines[1].citations)
            spans[#spans + 1] = {first = pos, last = pos + #bracketed - 1, inlines = {cite}}
            pos = pos + #bracketed - 1
          end
        end
      end
      pos = pos + 1
    end
  end
end

-- Keep uninterpreted TeX byte for byte and offer the selected Markdown
-- fragments to citeproc in source order. A future \md argument can stage
-- its parsed inlines here as well.
local function stage(raw, spans)
  if #spans == 0 then return end
  local inlines = pandoc.Inlines({})
  local pos = 1
  for _, span in ipairs(spans) do
    -- A Markdown space lets citeproc close up a superscript citation as in a pipe-table caption.
    local prefix, space = raw.text:sub(pos, span.first - 1):gsub(' $', '')
    inlines:insert(pandoc.RawInline(raw.format, prefix))
    if space > 0 then inlines:insert(pandoc.Space()) end
    inlines:extend(span.inlines)
    pos = span.last + 1
  end
  inlines:insert(pandoc.RawInline(raw.format, raw.text:sub(pos)))
  return pandoc.Div({pandoc.Plain(inlines)}, {class = 'nulab-tex-with-citations'})
end

local function lift_captions(raw)
  if raw.format ~= 'latex' and raw.format ~= 'tex' then return end
  local text, spans = raw.text, {}
  if not text:find('@', 1, true) then return end
  local pos, depth = 1, 0
  while pos <= #text do
    local char = text:sub(pos, pos)
    if char == '\\' then
      local name, next_pos = control(text, pos)
      pos = next_pos
      if depth == 0 and CAPTION_COMMANDS[name] then
        local _, keys_end = argument(text, pos)
        local first, last
        if keys_end then first, last = argument(text, keys_end + 1) end
        if last then
          caption_citations(raw, first + 1, last - 1, spans)
          pos = last + 1
        end
      elseif depth == 0 and name == 'begin' then
        local first, last = argument(text, pos)
        local environment = first and text:sub(first + 1, last - 1)
        if LITERAL_ENVIRONMENTS[environment] then
          local _, close = text:find('\\end{' .. environment .. '}', last + 1, true)
          pos = (close or #text) + 1
        end
      end
    elseif char == '%' then
      pos = after_comment(text, pos)
    else
      if char == '{' then depth = depth + 1 end
      if char == '}' then depth = depth - 1 end
      pos = pos + 1
    end
  end
  return stage(raw, spans)
end

if FORMAT == 'latex' or FORMAT == 'beamer' then
  return {{RawBlock = lift_captions}}
end
return {}
