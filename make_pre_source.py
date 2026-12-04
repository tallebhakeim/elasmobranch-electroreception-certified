# -*- coding: utf-8 -*-
"""Derive the Physical Review E source from the revised manuscript (v2).

    python3 make_pre_source.py     ->  ARTICLE_LORENZINI_PRE_EN.md

Changes are limited to what the journal asks for: no keyword line, Supplemental Material and
code cited as references, acknowledgments with funding and the AI-use statement, data
availability statement with the repository and its DOI.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = next(p for p in (os.path.join(HERE, "ARTICLE_LORENZINI_v2_EN.md"),
                      os.path.join(HERE, "..", "..", "Journal_of_Theoretical_Biology", "v2_revision",
                                   "ARTICLE_LORENZINI_v2_EN.md")) if os.path.exists(p))
s = open(V2, encoding="utf8").read()
REPO = "https://github.com/tallebhakeim/elasmobranch-electroreception-certified"
DOI = "10.5281/zenodo.21869983"


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:70])
    s = s.replace(old, new)


# keyword line (the journal indexes with PhySH terms chosen at submission)
i = s.index("Keywords:"); j = s.index("\n", i)
s = s[:i] + s[j + 2:]

# references 38..40 -> 39..41, so that the Supplemental Material is [38] at first mention
for o, n in ((40, 41), (39, 40), (38, 39)):
    assert s.count("[%d]" % o) == 2, o
    s = s.replace("[%d]" % o, "[%d]" % n)

rep("(supplementary information, Table S1)", "(Supplemental Material [38], Table S1)")
rep("(section 4 and supplementary information)", "(section 4 and Supplemental Material [38])")
rep("and the supplementary information sets out the distinction", "and the Supplemental Material [38] sets out the distinction")
rep("the one swept in the supplementary sensitivity study", "the one swept in the sensitivity study of the Supplemental Material [38]")
rep("is set out in the supplementary information, and", "is set out in the Supplemental Material [38], and")

# citations in two sections that had none
rep("about a hundred times the behavioural threshold of a few nanovolts per centimetre. The magnetic modality is therefore not marginal",
    "about a hundred times the behavioural threshold of a few nanovolts per centimetre [1]. The magnetic modality is therefore not marginal")
rep("which is a field-model statement of the electrosensory hypothesis for the cephalofoil.",
    "which is a field-model statement of the electrosensory hypothesis for the cephalofoil [13], [14].")
rep("for the hammerhead they are spread laterally across the ventral cephalofoil, for the manta",
    "for the hammerhead they are spread laterally across the ventral cephalofoil, in line with the ventral pore distribution reported for sphyrnid sharks [11], for the manta")

# inline symbols written with proper sub- and superscripts (display equations are OMML)
for old, new in (("phi_h", "\u03c6\u2095"), ("J_h", "J\u2095"), ("I_h", "I\u2095"),
                 ("|J\u2095 + sigma grad phi|^2 / sigma", "|J\u2095 + \u03c3\u2207\u03c6|\u00b2/\u03c3"),
                 ("2 x 10^-14", "2 \u00d7 10\u207b\u00b9\u2074")):
    lines_ = s.split("\n")
    for k_, l_ in enumerate(lines_):
        if not re.search(r"\(\d+\)$", l_):          # leave the display-equation lines alone
            lines_[k_] = l_.replace(old, new)
    s = "\n".join(lines_)
assert "_h" not in "\n".join(l for l in s.split("\n") if not re.search(r"\(\d+\)$", l))

# end matter
a = s.index("## Supplementary information"); b = s.index("## References")
end = """## Data availability

The code and the data that support the findings of this article are openly available [42]. The repository (%s) contains the field solver, the script that produces each figure, the sensitivity campaign of the Supplemental Material [38] and a single entry point, reproduce_all.py, that regenerates every figure and every number of this article. The two surface models used for the body plans are distributed by DigitalLife3D under a Creative Commons Attribution-NonCommercial licence (CC BY-NC 4.0) and are redistributed in the repository under the same terms, together with the reorientation and scaling applied to them.

## Acknowledgments

I thank DigitalLife3D (Jer Bot, digitallife3d.org) for the great hammerhead (Sphyrna mokarran) and manta ray (Mobula birostris) surface models, used under the Creative Commons Attribution-NonCommercial licence (CC BY-NC 4.0). This research received no specific grant from any funding agency in the public, commercial or not-for-profit sectors.

Use of artificial intelligence. The author used the AI assistant Claude (Anthropic, accessed through Claude Code in 2026) to help write parts of the numerical code and to draft and edit the text. The author directed this work and is responsible for the content of the article. No result, figure, table or numerical value reported here was produced by a generative model: each one is computed by the deposited deterministic scripts [42]. The author checked these computations, in particular through the mesh-refinement study and the control case of unit gain reported in the Supplemental Material [38], and checked the references against the Crossref database.

""" % REPO
s = s[:a] + end + s[b:]

s = s.rstrip("\n") + """

[38] See Supplemental Material at [URL will be inserted by publisher] for the discretisation and the construction of the two bounds, the mesh resolution criterion, the sensitivity and robustness study, and the list of scripts.

"""
# move [38] before [39] in the list, then append the code reference
lines = s.split("\n\n")
sm = [k for k, l in enumerate(lines) if l.startswith("[38] See Supplemental")][0]
smtxt = lines.pop(sm)
k39 = [k for k, l in enumerate(lines) if l.startswith("[39] ")][0]
lines.insert(k39, smtxt)
s = "\n\n".join(lines).rstrip("\n") + """

[42] H. Talleb, "elasmobranch-electroreception-certified: code and data for an error-bounded field model of elasmobranch electroreception," Zenodo, 2026. doi:%s
""" % DOI
assert "supplementary" not in s.lower().replace("supplemental", ""), "leftover 'supplementary'"
assert "—" not in s and "–" not in s
open(os.path.join(HERE, "ARTICLE_LORENZINI_PRE_EN.md"), "w", encoding="utf8").write(s)

body = s[:s.index("## References")]
order = []
for m in re.finditer(r"\[(\d+)\]", body):
    n = int(m.group(1))
    if n not in order:
        order.append(n)
listed = [int(x) for x in re.findall(r"^\[(\d+)\] ", s, re.M)]
print("citations in order:", order == sorted(order), "| cited", len(order), "| listed", listed == list(range(1, 43)))
ab = s[s.index("## Abstract"):s.index("## 1. Introduction")]
print("abstract words:", len(ab.split()) - 2)
