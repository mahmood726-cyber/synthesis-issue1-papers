"""Figure 1 (flow of notices and articles), drawn from results/primary.json and results/recomputed.json."""
import json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

S = pathlib.Path(__file__).resolve().parent.parent
P = json.loads((S / "results" / "primary.json").read_text())
C = json.loads((S / "results" / "recomputed.json").read_text())
f = P["flow"]
named = f["located"] + f["abstract_both"] + f["abstract_none"]
pairs = C["notices_with_pair_and_pmid"]
unplaced = pairs - f["not_linked_to_one_article"] - f["no_pubmed_abstract"] - named
main = [f"Records in the frame: {C['frame']:,}",
        f"Screened: {f['fetched']:,}",
        f"Notices with an old and new number pair: {pairs}",
        f"Notices placing a pair in the abstract: {named}",
        f"Articles in the primary analysis: {P['n']}",
        f"PubMed abstract shows old value only: {P['k_old']}\nnew value only: {P['n'] - P['k_old']}"]
side = [f"Used in development or validation: {C['frame_excluded_as_development']}",
        f"Not typed as a correction: {f['not_a_correction']}\nUnder 365 days old or undated: {f['too_recent_or_undated']}\n"
        f"No number pair read: {f['no_old_new_number_pair']:,}\nNo PubMed identifier: {f['no_notice_pmid']}",
        f"Not linked to exactly one article: {f['not_linked_to_one_article']}\n"
        f"No PubMed abstract: {f['no_pubmed_abstract']}\nPair not placed in the abstract: {unplaced}",
        f"Both values located: {f['abstract_both']}\nNeither value located: {f['abstract_none']}"]

fig, ax = plt.subplots(figsize=(7, 7.6))
ax.set_xlim(0, 10); ax.set_ylim(0, 12); ax.axis("off")
box = dict(boxstyle="square,pad=0.5", fc="white", ec="black", lw=0.8)
ys = [11.4, 9.4, 7.0, 4.8, 2.8, 0.7]
for y, text in zip(ys, main):
    ax.text(2.6, y, text.replace(": ", ":\n", 1) if "\n" not in text else text,
            ha="center", va="center", fontsize=8.5, bbox=box)
for i, (a, b) in enumerate(zip(ys, ys[1:])):
    ax.annotate("", xy=(2.6, b + 0.55), xytext=(2.6, a - 0.55), arrowprops=dict(arrowstyle="->", lw=0.8))
    if i < len(side):
        mid = (a + b) / 2
        ax.annotate("", xy=(5.6, mid), xytext=(2.6, mid), arrowprops=dict(arrowstyle="->", lw=0.8))
        ax.text(5.8, mid, side[i], ha="left", va="center", fontsize=8.5, bbox=box)
fig.savefig(S / "figure1.png", dpi=1000, bbox_inches="tight", pil_kwargs={"optimize": True})
print("figure1.png", unplaced)
