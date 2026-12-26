"""Resolve every reference (PubMed esummary for PMIDs; doi.org CSL-JSON content negotiation for DOIs) and write references_resolved.json.
Usage: python code/resolve_references.py references_resolved.json
Fails closed if a resolved record lacks the expected title word or first-author family name."""
import json, sys, time, urllib.request

# (key, kind, id, word expected in title, first author family name expected)
# Preprints (Crossref type posted-content/preprint, checked 26 December 2026; arXiv) and the blog post are labelled in the reference text.
LABEL = {"cgc_event": "preprint", "cgc_timing": "preprint", "rw_twice": "preprint", "bim": "preprint", "openalex": "preprint", "crossrefblog": "blog post"}
ITEMS = [
    ("steen2013", "pmid", "23861902", "retractions", "Steen"),
    ("nature2023", "pmid", "38087103", "retract", ""),
    ("crossrefblog", "doi", "10.13003/692016", "Retraction Watch", "Rittman"),
    ("cgc_event", "doi", "10.21203/rs.3.rs-10458624/v1", "event dependence", ""),
    ("cgc_timing", "doi", "10.21203/rs.3.rs-10546212/v1", "computer-generated content", ""),
    ("rw_twice", "doi", "10.31222/osf.io/9wgpy_v2", "Retraction Watch Twice", ""),
    ("bim", "doi", "10.20944/preprints202610.1226.v1", "BIM", ""),
    ("openalex", "doi", "10.48550/arXiv.2205.01833", "OpenAlex", "Priem"),
]


def get(url, accept="application/json"):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client", "Accept": accept}), timeout=60) as r:
                return json.load(r)
        except Exception:
            time.sleep(3 * (i + 1))
    raise SystemExit("could not fetch " + url)


def main(out):
    refs = []
    for key, kind, ident, word, author in ITEMS:
        time.sleep(1.0)
        if kind == "pmid":
            d = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + ident)["result"][ident]
            title = d["title"].rstrip(".")
            names = [a["name"] for a in d["authors"] if a.get("authtype") == "Author"]
            fam = names[0].split(" ")[0] if names else ""
            first = ", ".join(names[:6]) + (", et al" if len(names) > 6 else "")
            doi = next((a["value"] for a in d["articleids"] if a["idtype"] == "doi"), None)
            year = d["pubdate"][:4]
            where = "%s. %s;%s%s%s." % (d["source"], year, d.get("volume", ""), "(%s)" % d["issue"] if d.get("issue") else "", ":" + d["pages"] if d.get("pages") else "")
            text = "%s. %s. %s PMID: %s%s" % (first, title, where, ident, ". doi:" + doi if doi else "")
        else:
            d = get("https://doi.org/" + ident, "application/vnd.citationstyles.csl+json")
            title = (d.get("title") or "").strip()
            au = d.get("author") or []
            fam = au[0].get("family", "") if au else ""
            names = ["%s %s" % (a.get("family", ""), "".join(w[0] for w in a.get("given", "").split())) for a in au]
            first = ", ".join(names[:6]) + (", et al" if len(names) > 6 else "")
            year = str((d.get("issued", {}).get("date-parts") or [[None]])[0][0])
            doi = ident
            text = "%s. %s. %s (%s). doi:%s" % (first or "[no author listed]", title, d.get("container-title") or d.get("publisher") or "", year, ident)
        if word.lower() not in title.lower() or (author and fam != author):
            raise SystemExit("reference %s does not match: %s | %s" % (key, first, title))
        if key in LABEL:
            text += " [%s]" % ("preprint, not peer reviewed" if LABEL[key] == "preprint" else LABEL[key])
        refs.append(dict(key=key, id=ident, kind=kind, doi=doi, year=year, title=title, text=text))
    json.dump(refs, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(len(refs), "resolved")


if __name__ == "__main__":
    main(sys.argv[1])
