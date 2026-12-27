# -*- coding: utf-8 -*-
"""Build the BioSystems manuscript and Highlights (.docx) with the builder of the JTB version.

    python3 make_biosystems_source.py && python3 build_biosystems.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# build_jtb.py sits next to this file in the public repository.
JTB = HERE if os.path.exists(os.path.join(HERE, "build_jtb.py")) else os.path.join(
    HERE, "..", "..", "Journal_of_Theoretical_Biology")
sys.path.insert(0, JTB)
import build_jtb as B  # noqa: E402

B.SRC = os.path.join(HERE, "ARTICLE_LORENZINI_BIOSYSTEMS_EN.md")
B.OUT = os.path.join(HERE, "Talleb_Electroreception_BioSystems.docx")
B.OUT_HL = os.path.join(HERE, "Highlights_BioSystems.docx")
B.FIGDIR = os.path.join(JTB, "figures")

old = B.EQ_LATEX
B.EQ_LATEX = {
    1: old[1],
    2: r"\nabla\cdot(\sigma\,\nabla\varphi) = 0",
    3: r"G = \int_{\Omega} \sigma\,|\nabla\varphi|^{2}\,\mathrm{d}A",
    4: r"G \le G_{\mathrm{upper}} = \int_{\Omega} \sigma\,|\nabla\varphi_h|^{2}\,\mathrm{d}A",
    5: r"G \ge G_{\mathrm{lower}} = 2\,I_h - \int_{\Omega} \frac{|\mathbf{J}_h|^{2}}{\sigma}\,\mathrm{d}A",
    6: r"G_{\mathrm{lower}} \le G \le G_{\mathrm{upper}}",
}
for n in range(3, 9):
    B.EQ_LATEX[n + 4] = old[n]

B.TABLE1 = [tuple(c.replace("section 2.3", "section 2.4").replace("eq. (5)", "eq. (9)")
                  .replace("eq. (6)", "eq. (10)").replace("see SI S4", "see Supplementary Material")
                  for c in row) for row in B.TABLE1]
B.CAP[4] = B.CAP[4].replace("equations (4) and (5)", "equations (8) and (9)")
assert "(8) and (9)" in B.CAP[4]
# Three-dimensional runs (27 December 2026): mean and range over five mesh draws.
B.CAP[1] = B.CAP[1].replace("resolving tissue, seawater and the gel canals",
                            "showing tissue, seawater and the gel canals; the canal radius "
                            "is comparable to the element size (inset)")
B.CAP[5] = B.CAP[5].replace("while a prey dipole gives a localised peak.",
                            "while a prey dipole gives a low, broad profile. Values are means "
                            "over five mesh draws; the bars give the smallest and the largest.")
B.CAP[6] = B.CAP[6] + (" Values are means over five mesh draws; the bars give the smallest "
                       "and the largest.")
assert "inset" in B.CAP[1] and "five mesh draws" in B.CAP[5]
_i = [r[0] for r in B.TABLE1].index("Canal radius")
B.TABLE1 = (B.TABLE1[:_i+1]
            + [("Canal radius in the 3-D meshes", "", "20 mm", "set by the element size, section 2.6"),
               ("Canal length in the 3-D meshes", "", "60 mm", "section 2.6"),
               ("Element size of the 3-D meshes", "h", "15 mm", "section 2.6")]
            + B.TABLE1[_i+1:])
B.GREEK += [(">=", "≥"), (r"(?<![A-Za-z])phi(?![A-Za-z])", "φ")]
B.HIGHLIGHTS = [
    "One conduction model gives electric and magnetic sensitivity of an ampulla array.",
    "Two energy bounds enclose the access conductance of an ampulla of Lorenzini.",
    "The gel canal raises it by a guaranteed factor between 1.57 and 1.71.",
    "A capacitive sensory membrane gives the measured band-pass near 1.3 hertz.",
    "Hammerhead and manta body plans read the same fields with different patterns.",
]
assert all(len(h) <= 85 for h in B.HIGHLIGHTS), [len(h) for h in B.HIGHLIGHTS]

if __name__ == "__main__":
    B.build_manuscript()
    B.build_highlights()
