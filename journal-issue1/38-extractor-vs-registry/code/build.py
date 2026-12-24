"""Frame and reference (PROTOCOL.md sections 2-3). Does not import or run the extractor."""
import calendar, gzip, hashlib, html, json, os, re, time, urllib.error, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

from lib import classify, find_printed, to_decimal

ROOT = Path(__file__).resolve().parents[1]
DATA, RAW = ROOT / "data", ROOT / "data" / "raw"
E = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
TERM = 'clinicaltrials.gov[si] AND random*[tiab] AND hasabstract'
SOFTWARE = os.environ.get("RCT_SOFTWARE", "")  # the software folder scanned for exclusions
MONTHS = [(y, m) for y in range(2022, 2027) for m in range(1, 13)]


def get(url, data=None):
    for i in range(8):
        try:
            return urllib.request.urlopen(url, data=data, timeout=120).read()
        except (urllib.error.URLError, TimeoutError) as e:
            if isinstance(e, urllib.error.HTTPError) and e.code not in (429, 500, 502, 503):
                raise
            time.sleep(5 * (i + 1))
    raise SystemExit("download failed: " + url[:100])


def save(name, raw):
    (RAW / name).write_bytes(gzip.compress(raw, mtime=0))
    return hashlib.sha256(raw).hexdigest()


def abstract_text(article):
    parts = []
    for a in article.findall(".//Abstract/AbstractText"):
        body = "".join(a.itertext()).strip()
        parts.append((a.get("Label") + ": " if a.get("Label") else "") + body)
    return html.unescape(" ".join(parts)), any(a.get("Label") for a in article.findall(".//Abstract/AbstractText"))


def main():
    assert SOFTWARE and Path(SOFTWARE).is_dir(), "set RCT_SOFTWARE to the software folder"
    RAW.mkdir(parents=True, exist_ok=True)
    manifest = {"term": TERM, "downloaded": time.strftime("%Y-%m-%dT%H:%M:%S"), "files": {}}
    ids, post = [], set()
    for y, m in MONTHS:
        last = 15 if (y, m) == (2026, 12) else calendar.monthrange(y, m)[1]
        spans = [(1, last, False)]
        if (y, m) == (2026, 7):
            spans = [(1, 15, False), (16, last, True)]
        for first, end, after in spans:
            term = f'{TERM} AND ("{y}/{m:02d}/{first:02d}"[edat] : "{y}/{m:02d}/{end:02d}"[edat])'
            found = json.loads(get(E + "esearch.fcgi?" + urllib.parse.urlencode(
                {"db": "pubmed", "term": term, "retmode": "json", "retmax": 9999})))["esearchresult"]
            assert len(found["idlist"]) == int(found["count"]), "search truncated"
            ids += found["idlist"]
            if after or (y, m) > (2026, 7):
                post.update(found["idlist"])
            time.sleep(1.0)
    ids = list(dict.fromkeys(ids))
    records = []
    for i in range(0, len(ids), 200):
        raw = get(E + "efetch.fcgi", urllib.parse.urlencode(
            {"db": "pubmed", "id": ",".join(ids[i:i + 200]), "retmode": "xml"}).encode())
        manifest["files"][f"pubmed_{i:05d}.xml.gz"] = save(f"pubmed_{i:05d}.xml.gz", raw)
        for art in ET.fromstring(raw).findall("PubmedArticle"):
            text, structured = abstract_text(art)
            ncts = sorted({x.text for x in art.findall(".//DataBank/AccessionNumberList/AccessionNumber")
                           if re.fullmatch(r"NCT\d{8}", x.text or "")})
            pmid = art.findtext(".//MedlineCitation/PMID")
            pmc = art.findtext('.//PubmedData/ArticleIdList/ArticleId[@IdType="pmc"]')
            records.append({"pmid": pmid, "pmcid": pmc, "after_freeze": pmid in post, "ncts": ncts,
                            "text": text, "structured": structured})
        time.sleep(1.5)  # another job on this machine uses the same service
    flow = Counter(records=len(records))

    # Records and trials already present in the software repository are excluded.
    seen_nct, seen_num, seen_pmc = set(), set(), set()
    for f in Path(SOFTWARE).rglob("*"):
        if f.is_file() and not {".git", "__pycache__"} & set(f.parts):
            t = f.name + " " + f.read_bytes().decode("utf-8", "ignore")
            seen_nct.update(re.findall(r"NCT\d{8}", t))
            seen_pmc.update(re.findall(r"PMC\d{5,9}", t))
            seen_num.update(re.findall(r"(?<![\d.])\d{7,9}(?![\d.])", t))
    keep = []
    for r in records:
        if r["pmid"] in seen_num or r["pmcid"] in seen_pmc or set(r["ncts"]) & seen_nct:
            flow["excluded_in_repository"] += 1
        elif len(r["ncts"]) != 1:
            flow["excluded_not_one_nct"] += 1
        elif not r["text"]:
            flow["excluded_no_text"] += 1
        else:
            keep.append(r)

    ncts = sorted({r["ncts"][0] for r in keep})
    studies = {}
    for i in range(0, len(ncts), 100):
        raw = get("https://clinicaltrials.gov/api/v2/studies?" + urllib.parse.urlencode(
            {"filter.ids": ",".join(ncts[i:i + 100]), "aggFilters": "results:with", "pageSize": 1000,
             "fields": "NCTId,OutcomeMeasuresModule"}))
        manifest["files"][f"ctgov_{i:05d}.json.gz"] = save(f"ctgov_{i:05d}.json.gz", raw)
        page = json.loads(raw)
        assert not page.get("nextPageToken"), "unexpected second page"
        for s in page["studies"]:
            studies[s["protocolSection"]["identificationModule"]["nctId"]] = s
        time.sleep(1.0)
    keep = [r for r in keep if r["ncts"][0] in studies]
    flow["records_linked_to_posted_results"] = len(keep)
    flow["trials_with_posted_results"] = len({r["ncts"][0] for r in keep})

    analyses, param_map, triplets, used = {}, {}, [], set()
    for nct in sorted({r["ncts"][0] for r in keep}):
        outs = studies[nct].get("resultsSection", {}).get("outcomeMeasuresModule", {}).get("outcomeMeasures", [])
        rows = []
        for om in outs:
            if om.get("type") != "PRIMARY":
                continue
            for a in om.get("analyses", []):
                flow["primary_analyses"] += 1
                cls = classify(a.get("paramType"))
                param_map[a.get("paramType") or ""] = cls
                vals = [to_decimal(a.get(k)) for k in ("paramValue", "ciLowerLimit", "ciUpperLimit")]
                if cls is None:
                    flow["analysis_measure_excluded"] += 1
                elif len(a.get("groupIds", [])) != 2:
                    flow["analysis_not_two_groups"] += 1
                elif a.get("ciNumSides") != "TWO_SIDED" or to_decimal(a.get("ciPctValue")) != 95 or None in vals:
                    flow["analysis_no_two_sided_95ci"] += 1
                else:
                    flow["analyses_eligible"] += 1
                    rows.append((cls, vals))
        analyses[nct] = rows

    for r in sorted(keep, key=lambda r: int(r["pmid"])):
        for cls, (est, lo, hi) in analyses[r["ncts"][0]]:
            hit = find_printed(r["text"], cls, est, lo, hi)
            if not hit:
                continue
            key = tuple(hit["printed"])
            if key in used:  # a triplet counts once across the study
                flow["duplicate_triplet"] += 1
                continue
            used.add(key)
            triplets.append({"pmid": r["pmid"], "nct": r["ncts"][0], "class": cls, "after_freeze": r["after_freeze"],
                             "registry": [str(est), str(lo), str(hi)], **hit})
    flow["reference_triplets"] = len(triplets)
    flow["abstracts_with_triplet"] = len({t["pmid"] for t in triplets})

    (DATA / "records.json").write_text(json.dumps(keep, ensure_ascii=False), encoding="utf-8")
    (DATA / "reference.json").write_text(json.dumps(triplets, indent=1), encoding="utf-8")
    (DATA / "param_map.json").write_text(json.dumps(param_map, indent=1, sort_keys=True), encoding="utf-8")
    (DATA / "flow.json").write_text(json.dumps(flow, indent=1), encoding="utf-8")
    (DATA / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(json.dumps(flow, indent=1))


if __name__ == "__main__":
    main()
