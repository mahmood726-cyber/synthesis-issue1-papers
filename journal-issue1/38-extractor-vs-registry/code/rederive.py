"""Amendment 2: rebuild data/reference.json from the saved downloads with the current rule."""
import json
from score import DATA, references

records = json.loads((DATA / "records.json").read_text(encoding="utf-8"))
triplets = references(records, 160)
flow = json.loads((DATA / "flow.json").read_text(encoding="utf-8"))
flow.pop("duplicate_triplet", None)  # not recounted here
flow["reference_triplets"] = len(triplets)
flow["abstracts_with_triplet"] = len({t["pmid"] for t in triplets})
(DATA / "reference.json").write_text(json.dumps(triplets, indent=1), encoding="utf-8")
(DATA / "flow.json").write_text(json.dumps(flow, indent=1), encoding="utf-8")
print(flow["reference_triplets"], flow["abstracts_with_triplet"])
