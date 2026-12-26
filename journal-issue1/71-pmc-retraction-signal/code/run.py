"""Main run. Refuses to start unless every file in PROTOCOL.sha256 is unchanged.
Each XML and text file is read in memory and discarded; only derived flags are written. Resumable."""
import csv, datetime, hashlib, json, pathlib, re
from common import S3, fetch, sha256_file
from signals import signals
from signals2 import check

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIELDS = ["arm", "pmid", "pmcid", "version", "retrieved", "xml_md5", "status", "is_retracted_json",
          "license", "root_type", "link", "article_type", "title", "subject", "front_notice", "body_notice",
          "pi_or_meta", "any", "text_pipeline", "txt_marker", "second_agrees"]


def verify_freeze():
    for line in (ROOT / "PROTOCOL.sha256").read_text(encoding="utf-8").split("\n"):
        if line.strip():
            h, rel = line.split()
            if sha256_file(ROOT / rel) != h:
                raise SystemExit("frozen file changed: " + rel)


def latest_version(listing):
    v = re.findall(r"<Prefix>(PMC\d+\.(\d+))/</Prefix>", listing)
    return max(v, key=lambda x: int(x[1]))[0] if v else None


def one(row):
    out = dict(arm=row["arm"], pmid=row["pmid"], pmcid=row["pmcid"], retrieved=str(datetime.date.today()))
    pmc = row["pmcid"]
    if not pmc:
        return dict(out, status="no_pmcid")
    ver = latest_version(fetch(S3 + "?list-type=2&delimiter=/&prefix=" + pmc + ".", pause=0.1).decode())
    if not ver:
        return dict(out, status="not_in_cloud")
    meta = json.loads(fetch(S3 + f"metadata/{ver}.json", pause=0.1))
    out.update(version=ver, is_retracted_json=meta.get("is_retracted"), license=meta.get("license_code"))
    if not meta.get("is_pmc_openaccess"):
        return dict(out, status="not_open_access")
    data = fetch(S3 + f"{ver}/{ver}.xml", pause=0.1)
    if data is None:
        return dict(out, status="no_xml")
    s = signals(data)
    out.update({k: s[k] for k in FIELDS if k in s})
    out["second_agrees"] = check(data) == (s["link"], s["title"], s["article_type"])
    txt = fetch(S3 + f"{ver}/{ver}.txt", pause=0.1)
    if txt is not None:
        out["txt_marker"] = bool(re.search(r"^(RETRACTED ARTICLE|Retraction in:|This article has been retracted)",
                                           txt.decode("utf-8", "replace"), re.I | re.M))
    out.update(status="ok", xml_md5=hashlib.md5(data).hexdigest())
    return out


def main():
    verify_freeze()
    out = ROOT / "results" / "flags.csv"
    out.parent.mkdir(exist_ok=True)
    done = set()
    if out.exists():  # rows that ended in an error are dropped here and tried again
        with open(out, encoding="utf-8") as f:
            kept = [r for r in csv.DictReader(f) if r["status"] and not r["status"].startswith("error:")]
        with open(out, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(kept)
        done = {(r["arm"], r["pmid"]) for r in kept}
    with open(ROOT / "data" / "sample.csv", encoding="utf-8") as f:
        todo = [r for r in csv.DictReader(f) if (r["arm"], r["pmid"]) not in done]
    with open(out, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if f.tell() == 0:
            w.writeheader()
        for i, row in enumerate(todo, 1):
            try:
                w.writerow(one(row))
            except Exception as e:  # recorded, not dropped; rerun after deleting these rows
                w.writerow(dict(arm=row["arm"], pmid=row["pmid"], pmcid=row["pmcid"], status="error:" + type(e).__name__))
            if i % 100 == 0:
                f.flush()
                print(i, "of", len(todo), flush=True)


if __name__ == "__main__":
    main()
