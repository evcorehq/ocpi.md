-- Adapt the document that Pandoc reads from DocBook to Markdown on GitHub:
-- an internal link points at the anchor of its heading, because the ids of the
-- source do not exist in Markdown; an image points at spec.d/; a note is a
-- quote, and a figure is an image with its caption, so that neither needs HTML.
local slugs, used, prefix = {}, {}, ""

local function slug(inlines)
  local base = pandoc.text.lower(pandoc.utils.stringify(inlines))
  base = base:gsub("[%c%p]", function(c)
    return (c == "-" or c == "_") and c or ""
  end):gsub("%s", "-")
  local count = used[base] or 0
  used[base] = count + 1
  return count > 0 and base .. "-" .. count or base
end

return {
  {
    Pandoc = function(doc)
      prefix = pandoc.utils.stringify(doc.meta.images or "")
      doc:walk({
        traverse = "topdown",
        Header = function(header)
          slugs[header.identifier] = slug(header.content)
        end,
      })
    end,
  },
  {
    Link = function(link)
      local id = link.target:match("^#(.+)$")
      if id and slugs[id] then
        link.target = "#" .. slugs[id]
      end
      return link
    end,
    Div = function(div)
      if div.classes:includes("note") then
        local label = pandoc.Strong("NOTE:")
        local first = div.content[1]
        if first and (first.t == "Para" or first.t == "Plain") then
          first.content = pandoc.List({ label, pandoc.Space() }) .. first.content
        else
          div.content:insert(1, pandoc.Para({ label }))
        end
        return pandoc.BlockQuote(div.content)
      end
    end,
    Image = function(image)
      image.attributes, image.title = {}, ""
      if not image.src:match("^%a+:") then
        image.src = prefix .. image.src
      end
      return image
    end,
  },
  {
    -- Pandoc does not escape "|" in code, and it would end the table cell.
    Table = function(table)
      return table:walk({
        Code = function(code)
          if code.text:find("|", 1, true) then
            local text = code.text:gsub("&", "&amp;"):gsub("<", "&lt;")
            text = text:gsub("|", "&#124;")
            return pandoc.RawInline("html", "<code>" .. text .. "</code>")
          end
        end,
      })
    end,
    Figure = function(figure)
      local blocks = figure.content
      for _, block in ipairs(figure.caption.long) do
        blocks:insert(pandoc.Para({ pandoc.Emph(block.content) }))
      end
      return blocks
    end,
  },
}
