# Certified field model of elasmobranch electroreception

Code and data for

> An error-bounded field model of elasmobranch electroreception: canal funnelling, frequency
> tuning and the effect of body plan in a hammerhead shark and a manta ray. H. Talleb.

Every figure and every number in the article is produced by the scripts here. Nothing is
transcribed by hand: the tables of the supplementary information are generated directly from
the output of the sensitivity campaign.

## Reproduce everything

```
pip install -r requirements.txt
python3 reproduce_all.py
```

About five minutes. The run reports what succeeded, what was skipped and why, and writes
`reproduce_all.log`.

## What is where

| Path | Contents |
|---|---|
| `dgm/` | frozen subset of the field engine (5 modules), see `dgm/__init__.py` |
| `scripts/` | the model and figure scripts for the article |
| `sensitivity_lorenzini.py` | the sensitivity and robustness campaign |
| `make_sensitivity_figures.py` | figures S1 to S4 |
| `build_si.py`, `build_jtb.py` | the supplementary information and the manuscript as first submitted (August 2026) |
| `make_v2_source.py`, `make_pre_source.py`, `build_sm.py`, `build_pre.py` | the revised manuscript (December 2026) and its Supplemental Material; they supersede the two above |
| `make_biosystems_source.py`, `build_biosystems.py`, `build_sm_biosystems.py` | the current manuscript and its Supplementary Material (27 December 2026); they supersede the December ones for the three-dimensional levels |
| `real3d_levels.json`, `real3d_convergence.json` | the three-dimensional receptor levels on five mesh draws, and their refinement from 20 to 10 mm |
| `reproduce_all.py` | entry point, runs all of the above in order |
| `meshes/` | the two surface models, see `meshes/README.md` |
| `LICENSE` | MIT for the code; the surface models keep their own CC BY-NC 4.0 |

## The method, in one paragraph

The organ is treated as an electroquasistatic conduction problem. The discrete geometric
method writes the field laws on a primal Delaunay mesh and its circumcentric dual, so the
topological operators are exact and only the constitutive (Hodge) operator is approximate. A
primal solve in the potential over-estimates the dissipated energy; a complementary,
divergence-conforming RT0 flux solve under-estimates it. The exact value lies between them.
This is what lets a comparison be settled outright: when the bracket computed with the gel
canal and the bracket computed without it are disjoint, the ordering holds for the exact
solution and not merely for the computed one.

## Revision of December 2026 (v1.1.0)

The revised manuscript states the research questions first, writes out the two finite-element
solves step by step, and explains how to read the intervals. One correction concerns the
numbers: guaranteed intervals are now rounded outward (lower bounds down, upper bounds up).
The first version rounded to nearest, which printed [0.576, 0.603] and [0.353, 0.367] where
the computed lower bounds are 0.57572 and 0.35296. The computation itself is unchanged, and
so is the gain interval [1.57, 1.71].

## Correction of 27 December 2026 (v1.2.0): the three-dimensional levels

Up to v1.1.0 the receptor voltages on the two surface models (hammerhead and manta) came from
a single tetrahedral mesh with an element size of 20 mm. They are point values and carry no
bound, and a single mesh gave no measure of their numerical error. `scripts/lorenzini_real.py`
now solves five mesh draws at 15 mm and reports the mean and the range, and
`python3 scripts/lorenzini_real.py --convergence` refines one draw from 20 to 10 mm (about
fifteen minutes, not part of `reproduce_all.py`; its output `real3d_convergence.json` is
committed).

What changed in the article: the navigation baseline at the wing tips of the hammerhead is
7.9 uV (it was printed as 8.7, one tip of one mesh); the prey peak is given with its range and
is stated not to be converged (it was printed as 214 nV, the highest value of the series); the
ratio of prey peaks between the two animals is no longer claimed (it was printed as 1.9); the
"factor of thirteen from centre to tip" is withdrawn, the central value being mesh error. The
ratio of 1.6 in navigation baseline between the two body plans stands. The canal radius of the
three-dimensional meshes, 20 mm, is now stated. Nothing changes in the guaranteed intervals of
the plane model.

The run is now reproducible from one execution to the next: the generator that trimesh uses
for ambiguous rays is seeded.

## Surface models

The great hammerhead (*Sphyrna mokarran*) and manta ray (*Mobula birostris*) surface models
are by DigitalLife3D (digitallife3d.org) under CC BY-NC 4.0. See `meshes/README.md`. The two
scripts that need them are skipped with an explicit message when they are absent, so the rest
of the pipeline still runs.

## Licence

The code is under the MIT licence, so anyone reviewing or extending the article can run,
modify and redistribute it without asking. The two surface models under `meshes/` are not
mine to relicense: they stay under CC BY-NC 4.0, their author's terms. See `LICENSE`.

## On tool use

A generative artificial-intelligence assistant was used while developing this code and
drafting the article, and this is declared in the manuscript. No figure, number or table is
produced by that assistant: each is the output of the deterministic, seeded scripts in this
repository, which is why the repository exists.
