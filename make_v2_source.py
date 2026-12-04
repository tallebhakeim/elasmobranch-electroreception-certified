# -*- coding: utf-8 -*-
"""Derive the revised manuscript source (v2) from the version submitted to JTB.

Applies, by exact substitution, the changes made in answer to the comments received with
the decision on JTB-D-26-01318 (1 December 2026): research questions stated first, the
meaning of the disjoint intervals, the numerical method written out with references.

    python3 make_v2_source.py     ->  ARTICLE_LORENZINI_v2_EN.md
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
# The submitted source sits next to this file in the public repository, one level up in the
# working tree.
V1 = next(p for p in (os.path.join(HERE, "ARTICLE_LORENZINI_JTB_EN.md"),
                      os.path.join(HERE, "..", "ARTICLE_LORENZINI_JTB_EN.md")) if os.path.exists(p))
s = open(V1, encoding="utf8").read()


def rep(old, new, count=1):
    global s
    assert s.count(old) == count, (s.count(old), old[:60])
    s = s.replace(old, new)


# ---- references 32..34 become 38..40 (six method references are inserted before them)
for o, n in ((34, 40), (33, 39), (32, 38)):
    assert s.count("[%d]" % o) == 2, o
    s = s.replace("[%d]" % o, "[%d]" % n)

# ---- header: affiliation as two lines
rep("H. Talleb (1)\n\n(1) Sorbonne Université, Université Paris-Saclay, CNRS, CentraleSupélec, Laboratoire de Génie Électrique et Électronique de Paris (GeePs), 91192 Gif-sur-Yvette, France.",
    "H. Talleb (1,2)\n\n(1) Sorbonne Université, CNRS, Laboratoire de Génie Electrique et Electronique de Paris, 75252, Paris, France\n\n(2) Université Paris-Saclay, CentraleSupélec, CNRS, Laboratoire de Génie Electrique et Electronique de Paris, 91192, Gif-sur-Yvette, France")

# ---- abstract
ab_old = s[s.index("## Abstract\n\n") + len("## Abstract\n\n"):s.index("\n\n## 1. Introduction")]
ab_new = (
    "The ampullae of Lorenzini let sharks and rays detect fields of a few nanovolts per centimetre and, through the motional field of swimming, the geomagnetic field. "
    "This paper asks how much the gel canal of an ampulla increases the signal delivered to its receptor, whether the measured frequency tuning follows from the passive structure of the organ, and how two body plans read a navigation field and a prey field. "
    "Existing models answer with a computed number whose numerical error is not known. "
    "Here the animal is one conduction problem in which gel canal, body tissue and seawater are three conductivities. "
    "It is solved twice, once for the potential and once for the current, which gives an upper and a lower bound on the access conductance of the ampulla: each case is reported as an interval that contains the exact value. "
    "With the gel canal the interval is [0.5757, 0.6028] siemens per metre of depth, and without it [0.3529, 0.3667]. "
    "These are two different configurations and their intervals do not overlap, so the canal raises the conductance whatever the numerical error, by a factor guaranteed to lie in [1.57, 1.71]. "
    "The receptor voltage varies by a factor of six with field direction, so an array of ampullae reads field direction. "
    "Adding the capacitive sensory epithelium gives a band-pass with corners at 0.2 and 8 hertz peaking near 1.3 hertz, the tuning measured in ampullary afferents. "
    "On surface models of a great hammerhead (Sphyrna mokarran) and a manta ray (Mobula birostris), swimming at one metre per second in a fifty microtesla field puts the magnetic modality about a hundred times above threshold. "
    "The wide cephalofoil turns a uniform navigation field into a large lateral baseline, whereas the compact manta array reads a smaller baseline and a forward-focused prey response, so the two stimuli leave different spatial signatures on the array. "
    "Read in reverse, the model gives the electrical visibility of a body in seawater as a conductivity contrast.")
s = s.replace(ab_old, ab_new)

# ---- introduction
p1_end = "so the organ is, physically, a conduction problem in a piecewise-conductive body."
rep(p1_end, p1_end + "\n\n"
    "This paper asks three questions about that conduction problem. First, by how much does the gel canal increase the signal delivered to the receptor, compared with the same path through body tissue alone, and can the answer be given with a guaranteed numerical error? Second, does the band-pass frequency response measured in ampullary afferents follow from the passive electrical structure of the organ, without a fitted filter? Third, do two very different body plans, a hammerhead shark and a manta ray, read a uniform navigation field and a local prey field differently, and by how much?\n\n"
    "The answers, obtained in section 3, are the following. The canal multiplies the access conductance of the ampulla by a factor that is guaranteed to lie between 1.57 and 1.71. A band-pass with corners at 0.2 and 8 hertz and a peak near 1.3 hertz follows from the capacitance of the sensory membrane and the time constant of the skin and canal wall. A fourfold difference in the lateral span of the array changes the navigation signal by a factor of 1.6 and the prey signal by a factor of 1.9, and the two stimuli leave different spatial patterns on the array. The rest of this introduction places these questions in the literature and states what is new.")
rep("Three things about that problem have been studied largely apart from one another.",
    "The three aspects behind these questions have been studied largely apart from one another.")
rep(" This journal has itself published a theory of the compass sense built on the same organ [29].",
    " A theory of the compass sense built on the same organ has also been proposed [29].")
rep("What none of that supplies is an error bar. The quantities",
    "None of these models supplies a bound on its numerical error. The quantities")
old5 = s[s.index("I remove that caveat."):s.index("## 2. Model")]
new5 = (
    "I remove that caveat for the first question. The conduction problem is solved twice on the same mesh, by two standard finite-element formulations, one with the electric potential as unknown and one with the current density as unknown [30]. The first gives a value of the access conductance that is known to be too high, and the second a value that is known to be too low; this pair of bounds is the hypercircle method of Prager and Synge [31], [32]. The exact conductance of the model lies between the two. Each configuration is therefore reported as an interval, written [lower bound, upper bound], and not as a single number. Two configurations are compared, the ampulla with its gel canal and the same geometry without it, so two intervals are reported. When the two intervals do not overlap, every value allowed for the first configuration is larger than every value allowed for the second, and the comparison holds for the exact solution of the model, whatever the numerical error. Section 2.3 explains how to read these intervals. The guarantee concerns the numerical error only: it does not say how well the geometry and the conductivities of the model represent a real animal, which is discussed in section 4.\n\n"
    "Relative to the literature above, the following is not new: the description of the ampulla as a conduction problem, the equivalent circuit of the canal and of the membrane, the dipole model of the prey and the motional-field model of navigation. The following is new. First, guaranteed two-sided bounds on the access conductance of the ampulla, which is, to my knowledge, the first error-bounded treatment of this organ. Second, a check that the measured band-pass tuning is consistent with the same parameter set, using a lumped model of the sensory membrane and of the canal wall. Third, the electric and the magnetic stimulus applied to the same model and the same array, and referred to the same behavioural threshold, so that their spatial signatures can be compared directly. Fourth, a comparison of two extreme body plans, a hammerhead shark and a manta ray, on photogrammetric surface models. Fifth, the inverse reading of the same model: the electrical visibility of a body in seawater is set by its conductivity contrast, so that a conductivity-matched coating cancels the signature the sense reads while an insulating one increases it.\n\n"
    "Section 2 describes the model and the numerical method, section 3 gives the results in the order of the three questions, and section 4 discusses the limitations.\n\n")
s = s.replace(old5, new5)

rep("where it carries the tuning of section 2.3.", "where it carries the tuning of section 2.4.")

# ---- equations 3..8 of the submitted version become 7..12
for n in range(8, 2, -1):
    pat = re.compile(r"^(.*=.*) \(%d\)$" % n, re.M)
    hits = list(pat.finditer(s))
    assert len(hits) == 1, (n, len(hits))
    m = hits[0]
    s = s[:m.start()] + m.group(1) + " (%d)" % (n + 4) + s[m.end():]

# ---- section 2.2 rewritten, new section 2.3
a = s.index("### 2.2. Discrete geometric method and guaranteed energy bounds")
b = s.index("### 2.3. The canal, the sensory membrane and the frequency response")
new22 = """### 2.2. Numerical method: two finite-element solves that bracket the access conductance

The guaranteed bounds are computed on a plane model of one ampulla. The domain is a square of side 40 mm, with body tissue below a skin line at 30 mm and seawater above it. A gel canal 0.8 mm wide runs for 14.2 mm from a pore electrode at the skin to a receptor electrode in the tissue; each electrode is a rectangle 1 mm wide and 0.6 mm high. In this model the potential phi satisfies current conservation,

div(sigma grad phi) = 0 (2)

with phi equal to one volt on the pore electrode, zero on the receptor electrode, and no current through the outer boundary. The quantity of interest is the access conductance G, the current that flows between the two electrodes per volt applied. It equals the power dissipated for one volt,

G = integral of sigma |grad phi|^2 dA (3)

Because the model is plane, G is a conductance per unit depth, in siemens per metre. The computation has four steps. All of them are standard in finite-element analysis, and textbook accounts of the two formulations and of the bounds they give can be found in [33] and [34].

Step 1, mesh. The domain is divided into triangles by a Delaunay triangulation with an element size h of 0.4 mm, equal to the half-width of the canal. This gives 20,092 triangles, 10,297 nodes and 30,390 edges. The two electrodes are cut out of the mesh, so that their boundaries are mesh edges on which the potential is imposed. Each triangle carries one conductivity, that of the material it lies in.

Step 2, potential solve, upper bound. The potential is approximated by a continuous function phi_h that is linear in each triangle, with one unknown per node. The unknowns are found by minimising the dissipated power, which leads to a sparse symmetric linear system of 10,193 equations. In the vocabulary of the discrete geometric method [30], [35], this is the primal formulation, with the potential on the nodes of the triangulation and the current through the edges of its circumcentric dual; on a triangular mesh its matrix is identical to that of linear finite elements [35]. By Dirichlet's principle, the exact potential is, among all potentials that take the imposed values on the electrodes, the one that dissipates the least power. The computed potential is one of these admissible potentials, so its dissipated power cannot be smaller than the exact one:

G <= G_upper = integral of sigma |grad phi_h|^2 dA (4)

Step 3, current solve, lower bound. The current density is approximated directly, with lowest-order Raviart-Thomas elements [36], [37]: one unknown per mesh edge, equal to the current that crosses that edge, and one multiplier per triangle, which enforces that the net current leaving the triangle is zero. The computed current density J_h is therefore conserved exactly, in every triangle and across every edge, and it does not cross the outer boundary. For any current density with these two properties, the integral of |J_h + sigma grad phi|^2 / sigma over the domain is non-negative, and expanding it gives, after one integration by parts,

G >= G_lower = 2 I_h - integral of |J_h|^2 / sigma dA (5)

where I_h is the current that J_h takes from the pore electrode. This is the complementary, or Thomson, principle.

Step 4, bracket. The two results enclose the exact conductance of the model,

G_lower <= G <= G_upper (6)

The two bounds come from two separate computations on the same mesh. Neither involves a safety factor, a calibration or an extrapolation, and the interval narrows when the mesh is refined (supplementary information, Table S1). The linear systems are solved by sparse direct factorisation in double precision. Their relative residuals are below 2 x 10^-14, about twelve orders of magnitude below the width of the interval, so rounding error is not accounted for separately. The three-dimensional results of sections 3.4 and 3.5 use the potential solve of step 2 only, on tetrahedra, and therefore carry no bracket.

### 2.3. How to read the guaranteed intervals

An interval [a, b] in this paper has the following meaning: for the model as stated, the exact value of the quantity is at least a and at most b. The lower end comes from the current solve of step 3 and the upper end from the potential solve of step 2. The width of the interval measures the numerical error of the mesh, and it decreases when the mesh is refined.

Two intervals appear in section 3.1 because two physical configurations are computed: the ampulla with its gel canal, and the same geometry in which the canal is given the conductivity of body tissue, that is, an ampulla without a canal. They are not two estimates of one quantity. Each configuration has its own access conductance and therefore its own interval, [0.5757, 0.6028] siemens per metre with the canal and [0.3529, 0.3667] without it.

That these two intervals do not overlap is the result. The smallest value allowed with the canal, 0.5757, is larger than the largest value allowed without it, 0.3667, so the canal raises the access conductance whatever the numerical error. If the intervals had overlapped, the computation could not have said which conductance is the larger, and the mesh would have had to be refined. The gain is the ratio of the two conductances. Its smallest possible value is the lower bound with the canal divided by the upper bound without it, 0.5757/0.3667, about 1.57, and its largest possible value is 0.6028/0.3529, about 1.71. All intervals are rounded outward, lower bounds down and upper bounds up, and the gain interval [1.57, 1.71] is formed from the unrounded bounds.

A control case shows the opposite situation. When the gel is given the conductivity of the tissue, the two configurations are the same problem and the true gain is exactly one. The computed gain interval is then [0.96, 1.04], which contains one: the method does not report an effect where there is none (section 4 and supplementary information).

"""
s = s[:a] + new22 + s[b:]
rep("### 2.3. The canal, the sensory membrane and the frequency response",
    "### 2.4. The canal, the sensory membrane and the frequency response")
rep("### 2.4. Electric and magnetic stimuli", "### 2.5. Electric and magnetic stimuli")
rep("### 2.5. Anatomical geometries and meshes (figure 1)",
    "### 2.6. Anatomical geometries and meshes (figure 1)")

# ---- section 3.1
rep("With the gel canal it is enclosed in [0.576, 0.603] siemens per metre of depth, a half-width of 2.3 per cent, and without it in [0.353, 0.367]. The two intervals are disjoint, so the funnelling gain is itself bracketed, and guaranteed to lie in [1.57, 1.71].",
    "With the gel canal it is enclosed in [0.5757, 0.6028] siemens per metre of depth, a half-width of 2.3 per cent, and without it in [0.3529, 0.3667]. These are the intervals of two different configurations (section 2.3), and they do not overlap, so the funnelling gain is itself bracketed, and guaranteed to lie in [1.57, 1.71].")
rep("The certified access conductance makes this quantitative and guaranteed.",
    "The bounds on the access conductance make this quantitative and guaranteed.")

# ---- six method references
newrefs = """[32] W. Prager and J. L. Synge, "Approximations in elasticity based on the concept of function space," Quart. Appl. Math., vol. 5, no. 3, pp. 241-269, 1947. doi:10.1090/qam/25902

[33] D. Braess, Finite Elements: Theory, Fast Solvers, and Applications in Solid Mechanics, 3rd ed. Cambridge, U.K.: Cambridge Univ. Press, 2007. doi:10.1017/CBO9780511618635

[34] A. Bossavit, Computational Electromagnetism: Variational Formulations, Complementarity, Edge Elements. San Diego, CA, USA: Academic Press, 1998.

[35] Z. Ren and X. Xu, "Dual discrete geometric methods in terms of scalar potential on unstructured mesh in electrostatics," IEEE Trans. Magn., vol. 50, no. 2, pp. 37-40, 2014. doi:10.1109/TMAG.2013.2280452

[36] P. A. Raviart and J. M. Thomas, "A mixed finite element method for 2-nd order elliptic problems," in Mathematical Aspects of Finite Element Methods, Lecture Notes in Mathematics, vol. 606. Berlin, Germany: Springer, 1977, pp. 292-315. doi:10.1007/BFb0064470

[37] D. Boffi, F. Brezzi, and M. Fortin, Mixed Finite Element Methods and Applications. Berlin, Germany: Springer, 2013. doi:10.1007/978-3-642-36519-5

"""
i = s.index("[38] C. N. Bedore and S. M. Kajiura")
s = s[:i] + newrefs + s[i:]
s = s.replace("\n\n\n[39]", "\n\n[39]")
assert "—" not in s and "–" not in s

open(os.path.join(HERE, "ARTICLE_LORENZINI_v2_EN.md"), "w", encoding="utf8").write(s)

# ---- checks printed for the author
ab = s[s.index("## Abstract"):s.index("## 1. Introduction")]
print("abstract words:", len(ab.split()) - 2)
body = s[:s.index("## References")]
order = []
for m in re.finditer(r"\[(\d+)\]", body):
    n = int(m.group(1))
    if n not in order:
        order.append(n)
print("citations in order of first appearance:", order == sorted(order), "| cited:", len(order),
      "| listed:", len(re.findall(r"^\[\d+\] ", s, re.M)))
print("sections cited:", sorted(set(re.findall(r"section \d\.\d", body))))
print("equation lines:", re.findall(r"\((\d+)\)$", s, re.M))
