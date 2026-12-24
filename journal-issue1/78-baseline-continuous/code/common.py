"""Study 78: definitions, exact null calculations and decision rules. One source of truth for pilot and main run.

Test unit: one continuous baseline measure of one trial (mean and SD per arm, n analysed per arm).
Observed value: two-sided p of the pooled-variance t test computed from the reported summary statistics.
Expected value per measure: exact (to quadrature accuracy) null probability that the observed p falls in a window,
under normality and independent rounding of the two reported means to the number of decimals actually written.
"""
import hashlib
import re

import numpy as np
from scipy import stats as sps

SPLIT_SALT = "study78|"          # different salt from study 76 (study76|): see PROTOCOL.md, "Split"
PILOT_BUCKETS = (0, 1)           # 2 of 10 buckets -> pilot; the other 8 -> main sample
TAIL_ALPHA = 1e-4                # gross tail: p < TAIL_ALPHA
BODY_HI = 0.05                   # body window: TAIL_ALPHA <= p < BODY_HI
TAIL_MARGIN = 0.001              # excess-tail margin: 1 gross measure per 1000 measures
# every edge at which an expected count is stored (tail, body, deciles for the descriptive uniformity check)
EDGES = (1e-6, 1e-4, 1e-3, 0.01, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95)
DECILE_EDGES = (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)
MIN_N = 10                       # participants analysed per arm
MIN_SD_UNITS = 10                # SD must be at least 10 units of its own last written decimal
CV_MAX = 1.0                     # primary: drop positive-mean measures with SD > mean (probably skewed)
CV_FLOOR_SENS = 0.02             # sensitivity only: drop positive-mean measures with SD/mean < 0.02 (possible SE labelled as SD)
ROUND_MAX = 0.5                  # drop measures where (unit of mean 1 + unit of mean 2) / SE of the difference > 0.5 (rounding dominates)
GRID = 16                        # quadrature nodes per rounding error (16 x 16 product grid)
RATIO_DISPERSION_FLOOR = 1.0


def bucket(nct_id):
    h = hashlib.sha256((SPLIT_SALT + str(nct_id)).encode("utf-8")).hexdigest()
    return int(h[:8], 16) % 10


def is_pilot(nct_id):
    return bucket(nct_id) in PILOT_BUCKETS


# ---------------------------------------------------------------- text flags (same as study 76 where applicable)
CLUSTER = re.compile(
    r"cluster[- ]?randomi[sz]|randomi[sz]ed cluster|clusters? (?:were |will be |are )?randomi[sz]|"
    r"group[- ]randomi[sz]ed|unit of randomi[sz]ation (?:is|was|will be)(?! (?:the )?(?:individual|patient|participant|subject))|"
    r"randomi[sz](?:ed|ation) (?:at the level of|by|of) (?:the )?(?:schools?|practices?|villages?|clinics?|households?|"
    r"wards?|hospitals?|communit|classrooms?|famil)", re.I)
CROSSOVER = re.compile(r"cross[- ]?over", re.I)
STRAT_ANY = re.compile(r"stratif|minimi[sz]|minimi[sz]ation|balanced? (?:for|by|on)\b|matched (?:for|by|on)\b", re.I)
STRAT_WINDOW = 160
FAMILY_WORDS = {
    "age": re.compile(r"\b(?:age|aged|years|elderly|young|older|pediatric|paediatric)\b", re.I),
    "anthro": re.compile(r"\b(?:weight|bmi|body mass|obes\w*|overweight|height|waist|adipos\w*)\b", re.I),
    "bp": re.compile(r"\b(?:blood pressure|hypertens\w*|systolic|diastolic|sbp|dbp)\b", re.I),
}
POP_GROUP_TITLE = re.compile(
    r"\b(?:male|female|males|females|men|women|boys|girls|adults?|children|adolescents?|infants?|elderly|"
    r"black|white|hispanic|asian|cohort \d|stratum|subgroup)\b", re.I)

FAMILY_TITLES = (
    ("age", re.compile(r"^\s*age\b|\bage,|\bage \(|\bage in\b|\bage at\b|\bmean age\b", re.I)),
    ("anthro", re.compile(r"weight|height|\bbmi\b|body mass|waist|\bhip\b|body fat|surface area|\bbsa\b", re.I)),
    ("bp", re.compile(r"blood pressure|systolic|diastolic|\bsbp\b|\bdbp\b|heart rate|pulse", re.I)),
    ("lab", re.compile(r"hba1c|a1c|glyc|glucose|cholesterol|\bldl|\bhdl|triglycer|creatinine|egfr|gfr|h(?:a)?emoglobin|"
                       r"albumin|crp|c-reactive|\balt\b|\bast\b|bilirubin|platelet|wbc|leuk|sodium|potassium|vitamin|"
                       r"ferritin|\bpsa\b|calcium|phosph|urea|bun\b|testosterone|cortisol|insulin|hematocrit|haematocrit|"
                       r"lymphocyte|neutrophil|cd4|viral load|hormone|serum|plasma", re.I)),
    ("score", re.compile(r"score|scale|index|questionnaire|inventory|\bvas\b|visual analog|pain|rating|quality of life|"
                         r"\bsf-?36\b|\bphq|\bgad|depress|anxiety|function", re.I)),
)
WINDOWED = ("age", "anthro", "bp")   # families whose stratification wording is matched near family words only


def family_of(title):
    t = title or ""
    for name, rx in FAMILY_TITLES:
        if rx.search(t):
            return name
    return "other"


def strat_flags(text):
    text = text or ""
    out = {"strat_any": bool(STRAT_ANY.search(text))}
    for fam in FAMILY_WORDS:
        out["strat_" + fam] = False
    for m in STRAT_ANY.finditer(text):
        a, b = max(0, m.start() - STRAT_WINDOW), min(len(text), m.end() + STRAT_WINDOW)
        w = text[a:b]
        for fam, rx in FAMILY_WORDS.items():
            if rx.search(w):
                out["strat_" + fam] = True
    return out


def table_excluded_by_text(family, flags):
    """True when registry text says allocation was stratified/minimised on this measure's variable (windowed families),
    or says so anywhere (all other families)."""
    if family in WINDOWED:
        return bool(flags.get("strat_" + family))
    return bool(flags.get("strat_any"))


# ------------------------------------------------------------- reported-value handling
NUM_RX = re.compile(r"^-?\d+(?:\.(\d+))?$")


def decimals(s):
    """Number of written decimals of a plain decimal string; None if not a plain decimal (e.g. 1e-3, 1,234)."""
    m = NUM_RX.match((s or "").strip())
    if not m:
        return None
    return len(m.group(1)) if m.group(1) else 0


def to_sd(value, dispersion_type, n):
    """Pre-specified unit rule. STANDARD_DEVIATION is used as is; STANDARD_ERROR is converted with SD = SE * sqrt(n);
    any other dispersion label (full range, inter-quartile range, confidence limits, ...) returns None (excluded)."""
    if dispersion_type == "STANDARD_DEVIATION":
        return float(value)
    if dispersion_type == "STANDARD_ERROR":
        return float(value) * float(np.sqrt(n))
    return None


def usable_measure(m1, m2, sd1, sd2, n1, n2, u_sd1, u_sd2, cv_max=CV_MAX):
    """Pre-specified inclusion on the numbers. Returns (True, '') or (False, reason)."""
    if n1 < MIN_N or n2 < MIN_N:
        return False, "n_below_10"
    if not (sd1 > 0 and sd2 > 0):
        return False, "sd_not_positive"
    if sd1 < MIN_SD_UNITS * u_sd1 or sd2 < MIN_SD_UNITS * u_sd2:
        return False, "sd_coarsely_rounded"
    if cv_max is not None:
        for m, s in ((m1, sd1), (m2, sd2)):
            if m > 0 and s > cv_max * m:
                return False, "cv_gt_1_skewed"
    return True, ""


def rounding_ratio(sd1, sd2, n1, n2, u_m1, u_m2):
    """(sum of the two written-mean rounding units) / SE of the difference. Depends on SDs, n and decimals only."""
    sp2 = ((n1 - 1) * sd1 ** 2 + (n2 - 1) * sd2 ** 2) / (n1 + n2 - 2.0)
    return (u_m1 + u_m2) / float(np.sqrt(sp2 * (1.0 / n1 + 1.0 / n2)))


def cv_min(m1, m2, sd1, sd2):
    vals = [s / m for m, s in ((m1, sd1), (m2, sd2)) if m > 0]
    return min(vals) if vals else None


# ---------------------------------------------------------------- the test and its exact null
def pooled_t(m1, m2, sd1, sd2, n1, n2):
    """Pooled-variance two-sample t statistic, df and two-sided p from summary statistics (arrays or scalars)."""
    m1, m2, sd1, sd2, n1, n2 = (np.asarray(x, float) for x in (m1, m2, sd1, sd2, n1, n2))
    df = n1 + n2 - 2.0
    sp2 = ((n1 - 1) * sd1 ** 2 + (n2 - 1) * sd2 ** 2) / df
    se = np.sqrt(sp2 * (1.0 / n1 + 1.0 / n2))
    t = (m1 - m2) / se
    p = 2.0 * sps.t.sf(np.abs(t), df)
    return t, df, p, se


def _mid_nodes(g):
    return (np.arange(g) + 0.5) / g - 0.5


_NODES = None


def rounding_deltas(u1, u2, se, g=GRID):
    """Quadrature nodes of delta = (r1 - r2) / se, r_i ~ U(-u_i/2, u_i/2), equal weights (midpoint rule on a g x g grid).
    Shapes: u1,u2,se -> (T,), returns (T, g*g)."""
    global _NODES
    if _NODES is None or len(_NODES) != g:
        _NODES = _mid_nodes(g)
    nd = _NODES
    e = (np.asarray(u1, float)[:, None, None] * nd[None, :, None] - np.asarray(u2, float)[:, None, None] * nd[None, None, :])
    return e.reshape(len(se), -1) / np.asarray(se, float)[:, None]


def expected_probs(n1, n2, u1, u2, se, sd1, sd2, edges=EDGES):
    """For each measure, the null probability that the observed two-sided pooled-t p is below each edge, given df,
    se, and rounding units of the two means. Exact for the t distribution; the rounding error is integrated by a
    16 x 16 midpoint grid. Returns array (T, len(edges)). Where rounding is negligible (u/se < 1e-3) the probability is the edge."""
    n1, n2 = np.asarray(n1, float), np.asarray(n2, float)
    df = n1 + n2 - 2.0
    se = np.asarray(se, float)
    T = len(se)
    out = np.empty((T, len(edges)))
    tiny = (np.asarray(u1, float) + np.asarray(u2, float)) / se < 1e-3
    for j, a in enumerate(edges):
        out[:, j] = a
    idx = np.flatnonzero(~tiny)
    if len(idx):
        step = 4000
        for s in range(0, len(idx), step):
            ii = idx[s:s + step]
            d = rounding_deltas(np.asarray(u1)[ii], np.asarray(u2)[ii], se[ii])
            dfi = df[ii][:, None]
            for j, a in enumerate(edges):
                c = sps.t.isf(a / 2.0, dfi)           # reject when |t_central + delta| > c
                pr = sps.t.sf(c - d, dfi) + sps.t.cdf(-c - d, dfi)
                out[ii, j] = pr.mean(axis=1)
    return out


# ------------------------------------------------------------ aggregation (same rules as study 76)
def ratio_ci(o_by_trial, e_by_trial, z=1.959964):
    from scipy.stats import chi2
    o = np.asarray(o_by_trial, float)
    e = np.asarray(e_by_trial, float)
    O, E = o.sum(), e.sum()
    if E <= 0:
        return None
    r = O / E
    resid = o - r * e
    se_r = np.sqrt((resid ** 2).sum()) / E
    se_pois = np.sqrt(max(O, 1.0)) / E
    se = max(se_r, se_pois)
    if r > 0:
        lo, hi = r * np.exp(-z * se / r), r * np.exp(z * se / r)
    else:
        lo, hi = 0.0, 3.0 / E
    plo = 0.0 if O == 0 else chi2.ppf(0.025, 2 * O) / 2 / E
    phi = chi2.ppf(0.975, 2 * (O + 1)) / 2 / E
    return {"O": float(O), "E": float(E), "ratio": float(r), "se": float(se), "lo": float(lo), "hi": float(hi),
            "poisson_lo": float(plo), "poisson_hi": float(phi), "dispersion": float((resid ** 2).sum() / max(O, 1.0))}


def verdict(ci, margin):
    if ci is None:
        return "no data"
    if ci["lo"] > margin:
        return "excess"
    if ci["hi"] < margin:
        return "consistent with chance"
    return "inconclusive"


def choose_margin(sim_prob_consistent, candidates=(1.05, 1.10, 1.15, 1.20, 1.25, 1.30, 1.40, 1.50), floor=0.90):
    for m in candidates:
        if sim_prob_consistent(m) >= floor:
            return m
    return None


def simulate_verdicts(e_trials, true_ratio, margin, phi, reps, seed):
    rng = np.random.default_rng(seed)
    e = np.asarray(e_trials, float)
    out = {"excess": 0, "consistent with chance": 0, "inconclusive": 0}
    for _ in range(reps):
        lam = true_ratio * e
        if phi > 1:
            shape = lam / (phi - 1)
            lam = rng.gamma(np.maximum(shape, 1e-12), (phi - 1))
        o = rng.poisson(lam)
        ci = ratio_ci(o, e)
        out[verdict(ci, margin)] += 1
    return {k: v / reps for k, v in out.items()}


def rate_ci(o_by_trial, e_by_trial, n_tables, z=1.959964):
    from scipy.stats import chi2
    o = np.asarray(o_by_trial, float)
    e = np.asarray(e_by_trial, float)
    O, E = float(o.sum()), float(e.sum())
    if n_tables <= 0:
        return None
    lo_o = 0.0 if O == 0 else chi2.ppf(0.025, 2 * O) / 2
    hi_o = chi2.ppf(0.975, 2 * (O + 1)) / 2
    phi = max(1.0, float(((o - e) ** 2).sum() / max(O, 1.0)))
    k = np.sqrt(phi)
    lo_o, hi_o = O - (O - lo_o) * k, O + (hi_o - O) * k
    return {"O": O, "E": E, "tables": int(n_tables), "delta": (O - E) / n_tables,
            "lo": (lo_o - E) / n_tables, "hi": (hi_o - E) / n_tables, "dispersion": phi}


def verdict_rate(ci, margin=TAIL_MARGIN):
    if ci is None:
        return "no data"
    if ci["lo"] > margin:
        return "excess"
    if ci["hi"] < margin:
        return "consistent with chance"
    return "inconclusive"
