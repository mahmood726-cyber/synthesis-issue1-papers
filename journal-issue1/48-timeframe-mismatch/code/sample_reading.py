"""Step 3: seeded samples for reading. Outputs go to human_check/ and data/ (never shipped; contain record text).
  python code/sample_reading.py ai      -> data/ai_items.csv (shown, no flag status) + human_check/ai_key_PRIVATE.json
  python code/sample_reading.py human   -> human_check/rater_sheet_PRIVATE.csv + human_check/human_key_PRIVATE.json
Protocol: AI pilot 60 flagged + 30 unflagged; owner sheet 300 flagged (strata: sponsor industry/other x ratio band) + 150 unflagged
(strata: industry/other). Seed 48. Idempotent: refuses to overwrite an existing key."""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
SEED = 48
SHOW = ["item", "nct_id", "start_date", "pcd", "interval_days", "n_primary_outcomes", "time_frame_text"]


def load():
    d = pd.read_csv(ROOT / "data" / "study_flags.csv", dtype={"nct_id": str})
    d["flag"] = d["flag"].astype(bool)
    return d


def finish(sel, name_items, key_path, rng):
    sel = sel.sample(frac=1, random_state=int(rng.integers(1 << 30))).reset_index(drop=True)
    sel["item"] = np.arange(1, len(sel) + 1)
    sel["interval_days"] = sel["interval"].astype(int)
    sel["n_primary_outcomes"] = sel["n_primary"].astype(int)
    sel["time_frame_text"] = sel["text"].astype(str).str.slice(0, 600)
    if key_path.exists():
        raise SystemExit("key exists, refusing to overwrite: " + str(key_path))
    key_path.parent.mkdir(exist_ok=True)
    key_path.write_text(json.dumps({int(r.item): {"nct_id": r.nct_id, "flagged": bool(r.flag), "band": r.band if isinstance(r.band, str) else ""}
                                    for r in sel.itertuples()}, indent=0), encoding="utf-8")
    return sel


def main(mode):
    d = load()
    rng = np.random.default_rng(SEED)
    if mode == "ai":
        f = d[d["flag"]].sample(60, random_state=int(rng.integers(1 << 30)))
        u = d[~d["flag"]].sample(30, random_state=int(rng.integers(1 << 30)))
        sel = finish(pd.concat([f, u]), "ai", ROOT / "human_check" / "ai_key_PRIVATE.json", rng)
        sel[SHOW].to_csv(ROOT / "data" / "ai_items.csv", index=False)
        print(len(sel))
    else:
        parts = []
        fl = d[d["flag"]].copy()
        fl["cls"] = np.where(fl["sponsor_class"] == "INDUSTRY", "industry", "other")
        keys = [(c, b) for c in ("industry", "other") for b in sorted(fl["band"].unique())]
        per = 300 // len(keys)
        for c, b in keys:
            g = fl[(fl["cls"] == c) & (fl["band"] == b)]
            parts.append(g.sample(min(per, len(g)), random_state=int(rng.integers(1 << 30))))
        un = d[~d["flag"]].copy()
        un["cls"] = np.where(un["sponsor_class"] == "INDUSTRY", "industry", "other")
        for c in ("industry", "other"):
            g = un[un["cls"] == c]
            parts.append(g.sample(75, random_state=int(rng.integers(1 << 30))))
        sel = finish(pd.concat(parts), "human", ROOT / "human_check" / "human_key_PRIVATE.json", rng)
        out = sel[SHOW].copy()
        for col in ("rater_judgement_yes_no_unclear", "reason_if_no", "note"):
            out[col] = ""
        out.to_csv(ROOT / "human_check" / "rater_sheet_PRIVATE.csv", index=False)
        print(len(sel), int(sel["flag"].sum()))


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("ai", "human"):
        raise SystemExit(__doc__)
    main(sys.argv[1])
