"""Feasibility only: counts for the sampling frame. Runs no extraction."""
import json, urllib.parse, urllib.request
E = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?"
W = ' AND ("2026/07/16"[edat] : "2026/12/15"[edat]) AND hasabstract'
for label, term in [("si", "clinicaltrials.gov[si]"), ("si+rct", "clinicaltrials.gov[si] AND randomized controlled trial[pt]"),
                    ("tiab_nct+random", "NCT0*[tiab] AND random*[tiab]"), ("rct", "randomized controlled trial[pt]")]:
    u = E + urllib.parse.urlencode({"db": "pubmed", "term": term + W, "retmode": "json", "retmax": 0})
    print(label, json.load(urllib.request.urlopen(u, timeout=60))["esearchresult"]["count"])
