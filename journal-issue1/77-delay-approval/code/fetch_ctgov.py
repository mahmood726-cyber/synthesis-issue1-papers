"""Fetch delay-record trials from ClinicalTrials.gov API v2 for a certification date window.
Usage: python fetch_ctgov.py START END OUT.jsonl   (e.g. 2014-01-01 2016-12-31)
Generic user agent; no retry on 401/403; stores no names of people (only sponsor organisation + intervention names)."""
import json, sys, time, urllib.request, urllib.parse, urllib.error

API = 'https://clinicaltrials.gov/api/v2/studies'
FIELDS = ','.join(['NCTId', 'DispFirstSubmitDate', 'ResultsFirstSubmitDate', 'UnpostedAnnotation',
                   'PrimaryCompletionDate', 'LeadSponsorName', 'LeadSponsorClass', 'IsFDARegulatedDrug',
                   'InterventionType', 'InterventionName', 'InterventionOtherName', 'ArmGroupType', 'ArmGroupInterventionName',
                   'Phase', 'StudyType'])


def fetch(start, end, out):
    q = f'AREA[StudyType]INTERVENTIONAL AND AREA[DispFirstSubmitDate]RANGE[{start},{end}]'
    token, n = None, 0
    with open(out, 'w', encoding='utf-8', newline='\n') as f:
        while True:
            p = {'filter.advanced': q, 'fields': FIELDS, 'pageSize': 1000}
            if token:
                p['pageToken'] = token
            req = urllib.request.Request(API + '?' + urllib.parse.urlencode(p), headers={'User-Agent': 'research-script'})
            last = None
            for attempt in range(3):
                try:
                    with urllib.request.urlopen(req, timeout=120) as r:
                        d = json.load(r)
                    break
                except urllib.error.HTTPError as e:
                    if e.code in (401, 403):
                        sys.exit(f'HTTP {e.code}: stop, no retry')
                    last = e
                    time.sleep(5 * (attempt + 1))
                except (urllib.error.URLError, TimeoutError) as e:
                    last = e
                    time.sleep(5 * (attempt + 1))
            else:
                sys.exit(f'failed after retries: {last}')
            for s in d['studies']:
                f.write(json.dumps(s, ensure_ascii=False) + '\n')
                n += 1
            token = d.get('nextPageToken')
            if not token:
                break
    if n == 0:
        sys.exit('no records returned')
    print(n, 'records ->', out)


if __name__ == '__main__':
    fetch(sys.argv[1], sys.argv[2], sys.argv[3])
