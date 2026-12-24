"""Look at field shapes only (no values are summarised)."""
import json, urllib.parse, urllib.request
from collections import Counter
q = urllib.parse.urlencode({"query.outc": "systolic blood pressure", "filter.advanced": "AREA[DesignAllocation]RANDOMIZED AND AREA[StudyType]INTERVENTIONAL",
    "aggFilters": "results:with", "countTotal": "true", "pageSize": 100,
    "fields": "NCTId,OutcomeMeasuresModule"})
d = json.load(urllib.request.urlopen("https://clinicaltrials.gov/api/v2/studies?" + q, timeout=90))
c = Counter()
for s in d["studies"]:
    for o in s["resultsSection"]["outcomeMeasuresModule"]["outcomeMeasures"]:
        if "systolic" in o.get("title", "").lower():
            c[("param", o.get("paramType"), o.get("dispersionType"), o.get("unitOfMeasure"))] += 1
print("total studies", d.get("totalCount"))
for k, v in c.most_common(25):
    print(v, k)
