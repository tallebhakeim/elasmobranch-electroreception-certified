# -*- coding: utf-8 -*-
"""Build the Physical Review E manuscript (.docx) with the builder of the JTB version.

    python3 make_pre_source.py && python3 build_pre.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
# build_jtb.py sits next to this file in the public repository.
JTB = HERE if os.path.exists(os.path.join(HERE, "build_jtb.py")) else os.path.join(
    HERE, "..", "..", "Journal_of_Theoretical_Biology")
sys.path.insert(0, JTB)
import build_jtb as B  # noqa: E402

B.SRC = os.path.join(HERE, "ARTICLE_LORENZINI_PRE_EN.md")
B.OUT = os.path.join(HERE, "Talleb_Electroreception_PRE.docx")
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
                  .replace("eq. (6)", "eq. (10)").replace("see SI S4", "see Supplemental Material [38]")
                  for c in row) for row in B.TABLE1]
B.CAP[4] = B.CAP[4].replace("equations (4) and (5)", "equations (8) and (9)")
assert "(8) and (9)" in B.CAP[4]
B.GREEK += [(">=", "≥"), (r"(?<![A-Za-z])phi(?![A-Za-z])", "φ")]

if __name__ == "__main__":
    B.build_manuscript()
