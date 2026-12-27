"""Real anatomical meshes (CC BY-NC, DigitalLife3D / Jer Bot) for the electroreception study:
a great hammerhead shark (Sphyrna mokarran) and a manta ray (Mobula birostris).

Both raw meshes share an orientation: long axis = z (anterior at +z), dorsal = +y, lateral = x.
We reorient to a body frame X=anterior(+ forward), Y=lateral, Z=dorsoventral(+ dorsal), scale to a
head-sized model, and place ampullae anatomically: across the ventral cephalofoil for the
hammerhead (the wide 'hammer' that spreads the electrosensory array), and ventral around the mouth
for the manta. The certified DGM conduction engine then gives the electric (prey dipole) and
magnetic (motional v x B) receptor levels, on the real geometry.
"""
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import trimesh

# Surface models are looked up in the article folder first, so the results stay reproducible
# once the meshes are archived next to the manuscript, and only then in ~/Downloads. Set
# LORENZINI_MESHES to override. Source: DigitalLife3D (digitallife3d.org), CC BY-NC 4.0.
MESH_DIRS = [
    os.environ.get("LORENZINI_MESHES", ""),
    # meshes/ next to this script's parent: this is where they sit in the public repository,
    # so a reviewer who clones it finds them without setting anything.
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "meshes"),
    os.path.expanduser("~/Downloads"),
]
PATTERNS = {"hammerhead": ["*hammerhead*.obj", "*hammerhead*/*.gltf", "*hammerhead*/*.glb"],
            "manta": ["*manta*.obj", "*manta*/*.gltf", "*manta*/*.glb", "*manta*.glb"]}


def find_mesh(species):
    for d in MESH_DIRS:
        if not d or not os.path.isdir(d):
            continue
        for pat in PATTERNS[species]:
            hits = sorted(glob.glob(os.path.join(d, pat)))
            if hits:
                return hits[0]
    raise FileNotFoundError(
        f"no {species} surface model found. Looked in: "
        + ", ".join(d for d in MESH_DIRS if d)
        + ". Download it from DigitalLife3D (digitallife3d.org, CC BY-NC 4.0) and put it in "
          "the article folder, or point LORENZINI_MESHES at it.")


HAMMER = None           # resolved lazily by load(), so importing this file never fails
MANTA = None
L_TARGET = 1.0          # scale longest body extent to this (m); head features then ~ dm


def reorient(m):
    """Permute raw (x,y,z) -> body frame (X=anterior, Y=lateral, Z=dorsoventral)."""
    v = m.vertices.copy()
    V = np.c_[v[:, 2], v[:, 0], v[:, 1]]      # X=old z (anterior), Y=old x (lateral), Z=old y (dorsal)
    out = trimesh.Trimesh(vertices=V, faces=m.faces, process=False)
    s = L_TARGET / out.extents.max()
    out.apply_scale(s)
    out.apply_translation(-out.bounds.mean(0))   # centre
    return out


def load(species):
    f = find_mesh(species)
    print(f"  [{species}] {f}")
    return reorient(trimesh.load(f, force="mesh"))


CANAL_LEN = 0.06*L_TARGET


def ampullae(species, mesh):
    """Anatomical ampullae spread laterally across the front-ventral skin. For each target (X,Y) we
    read the real ventral surface height (the lowest mesh vertices in that column) as the pore, and
    run the canal straight up into the body (the receptor). Clean lateral spread, real ventral skin."""
    b = mesh.bounds; Xf = b[1, 0]; V = mesh.vertices; n = 9
    if species == "hammerhead":
        span = 0.42*(b[1, 1]-b[0, 1]); rad = 0.05*L_TARGET
        targ = [(Xf - 0.08*(b[1, 0]-b[0, 0]) - 0.12*abs(y), y) for y in np.linspace(-span, span, n)]
    else:
        span = 0.10*(b[1, 1]-b[0, 1]); rad = 0.04*L_TARGET
        targ = [(Xf - 0.05*(b[1, 0]-b[0, 0]), y) for y in np.linspace(-span, span, n)]
    out = []
    for (xx, yy) in targ:
        near = (np.abs(V[:, 0]-xx) < rad) & (np.abs(V[:, 1]-yy) < rad)
        zv = np.percentile(V[near, 2], 8) if near.sum() > 3 else b[0, 2]   # ventral skin height
        pore = np.array([xx, yy, zv])
        recv = pore + np.array([0, 0, CANAL_LEN])     # canal runs up into the body
        out.append((yy, pore, recv))
    return out


def head_box(species, mesh):
    """A sub-box around the head, where we build the fine conduction mesh (keeps np bounded)."""
    b = mesh.bounds
    amp = ampullae(species, mesh)
    pores = np.array([p for _, p, _ in amp] + [r for _, _, r in amp])
    c = pores.mean(0)
    half = np.array([0.22, 0.30, 0.18])*L_TARGET
    if species == "manta":
        half = np.array([0.18, 0.18, 0.14])*L_TARGET
    return c, half, amp


import lorenzini_shark as LS
from scipy.spatial import Delaunay
from dgm.mesh3d import TetMesh

# Figure output directory. Defaults to the article folder, overridable so the repository
# runs anywhere (a hard-coded absolute path is not reproducible for a third party).
FIGDIR = os.environ.get("LORENZINI_FIGDIR", os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figures"))
os.makedirs(FIGDIR, exist_ok=True)


SIG_SW, SIG_TIS, SIG_GEL = LS.SIG_SW, LS.SIG_TIS, LS.SIG_GEL
R_CAN = 0.020*L_TARGET
THRESH = LS.THRESH; B_EARTH = LS.B_EARTH; V_SWIM = LS.V_SWIM
PREY_DIPOLE = LS.PREY_DIPOLE


def build_real(species, mesh, amp, h=0.020, seed=0):
    rng = np.random.default_rng(seed)
    c, half, _ = head_box(species, mesh)
    lo, hi = c-half, c+half
    grid = [np.arange(lo[i], hi[i]+h, h) for i in range(3)]
    GX, GY, GZ = np.meshgrid(*grid); P = np.c_[GX.ravel(), GY.ravel(), GZ.ravel()]
    inbox = np.all((P > lo+1e-9) & (P < hi-1e-9), axis=1)    # keep face nodes exactly on the box faces
    P[inbox] += h*0.25*rng.standard_normal(P[inbox].shape)
    extra = []
    for _, pore, recv in amp:
        for s in np.linspace(0, 1, 12):
            extra.append(pore + s*(recv-pore) + rng.normal(0, R_CAN*0.4, 3))
    P = np.unique(np.round(np.vstack([P, np.array(extra)]), 5), axis=0)
    # trimesh re-casts ambiguous rays in a direction drawn from numpy's global generator;
    # seed it, otherwise two runs of the same seed classify a few nodes differently.
    np.random.seed(seed)
    in_node = mesh.contains(P)
    m = TetMesh(P, Delaunay(P).simplices)
    inside = in_node[m.tets].mean(1) >= 0.5
    cen = m.points[m.tets].mean(1)
    sig = np.where(inside, SIG_TIS, SIG_SW)
    for _, pore, recv in amp:
        dd = recv-pore; L2 = float(dd@dd)
        t = np.clip(((cen-pore)@dd)/L2, 0, 1); proj = pore + t[:, None]*dd
        sig = np.where(np.linalg.norm(cen-proj, axis=1) < R_CAN, SIG_GEL, sig)
    return m, sig, (lo, hi), inside


# Element size and mesh draws of the three-dimensional runs. The interior nodes are jittered
# by a seeded pseudo-random offset, so each seed is a different mesh of the same geometry.
# The receptor voltages are point values and are not bracketed: they are reported as the mean
# and the range over the draws, and the refinement run (--convergence) shows how they move
# with the element size.
H_3D = 0.015
SEEDS = (0, 1, 2, 3, 4)
H_CONV = (0.020, 0.015, 0.012, 0.010)
OUTDIR = os.environ.get("LORENZINI_OUTDIR", os.path.dirname(FIGDIR))


def solve_species(species, h=H_3D, seed=0):
    mesh = load(species); amp = ampullae(species, mesh)
    m, sig, box, inside = build_real(species, mesh, amp, h=h, seed=seed)
    print(f"  {species}: h={h*1e3:.0f} mm seed={seed} np={m.np} nt={m.nt}", flush=True)
    K, bnd, free, lu = LS.factor(m, sig, box)
    # reference: a deep tissue node near the body interior
    incen = m.points[m.tets][inside].mean(1).mean(0)
    ref = int(np.argmin(np.sum((m.points-incen)**2, axis=1)))

    def vr(phi): return np.array([phi[LS.nidx(m, r)] - phi[ref] for _, _, r in amp])
    Emot = V_SWIM*B_EARTH
    VrB = vr(LS.solve_uniform(m, K, bnd, free, lu, np.array([0.0, Emot, 0.0])))
    # prey: a current dipole in the water just in front of (and below) the ampulla array
    ac = np.array([p for _, p, _ in amp]).mean(0)
    prey = ac + np.array([0.08*L_TARGET, 0, -0.04*L_TARGET])
    dd = 0.05*L_TARGET; I = PREY_DIPOLE/dd
    VrE = vr(LS.solve_dipole(m, K, bnd, free, lu, prey+[0, dd/2, 0], prey-[0, dd/2, 0], I))
    pores = np.array([p for _, p, _ in amp])
    return dict(species=species, ys=np.array([a[0] for a in amp]), VrB=VrB, VrE=VrE, pores=pores,
                surf=mesh, m=m, sig=sig, amp=amp, Emot=Emot, h=h, seed=seed)


def summary(B, E):
    """Three scalars of one run, in nV: navigation baseline at the two outermost ampullae
    (their mean), at the central ampulla, and the largest prey response."""
    B, E = np.abs(B)*1e9, np.abs(E)*1e9
    return dict(nav_tip=float((B[0]+B[-1])/2), nav_centre=float(B[len(B)//2]),
                prey_max=float(E.max()))


def solve_ensemble(species, h=H_3D, seeds=SEEDS):
    """Same geometry, several mesh draws. Returns the first run (mesh, figure 1) with the
    per-ampulla mean, minimum and maximum of |Vr| over the draws."""
    runs = [solve_species(species, h=h, seed=s) for s in seeds]
    d = runs[0]
    for k in ("VrB", "VrE"):
        A = np.abs(np.array([r[k] for r in runs]))
        d[k+"_all"] = A; d[k] = A.mean(0); d[k+"_lo"] = A.min(0); d[k+"_hi"] = A.max(0)
    d["runs"] = [dict(seed=r["seed"], np=int(r["m"].np), nt=int(r["m"].nt),
                      **summary(r["VrB"], r["VrE"])) for r in runs[1:]]
    d["runs"].insert(0, dict(seed=seeds[0], np=int(d["m"].np), nt=int(d["m"].nt),
                             **summary(d["VrB_all"][0], d["VrE_all"][0])))
    return d


def _stat(v):
    v = np.asarray(v, float)
    return dict(mean=float(v.mean()), min=float(v.min()), max=float(v.max()))


def write_levels(R):
    import json
    out = dict(h_mm=H_3D*1e3, seeds=list(SEEDS), canal_radius_mm=R_CAN*1e3,
               canal_length_mm=CANAL_LEN*1e3, body_length_m=L_TARGET)
    for sp, d in R.items():
        out[sp] = dict(runs=d["runs"],
                       VrB_nV=(d["VrB_all"]*1e9).round(1).tolist(),
                       VrE_nV=(d["VrE_all"]*1e9).round(1).tolist(),
                       **{k: _stat([r[k] for r in d["runs"]])
                          for k in ("nav_tip", "nav_centre", "prey_max")})
    out["ratio_nav_tip"] = _stat([a["nav_tip"]/b["nav_tip"] for a, b in
                                  zip(R["hammerhead"]["runs"], R["manta"]["runs"])])
    out["ratio_prey_max"] = _stat([a["prey_max"]/b["prey_max"] for a, b in
                                   zip(R["hammerhead"]["runs"], R["manta"]["runs"])])
    f = os.path.join(OUTDIR, "real3d_levels.json")
    json.dump(out, open(f, "w"), indent=1)
    print("-> real3d_levels.json")
    return out


def convergence():
    """Refinement at a fixed draw (seed 0). Slow: about fifteen minutes."""
    import json
    out = dict(seed=0, canal_radius_mm=R_CAN*1e3)
    for sp in ("hammerhead", "manta"):
        rows = []
        for h in H_CONV:
            r = solve_species(sp, h=h, seed=0)
            rows.append(dict(h_mm=h*1e3, np=int(r["m"].np), nt=int(r["m"].nt),
                             **summary(r["VrB"], r["VrE"])))
            print("   ", rows[-1], flush=True)
        out[sp] = rows
    json.dump(out, open(os.path.join(OUTDIR, "real3d_convergence.json"), "w"), indent=1)
    print("-> real3d_convergence.json")


ART = "/Users/talleb/Desktop/à faire/article/article 7"
COL = {"nav": "#185FA5", "prey": "#A32D2D"}


def fig_eb(d):  # Figure 5: E+B on the real hammerhead
    import matplotlib.pyplot as plt
    VrB, VrE, y = np.abs(d["VrB"])*1e9, np.abs(d["VrE"])*1e9, d["ys"]
    eB = np.array([VrB-d["VrB_lo"]*1e9, d["VrB_hi"]*1e9-VrB])
    eE = np.array([VrE-d["VrE_lo"]*1e9, d["VrE_hi"]*1e9-VrE])
    ek = dict(ecolor="0.2", elinewidth=0.9, capsize=2.5)
    fig, ax = plt.subplots(1, 2, figsize=(13, 5))
    x = np.arange(len(y)); w = 0.38
    ax[0].bar(x-w/2, VrB, w, yerr=eB, error_kw=ek, color=COL["nav"],
              label="B: navigation (v x B, uniform)")
    ax[0].bar(x+w/2, VrE, w, yerr=eE, error_kw=ek, color=COL["prey"],
              label="E: prey dipole")
    ax[0].axhline(THRESH*0.05*1e9, color="k", ls="--", lw=1, label="~receptor floor")
    ax[0].set_yscale("log"); ax[0].set_xlabel("ampulla (lateral position on the cephalofoil)")
    ax[0].set_ylabel("|receptor voltage| (nV)")
    ax[0].set_title("(a) Levels per ampulla on the hammerhead cephalofoil")
    ax[0].legend(fontsize=8); ax[0].grid(alpha=.3, axis="y")
    ax[1].errorbar(y, VrB, yerr=eB, fmt="o-", capsize=2.5, color=COL["nav"],
                   label="navigation (uniform)")
    ax[1].errorbar(y, VrE, yerr=eE, fmt="s-", capsize=2.5, color=COL["prey"],
                   label="prey (dipole)")
    ax[1].set_xlabel("ampulla lateral position Y (m)"); ax[1].set_ylabel("|receptor voltage| (nV)")
    ax[1].set_title("(b) The wide cephalofoil spreads the array:\nthe uniform field gives a V-shaped baseline, the prey a low, broad profile")
    ax[1].legend(fontsize=8); ax[1].grid(alpha=.3)
    fig.suptitle("Electric and magnetic levels on the great hammerhead surface model "
                 f"(mean of {len(d['runs'])} mesh draws, bars: range)", fontsize=12)
    fig.tight_layout(); fig.savefig(os.path.join(FIGDIR, "Fig_shark_EB.png"), dpi=125); plt.close(fig)
    print("-> Fig_shark_EB.png (hammerhead)")


def fig_compare(R):  # Figure 6: real hammerhead vs real manta
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 2, figsize=(13.5, 9))
    for col, sp in enumerate(("hammerhead", "manta")):
        d = R[sp]; VrB, VrE = np.abs(d["VrB"])*1e9, np.abs(d["VrE"])*1e9; n = len(VrB)
        x = np.arange(n); w = 0.38
        a = ax[0, col]
        ek = dict(ecolor="0.2", elinewidth=0.9, capsize=2.5)
        eB = np.array([VrB-d["VrB_lo"]*1e9, d["VrB_hi"]*1e9-VrB])
        eE = np.array([VrE-d["VrE_lo"]*1e9, d["VrE_hi"]*1e9-VrE])
        pm = np.mean([r["prey_max"] for r in d["runs"]])
        nt_ = np.mean([r["nav_tip"] for r in d["runs"]])
        a.bar(x-w/2, VrE, w, yerr=eE, error_kw=ek, color=COL["prey"], label="prey (dipole)")
        a.bar(x+w/2, VrB, w, yerr=eB, error_kw=ek, color=COL["nav"], label="navigation (v x B)")
        a.set_yscale("log"); a.set_xlabel("ampulla"); a.set_ylabel("|receptor voltage| (nV)")
        a.set_title(f"({'a' if col==0 else 'b'}) {sp.upper()}: per-ampulla levels\n"
                    f"prey peak {pm:.0f} nV, navigation at the tips {nt_/1e3:.1f} uV")
        a.legend(fontsize=8); a.grid(alpha=.3, axis="y")
        g = ax[1, col]; V = d["surf"].vertices
        g.scatter(V[::6, 0], V[::6, 1], s=0.4, c="#b9c4cc", alpha=.4)   # ventral (X-Y) outline
        vmax = max(VrE.max(), 1e-6)
        for (xx, yy), ve in zip(d["pores"][:, :2], VrE):
            g.scatter(xx, yy, s=30+260*ve/vmax, c=COL["prey"], zorder=5, edgecolor="k", linewidths=.3)
        g.set_aspect("equal"); g.set_xlabel("X anterior (m)"); g.set_ylabel("Y lateral (m)")
        g.set_title(f"({'c' if col==0 else 'd'}) {sp.upper()} ventral view, ampullae sized by prey response\n"
                    + ("wide cephalofoil spreads the array" if sp == "hammerhead" else "ventral cluster around the mouth"))
    fig.suptitle("Hammerhead vs manta on the two surface models: the body plan sets the detection geometry "
                 f"(mean of {len(R['hammerhead']['runs'])} mesh draws, bars: range)", fontsize=12.5)
    fig.tight_layout(); fig.savefig(os.path.join(FIGDIR, "Fig_ray_vs_shark.png"), dpi=125); plt.close(fig)
    print("-> Fig_ray_vs_shark.png (hammerhead vs manta)")


def _hull2d(pts):
    """Order 2 to 4 planar points into a simple polygon, by angle about their centroid."""
    c = pts.mean(0)
    return pts[np.argsort(np.arctan2(pts[:, 1]-c[1], pts[:, 0]-c[0]))]


def fig_mesh(d):  # Figure 1: the real tetrahedral mesh on the hammerhead
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    from matplotlib.patches import Patch
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    surf, m, sig, amp = d["surf"], d["m"], d["sig"], d["amp"]
    P, T = m.points, m.tets; cen = P[T].mean(1)
    b = surf.bounds

    fig = plt.figure(figsize=(13.6, 5.3))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.12], wspace=0.02,
                          left=0.01, right=0.99, bottom=0.10, top=0.86)

    # --- (a) the animal in seawater, with the ventral array -------------------------
    ax = fig.add_subplot(gs[0], projection="3d")
    ax.add_collection3d(Poly3DCollection(surf.vertices[surf.faces], alpha=0.16,
                                         facecolor="#9aa7b0", edgecolor="none"))
    for _, pore, recv in amp:
        ax.plot(*np.c_[pore, recv], color="#A32D2D", lw=2.2)
        ax.scatter(*pore, s=30, c="#A32D2D", depthshade=False)
    for i, s in enumerate("xyz"):
        getattr(ax, f"set_{s}lim")(b[0, i], b[1, i])
    # The body is long and thin, so the default framing spends most of the panel on empty
    # space. zoom pushes the box out to the panel edges; without it (a) reads as a margin.
    try: ax.set_box_aspect(b[1]-b[0], zoom=1.22)
    except TypeError: ax.set_box_aspect(b[1]-b[0])
    except Exception: pass
    ax.view_init(elev=70, azim=-90); ax.set_axis_off()
    ax.set_title("(a) Great hammerhead immersed in seawater,\nventral ampulla array on the cephalofoil",
                 fontsize=10)

    # --- (b) a horizontal slab of the mesh, drawn flat -------------------------------
    # The slab is a plane cut, so it is drawn in a 2D axes: a top-down 3D view of a flat
    # object wastes the panel and cannot be given an equal aspect ratio.
    canal = np.zeros(m.nt, bool)
    for _, pore, recv in amp:
        dd = recv-pore; L2 = float(dd@dd); t = np.clip(((cen-pore)@dd)/L2, 0, 1)
        canal |= np.linalg.norm(cen-(pore+t[:, None]*dd), axis=1) < R_CAN
    mat = np.full(m.nt, 0); mat[np.isclose(sig, SIG_TIS)] = 1; mat[canal] = 2
    fc = {0: "#cfe0ea", 1: "#c2a878", 2: "#d6452f"}
    zc = np.median(cen[:, 2]); slab = np.where(np.abs(cen[:, 2]-zc) < 0.02*L_TARGET)[0]
    polys = [_hull2d(P[T[ti]][:, :2]) for ti in slab]
    cols = [fc[mat[ti]] for ti in slab]

    ax2 = fig.add_subplot(gs[1])
    ax2.add_collection(PolyCollection(polys, facecolors=cols, edgecolors="0.45",
                                      linewidths=0.25))
    # Frame on the mesh itself, not on the whole animal: the conduction mesh covers the head
    # box only, and framing on the body bounds is what squashed this panel.
    sp = np.concatenate(polys)
    ax2.set_xlim(sp[:, 0].min(), sp[:, 0].max())
    ax2.set_ylim(sp[:, 1].min(), sp[:, 1].max())
    ax2.set_aspect("equal"); ax2.set_axis_off()
    ax2.set_title("(b) The real tetrahedral DGM mesh, horizontal slab,\n"
                  "resolving tissue, seawater and the gel canals", fontsize=10)

    # Inset: one canal at its own scale. The claim in the text is that the canals are
    # resolved, and at the scale of (b) nine millimetric canals read as a single band.
    _, pore, recv = amp[len(amp)//2]
    cx, cy = 0.5*(pore[0]+recv[0]), 0.5*(pore[1]+recv[1])
    w = 4.5*R_CAN
    axi = ax2.inset_axes([0.615, 0.60, 0.375, 0.375],
                         xlim=(cx-w, cx+w), ylim=(cy-w, cy+w),
                         xticks=[], yticks=[])
    axi.add_collection(PolyCollection(polys, facecolors=cols, edgecolors="0.45",
                                      linewidths=0.45))
    axi.set_aspect("equal")
    for s in axi.spines.values():
        s.set(edgecolor="0.35", linewidth=0.8)
    ax2.indicate_inset_zoom(axi, edgecolor="0.35", linewidth=0.8, alpha=0.9)
    # No anatomical dimension is quoted here on purpose: on these body-scale meshes the
    # canal radius is set equal to the element size, so the tube is only marginally
    # resolved. The certified brackets come from the refined two-dimensional study.
    axi.set_title("one canal, at the element scale", fontsize=7.5, pad=2)

    ax2.legend(handles=[Patch(facecolor=fc[1], label="tissue (0.3 S/m)"),
                        Patch(facecolor=fc[0], label="seawater (4 S/m)"),
                        Patch(facecolor=fc[2], label="gel canal (4 S/m)")],
               fontsize=8.5, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.01),
               frameon=False)

    fig.suptitle("Three-dimensional tetrahedral discretisation on a real great hammerhead head",
                 fontsize=12, y=0.965)
    fig.savefig(os.path.join(FIGDIR, "Fig_mesh3d.png"), dpi=130)
    plt.close(fig)
    print("-> Fig_mesh3d.png (hammerhead)")


if __name__ == "__main__":
    import matplotlib; matplotlib.use("Agg")
    if "--convergence" in sys.argv:
        convergence(); sys.exit(0)
    R = {sp: solve_ensemble(sp) for sp in ("hammerhead", "manta")}
    L = write_levels(R)
    for sp in R:
        print(f"{sp}: nav 50 uV/m, mean |Vr| {np.round(R[sp]['VrB']*1e9, 0)} nV ; "
              + " ; ".join(f"{k} {L[sp][k]['mean']:.0f} [{L[sp][k]['min']:.0f}, {L[sp][k]['max']:.0f}] nV"
                           for k in ("nav_tip", "nav_centre", "prey_max")))
    print("ratio hammerhead/manta: nav_tip", L["ratio_nav_tip"], "prey_max", L["ratio_prey_max"])
    fig_mesh(R["hammerhead"]); fig_eb(R["hammerhead"]); fig_compare(R)
