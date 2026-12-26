"""Second implementation of the two signals that carry the estimate (streaming parser).
Returns (link, title, article_type); used only to cross-check signals.py."""
import io, re
import xml.etree.ElementTree as ET


def check(data):
    link = title = atype = False
    stack = []
    for ev, e in ET.iterparse(io.BytesIO(data), events=("start", "end")):
        name = e.tag.split("}")[-1]
        if ev == "start":
            stack.append(name)
            if len(stack) == 1:
                atype = any(k in e.get("article-type", "").lower() for k in ("retract", "withdr"))
            continue
        stack.pop()
        if {"ref-list", "sub-article", "response"} & set(stack):
            continue
        if name in ("related-article", "related-object"):
            joined = " ".join(v for k, v in e.attrib.items() if k.split("}")[-1] in ("related-article-type", "link-type", "title")).lower()
            link = link or "retract" in joined or "withdr" in joined
        if name == "article-title" and stack[-2:] == ["article-meta", "title-group"]:
            t = " ".join("".join(e.itertext()).split()).lower().lstrip("[(* ")
            title = bool(re.match(r"(retracted|withdrawn)\s*(article|paper|publication|chapter)?\s*[:\]\[.\-\u2013\u2014]|retracted (article|paper|publication)|retraction( notice| note| statement)?\s*:", t)
                         or re.search(r"[\(\[]\s*(retracted|withdrawn)[^\)\]]{0,40}[\)\]]\W*$", t))
    return link, title, atype
