# -*- coding: utf-8 -*-
"""Derive the BioSystems source from the Physical Review E source.

    python3 make_biosystems_source.py     ->  ARTICLE_LORENZINI_BIOSYSTEMS_EN.md

Changes are limited to the form: Elsevier front and end matter (keywords, declarations,
supplementary material cited in the text and not as a reference), an abstract of 250 words
at most, and contrastive turns of phrase ("X, not Y") rewritten as plain statements.
Second pass (27 December 2026): the three-dimensional levels of sections 3.4 and 3.5 are no
longer those of a single mesh. They are read from real3d_levels.json (five mesh draws at an
element size of 15 mm, written by lorenzini_real.py) and printed as mean [smallest, largest].
The statements that did not survive this check are corrected: the centre-to-tip factor, the
prey peak and the ratio of prey peaks between the two animals.
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
# In the public repository every file sits next to this one.
FLAT = os.path.exists(os.path.join(HERE, "ARTICLE_LORENZINI_PRE_EN.md"))
PRE = os.path.join(HERE, "ARTICLE_LORENZINI_PRE_EN.md") if FLAT else os.path.join(
    HERE, "..", "..", "Physical_Review_E", "Lorenzini_Electroreception", "ARTICLE_LORENZINI_PRE_EN.md")
JTB = HERE if FLAT else os.path.join(HERE, "..", "..", "Journal_of_Theoretical_Biology")
s = open(PRE, encoding="utf8").read()
REPO = "https://github.com/tallebhakeim/elasmobranch-electroreception-certified"
DOI = "10.5281/zenodo.21869983"


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:70])
    s = s.replace(old, new)


# ---- keywords (Elsevier: 1 to 7)
rep("Corresponding author: H. Talleb (hakeim.talleb@sorbonne-universite.fr).\n",
    "Corresponding author: H. Talleb (hakeim.talleb@sorbonne-universite.fr).\n\n"
    "Keywords: electroreception, ampullae of Lorenzini, magnetoreception, hammerhead shark, manta ray, frequency tuning, guaranteed error bounds.\n")

# ---- abstract, 250 words at most
a = s.index("## Abstract\n\n") + len("## Abstract\n\n"); b = s.index("\n\n## 1. Introduction")
s = s[:a] + ("The ampullae of Lorenzini let sharks and rays detect electric fields of a few nanovolts per centimetre and, through the motional field of swimming, the geomagnetic field. Existing field models of this organ return computed values whose numerical error is unknown. Here the animal is treated as a single conduction problem in which gel canal, body tissue and seawater are three conductivities, and the problem is solved twice, once for the potential and once for the current, which gives an upper and a lower bound on the access conductance of an ampulla. With the gel canal the conductance lies in [0.5757, 0.6028] siemens per metre of depth, and without it in [0.3529, 0.3667]. Because these intervals do not overlap, the canal raises the conductance by a factor guaranteed to lie in [1.57, 1.71], whatever the numerical error. Adding the capacitive sensory epithelium gives a band-pass response with corners at 0.2 and 8 hertz and a peak near 1.3 hertz, consistent with the tuning measured in ampullary afferents. On surface models of a great hammerhead (Sphyrna mokarran) and a manta ray (Mobula birostris), the wide cephalofoil converts a uniform navigation field into a large lateral baseline, whereas the compact manta array reads a smaller baseline and a forward-focused prey response, so that the two stimuli leave different spatial signatures on the array. The same model, read in reverse, gives the electrical visibility of a body in seawater as a conductivity contrast.") + s[b:]

# ---- supplementary material: cited in the text, not as a reference
n = s.count("Supplemental Material [38]"); assert n >= 6, n
s = s.replace("Supplemental Material [38]", "Supplementary Material")
i = s.index("[38] See Supplemental Material"); j = s.index("\n\n", i)
s = s[:i] + s[j + 2:]
for o in (39, 40, 41, 42):
    assert s.count("[%d]" % o) >= 2, o
    s = s.replace("[%d]" % o, "[%d]" % (o - 1))

# ---- contrastive formulas rewritten as plain statements
rep("is only as good as the discretisation error of the solve, and a conventional finite-element or finite-difference solution supplies at best an error estimate, not a bound.",
    "is only as reliable as the discretisation error of the solve allows, and a conventional finite-element or finite-difference solution supplies at best an estimate of this error, without a bound.")
rep("The canals enter as distinct high-conductivity tubes inside the resistive body rather than as an imposed transfer function, so the funnelling and the directionality come out of the conduction problem itself.",
    "The canals enter as distinct high-conductivity tubes inside the resistive body, with no imposed transfer function, so the funnelling and the directionality come out of the conduction problem itself.")
rep("as the inset of figure 1 shows: the tubes are represented, not resolved.",
    "as the inset of figure 1 shows: the tubes are present in the mesh but their cross-section is under-resolved.")
rep("should be read as levels and spatial patterns rather than as certified values.",
    "should be read as levels and spatial patterns, which carry no guarantee.")
rep("That the canal raises the access conductance is therefore a property of the exact solution, not an artefact of the mesh.",
    "The increase of the access conductance by the canal is therefore a property of the exact solution, independent of the mesh.")
rep("This is the point at which the model says something about the animal rather than about the organ. The uniform",
    "At this point the model addresses the animal as a whole, beyond the single organ. The uniform")
rep("buys a factor of 1.6 in navigation baseline and 1.9 in prey response, not an order of magnitude.",
    "gives a factor of 1.6 in navigation baseline and 1.9 in prey response, well below an order of magnitude.")
rep("My contribution sits on top of that literature rather than beside it: those models compute a number, and this one computes an interval that provably contains the number. To that I add the two-body-plan comparison and the inverse, visibility reading of the same solve.",
    "The present work builds on that literature: where those models compute a value, this one computes an interval that provably contains the exact value of the model. It also adds the comparison of two body plans and the inverse, visibility reading of the same solve.")
rep("The tuning conclusion therefore rests on the topology of the circuit rather than on the particular values chosen.",
    "The tuning conclusion therefore depends on the topology of the circuit and is robust to the particular values chosen.")
rep("reached here by impedance matching rather than by a metamaterial, and it makes",
    "reached here by impedance matching, without a metamaterial, and it makes")
rep("and it is that quantity, not the pointwise receptor voltage, that carries a guarantee.",
    "and the guarantee applies to that quantity only; it does not extend to the pointwise receptor voltage.")
rep("are representative values chosen to place the corners in the measured range, not values fitted to a species, so the agreement of the peak near 1.3 hertz with the physiological literature should be read as consistency of the mechanism and not as a quantitative fit.",
    "are representative values chosen to place the corners in the measured range, without a fit to a particular species, so the agreement of the peak near 1.3 hertz with the physiological literature indicates that the mechanism is consistent and does not constitute a quantitative fit.")
rep("should be read as the order of the directional selectivity of a single ampulla, not as a species value.",
    "should be read as the order of the directional selectivity of a single ampulla; it is not specific to a species.")

# ---- end matter in the Elsevier form
a = s.index("## Data availability"); b = s.index("## References")
end = """## CRediT authorship contribution statement

H. Talleb: Conceptualization, Methodology, Software, Formal analysis, Investigation, Visualization, Writing (original draft), Writing (review and editing).

## Funding

This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.

## Declaration of competing interest

The author declares that he has no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.

## Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

During the preparation of this work the author used Claude (Anthropic) in order to help write parts of the numerical code and to draft and edit the text. After using this tool, the author reviewed and edited the content as needed and takes full responsibility for the content of the published article. No result, figure, table or numerical value reported here was produced by a generative model: each one is computed by the deposited deterministic scripts [41].

## Data availability

The code and the data that support the findings of this article are openly available [41]. The repository (%s) contains the field solver, the script that produces each figure, the sensitivity campaign of the Supplementary Material and a single entry point, reproduce_all.py, that regenerates every figure and every number of this article. The two surface models used for the body plans are distributed by DigitalLife3D under a Creative Commons Attribution-NonCommercial licence (CC BY-NC 4.0) and are redistributed in the repository under the same terms, together with the reorientation and scaling applied to them.

## Acknowledgements

The author thanks DigitalLife3D (Jer Bot, digitallife3d.org) for the great hammerhead (Sphyrna mokarran) and manta ray (Mobula birostris) surface models, used under the Creative Commons Attribution-NonCommercial licence (CC BY-NC 4.0).

## Appendix A. Supplementary material

The Supplementary Material gives the discretisation and the construction of the two bounds, the mesh resolution criterion, the sensitivity and robustness study, and the list of scripts.

""" % REPO
s = s[:a] + end + s[b:]
# ---- three-dimensional levels: mean and range over the mesh draws (real3d_levels.json)
import json
L3 = json.load(open(os.path.join(JTB, "real3d_levels.json")))
ND = len(L3["seeds"]); assert ND == 5
NUM = {5: "five"}[ND]


def uv(d, k):   # microvolts, one decimal: "7.9 [7.7, 8.1]"
    q = d[k]; return "%.1f" % (q["mean"]/1e3), "[%.1f, %.1f]" % (q["min"]/1e3, q["max"]/1e3)


def nv(d, k):   # nanovolts, integer
    q = d[k]; return "%.0f" % q["mean"], "[%.0f, %.0f]" % (q["min"], q["max"])


HH, MM = L3["hammerhead"], L3["manta"]
h_tip, h_tip_r = uv(HH, "nav_tip"); h_cen, h_cen_r = uv(HH, "nav_centre")
m_tip, m_tip_r = uv(MM, "nav_tip")
h_prey, h_prey_r = nv(HH, "prey_max"); m_prey, m_prey_r = nv(MM, "prey_max")
rn, rp = L3["ratio_nav_tip"], L3["ratio_prey_max"]
r_nav = "%.1f" % rn["mean"]; r_prey = "%.1f" % rp["mean"]
r_prey_r = "[%.1f, %.1f]" % (rp["min"], rp["max"])
assert r_nav == "1.6", r_nav
# the prey ranges of the two animals overlap: the text below says so, check it stays true
assert MM["prey_max"]["max"] > HH["prey_max"]["min"]
import numpy as _np
prey_tip = _np.mean(HH["VrE_nV"], 0)[[0, -1]].mean()          # prey response at the wing tips
sp_tip = 100*(HH["nav_tip"]["max"]-HH["nav_tip"]["min"])/HH["nav_tip"]["mean"]
sp_prey = 100*(HH["prey_max"]["max"]-HH["prey_max"]["min"])/HH["prey_max"]["mean"]
CV = json.load(open(os.path.join(JTB, "real3d_convergence.json")))
_t = [max(r["nav_tip"] for r in CV[k])/min(r["nav_tip"] for r in CV[k])-1 for k in ("hammerhead", "manta")]
conv_tip = "%d" % (int(100*max(_t))+1)                        # rounded up
assert [r["h_mm"] for r in CV["hammerhead"]] == [20.0, 15.0, 12.0, 10.0]
c_h10 = "%.0f" % CV["hammerhead"][-1]["prey_max"]; c_m10 = "%.0f" % CV["manta"][-1]["prey_max"]
assert CV["hammerhead"][-1]["prey_max"] < HH["prey_max"]["min"] and CV["manta"][-1]["prey_max"] < MM["prey_max"]["min"]
H_MM = "%.0f" % L3["h_mm"]; R_MM = "%.0f" % L3["canal_radius_mm"]; LC_MM = "%.0f" % L3["canal_length_mm"]
assert (H_MM, R_MM, LC_MM) == ("15", "20", "60")

rep("A fourfold difference in the lateral span of the array changes the navigation signal by a factor of 1.6 and the prey signal by a factor of 1.9, and the two stimuli leave different spatial patterns on the array.",
    f"A fourfold difference in the lateral span of the array changes the navigation signal by a factor of {r_nav} and leaves the peak prey signal unchanged within the sensitivity of the three-dimensional meshes, and the two stimuli leave different spatial patterns on the array.")

rep("The animal is metric and these meshes are built on the whole head, so the canal radius here is comparable to the element size, as the inset of figure 1 shows: the tubes are present in the mesh but their cross-section is under-resolved.",
    f"The animal is metric and these meshes are built on the whole head, with an element size of {H_MM} mm for a body length of 1 m. A canal of radius 0.5 mm cannot be carried by such a mesh, so each canal is entered as a tube {LC_MM} mm long with a radius of {R_MM} mm, forty times the radius of table 1. The canal radius is therefore comparable to the element size, as the inset of figure 1 shows: the tubes are present in the mesh but their cross-section is under-resolved.")
rep("This is the numerical noise referred to in section 4, and a graded mesh on the canals is its remedy.",
    f"The interior nodes of these meshes are placed with a seeded random offset, so each seed gives a different mesh of the same geometry. Every three-dimensional value below is the mean over {NUM} such meshes, followed in brackets by the smallest and the largest of the {NUM}. This range measures the sensitivity of the value to the mesh and is not a guaranteed bound. The Supplementary Material (tables S7 and S8) lists the {NUM} runs and a refinement of the element size from 20 to 10 mm. In that refinement the navigation baseline at the wing tips moves by less than {conv_tip} per cent, whereas the prey peak at 10 mm falls below the range of the {NUM} runs for both animals ({c_h10} nV for the hammerhead, {c_m10} nV for the manta). The prey peaks are therefore not converged and are probably overestimated. This is the numerical noise referred to in section 4, and a graded mesh on canals of real radius is its remedy.")

rep("Across the nine ampullae the navigation baseline runs from 653 nV at the centre of the array to 7.5 and 8.7 microvolts at the two wing tips, a factor of thirteen from centre to tip. A prey dipole, in contrast, produces a localised peak of 214 nV at the ampullae nearest the prey, against an otherwise flat background.",
    f"The navigation baseline is {h_tip} microvolts at the wing tips {h_tip_r} and falls to {h_cen} microvolts {h_cen_r} at the central ampulla. By symmetry the value on the mid-plane should vanish, so what remains there is mesh error. A prey dipole in front of the array gives, in contrast, a low and broad profile: its largest value is {h_prey} nV {h_prey_r}, on the ampullae next to the mid-plane, and it is still about {prey_tip:.0f} nV at the wing tips.")

rep("and reads the larger navigation baseline: 8.7 microvolts at the wing tip against 5.6 for the manta, and a prey peak of 214 nV against 114. The manta clusters its ampullae ventrally around the terminal mouth, and its prey response is focused at the front.",
    f"and reads the larger navigation baseline: {h_tip} microvolts at the wing tip {h_tip_r} against {m_tip} for the manta {m_tip_r}. The prey peak is {h_prey} nV {h_prey_r} for the hammerhead and {m_prey} nV {m_prey_r} for the manta. These two ranges overlap, so the meshes used here do not resolve a difference in prey peak between the two animals. The manta clusters its ampullae ventrally around the terminal mouth.")

rep("A fourfold difference in lateral span gives a factor of 1.6 in navigation baseline and 1.9 in prey response, well below an order of magnitude.",
    f"A fourfold difference in lateral span gives a factor of {r_nav} in navigation baseline, well below an order of magnitude, and a ratio of prey peaks of {r_prey} {r_prey_r}, which is not distinguishable from one at this mesh sensitivity.")

rep("Two extreme body plans therefore read the same fields with different spatial geometries: the spread hammer favours the uniform field, the compact disc favours the local source.",
    "Two extreme body plans therefore read the same fields with different spatial geometries: the spread hammer enlarges the baseline of the uniform field, while the prey peak depends little on the span.")

rep("The absolute per-ampulla values on the coarser three-dimensional meshes also carry numerical noise, for which a graded mesh on the canals is the remedy.",
    f"The per-ampulla values on the three-dimensional meshes also depend on the mesh. Over the {NUM} meshes the navigation baseline at the wing tips of the hammerhead varies by {sp_tip:.0f} per cent and its prey peak by {sp_prey:.0f} per cent, and the canals of these meshes are forty times wider than a real canal. A graded mesh on canals of real radius is the remedy for both.")

rep("the wide cephalofoil converts a uniform navigation field into a large lateral baseline, whereas the compact manta array reads a smaller baseline and a forward-focused prey response, so that the two stimuli leave different spatial signatures on the array.",
    f"the wide cephalofoil reads a navigation baseline {r_nav} times that of the compact manta array, while the prey peaks of the two animals are not distinguishable at the mesh sensitivity of these three-dimensional runs. The uniform field and the prey dipole leave different spatial patterns on the array.")

rep("the mesh resolution criterion, the sensitivity and robustness study,",
    "the mesh resolution criterion, the sensitivity and robustness study, the mesh sensitivity of the three-dimensional levels,")

assert "Supplemental" not in s and "[42]" not in s and "—" not in s and "–" not in s
open(os.path.join(HERE, "ARTICLE_LORENZINI_BIOSYSTEMS_EN.md"), "w", encoding="utf8").write(s)

body = s[:s.index("## References")]
order = []
for m in re.finditer(r"\[(\d+)\]", body):
    k = int(m.group(1))
    if 0 < k < 60 and k not in order:
        order.append(k)
listed = [int(x) for x in re.findall(r"^\[(\d+)\] ", s, re.M)]
print("cited", len(order), "| listed 1..41:", listed == list(range(1, 42)), "| all cited:", sorted(order) == listed)
ab = s[s.index("## Abstract"):s.index("## 1. Introduction")]
print("abstract words:", len(ab.split()) - 2)
