"""Descriptive only: number of included trials per lead sponsor, per period (no location is read).
Writes data/cohort/sponsors_by_period.csv. Used for the bootstrap-stability statement (F10)."""
import csv, collections
import build_cohort as bc


def main():
    _, studies = bc.load_snapshot()
    per = {r["nct_id"]: r["period"] for r in csv.DictReader(open(bc.OUT / "included.csv", encoding="utf-8"))}
    c = collections.Counter()
    for s in studies["base"]:
        n = bc.nct(s)
        if n in per:
            c[(per[n], s["protocolSection"]["sponsorCollaboratorsModule"]["leadSponsor"]["name"])] += 1
    with open(bc.OUT / "sponsors_by_period.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["period", "lead_sponsor", "trials"])
        for (p, sp), n in sorted(c.items(), key=lambda x: (x[0][0], -x[1], x[0][1])):
            w.writerow([p, sp, n])


if __name__ == "__main__":
    main()
