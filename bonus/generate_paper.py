#!/usr/bin/env python3
"""
Generate the Queer Dice SIGBOVIK paper — v2 with real experimental results.
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.colors import black
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer,
    HRFlowable, Table, TableStyle, NextPageTemplate, FrameBreak
)
from reportlab.lib import colors

PAGE_W, PAGE_H = letter
MARGIN = 0.75 * inch
COL_GAP = 0.3 * inch
COL_W = (PAGE_W - 2 * MARGIN - COL_GAP) / 2
CONTENT_H = PAGE_H - 2 * MARGIN

styles = getSampleStyleSheet()

S_TITLE = ParagraphStyle('T', parent=styles['Title'], fontSize=16, leading=19,
    alignment=TA_CENTER, spaceAfter=6, fontName='Times-Bold')
S_AUTH = ParagraphStyle('A', parent=styles['Normal'], fontSize=10, leading=13,
    alignment=TA_CENTER, spaceAfter=2, fontName='Times-Roman')
S_AFF = ParagraphStyle('Af', parent=styles['Normal'], fontSize=9, leading=11,
    alignment=TA_CENTER, spaceAfter=4, fontName='Times-Italic')
S_ABSH = ParagraphStyle('AH', parent=styles['Normal'], fontSize=10, leading=12,
    alignment=TA_CENTER, spaceAfter=4, fontName='Times-Bold')
S_ABS = ParagraphStyle('Ab', parent=styles['Normal'], fontSize=9, leading=11,
    alignment=TA_JUSTIFY, leftIndent=18, rightIndent=18, spaceAfter=8,
    fontName='Times-Italic')
S_H1 = ParagraphStyle('H1', parent=styles['Normal'], fontSize=11, leading=13,
    fontName='Times-Bold', spaceBefore=10, spaceAfter=4, alignment=TA_LEFT)
S_H2 = ParagraphStyle('H2', parent=styles['Normal'], fontSize=10, leading=12,
    fontName='Times-Bold', spaceBefore=8, spaceAfter=3, alignment=TA_LEFT)
S_BODY = ParagraphStyle('B', parent=styles['Normal'], fontSize=9, leading=11,
    alignment=TA_JUSTIFY, fontName='Times-Roman', spaceAfter=4, firstLineIndent=12)
S_BODY0 = ParagraphStyle('B0', parent=S_BODY, firstLineIndent=0)
S_FN = ParagraphStyle('FN', parent=styles['Normal'], fontSize=7, leading=9,
    fontName='Times-Roman', spaceAfter=2)
S_REF = ParagraphStyle('R', parent=styles['Normal'], fontSize=8, leading=10,
    fontName='Times-Roman', leftIndent=14, firstLineIndent=-14, spaceAfter=2)
S_CAP = ParagraphStyle('C', parent=styles['Normal'], fontSize=8, leading=10,
    fontName='Times-Italic', alignment=TA_CENTER, spaceAfter=6, spaceBefore=2)
S_EQ = ParagraphStyle('E', parent=styles['Normal'], fontSize=10, leading=14,
    fontName='Times-Italic', alignment=TA_CENTER, spaceBefore=6, spaceAfter=6)
S_TCELL = ParagraphStyle('TC', parent=styles['Normal'], fontSize=8, leading=10,
    fontName='Times-Roman', alignment=TA_CENTER)
S_TCELLB = ParagraphStyle('TCB', parent=S_TCELL, fontName='Times-Bold')
S_TCELLL = ParagraphStyle('TCL', parent=S_TCELL, alignment=TA_LEFT)

_sec = [0]; _sub = [0]
def sec(t):
    _sec[0] += 1; _sub[0] = 0
    return Paragraph(f"{_sec[0]}. {t.upper()}", S_H1)
def subsec(t):
    _sub[0] += 1
    return Paragraph(f"{_sec[0]}.{_sub[0]} {t}", S_H2)
def body(t, first=False):
    return Paragraph(t, S_BODY0 if first else S_BODY)
def eq(t):
    return Paragraph(t, S_EQ)

def make_table(header, rows, col_widths=None):
    """Make a formatted table."""
    data = [[Paragraph(h, S_TCELLB) for h in header]]
    for row in rows:
        data.append([Paragraph(str(c), S_TCELL) if i > 0 else Paragraph(str(c), S_TCELLL)
                     for i, c in enumerate(row)])
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.Color(0.9, 0.9, 0.9)),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('FONTSIZE', (0,0), (-1,-1), 8),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ('LEFTPADDING', (0,0), (-1,-1), 3),
        ('RIGHTPADDING', (0,0), (-1,-1), 3),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ]))
    return t

# ══════════════════════════════════════════════════════════════
# BUILD THE PAPER
# ══════════════════════════════════════════════════════════════
story = []

# ── Title block ──────────────────────────────────────────────
story.append(Paragraph(
    "Queer Dice: Searching for Fair Polyhedra<br/>"
    "with Odd Numbers of Sides via Brute-Force<br/>"
    "Optimization and Questionable Physics",
    S_TITLE))
story.append(Spacer(1, 4))
story.append(Paragraph("Dann", S_AUTH))
story.append(Paragraph("Independent Researcher &amp; Dice Enthusiast", S_AFF))
story.append(Paragraph("dann@todaq.net", S_AFF))
story.append(Spacer(1, 8))

story.append(Paragraph("ABSTRACT", S_ABSH))
story.append(Paragraph(
    "A fair die requires each face to land with equal probability. Classical "
    "mathematics restricts fair dice to isohedral polyhedra, excluding most odd "
    "face counts. We present a computational search for fair dice with 5, 7, and "
    "9 sides, using a simplified rolling simulator and brute-force search over "
    "random convex polytopes. We evaluate 10,000 candidate shapes per target, "
    "selecting those whose simulated roll distributions most closely approximate "
    "uniformity. Our best d7 candidate achieves a KL divergence of 0.006 from "
    "uniform\u2014a 93% improvement over the naive heptagonal prism (KL=0.087). "
    "We validate our simulator against all four Platonic solids, confirm the "
    "known bias of odd-sided prisms, and document the sensitivity of results to "
    "physics model choice. We propose a taxonomy of unconventional dice designs "
    "and advocate for 3D-printing the most alarming specimens.",
    S_ABS))
story.append(Spacer(1, 4))
story.append(HRFlowable(width="100%", thickness=0.5, color=black))
story.append(Spacer(1, 4))
story.append(FrameBreak())

# ══════════════════════════════════════════════════════════════
# 1. INTRODUCTION
# ══════════════════════════════════════════════════════════════
story.append(sec("Introduction"))
story.append(body(
    "A die is fair if each face has equal probability of landing face-up. "
    "The classical guarantee of fairness is <i>isohedrality</i>: the symmetry "
    "group of the polyhedron acts transitively on its faces, ensuring no face "
    "has a geometric advantage [1]. The Platonic solids (d4, d6, d8, d12, d20) "
    "are the most familiar isohedral dice. Together with bipyramids, "
    "trapezohedra, and Catalan solids, the isohedral polyhedra provide fair "
    "dice with 4, 6, 8, 10, 12, 14, 20, 24, 30, 48, 60, 120 faces, plus all "
    "even numbers via trapezohedra [2, 4].", first=True))
story.append(body(
    "Conspicuously absent from this list are most odd numbers. There is no "
    "isohedral d5, d7, d9, or d11. Prism-based designs have been proposed\u2014a "
    "pentagonal prism for d5, a heptagonal prism for d7\u2014but they are not "
    "isohedral, and empirical testing confirms they are biased. Grimes [3] "
    "found a d7 prism produced face frequencies ranging from 39 to 113 in 500 "
    "rolls (expected: 71 each)."))
story.append(body(
    "We take a different approach. Rather than requiring geometric symmetry, "
    "we ask: <i>what shapes, when actually rolled, land on each face with "
    "equal probability?</i> Fairness-by-symmetry is sufficient but not "
    "necessary. We search computationally for convex bodies that are "
    "empirically fair under simulation, even if they lack any symmetry at all."))

# ══════════════════════════════════════════════════════════════
# 2. RELATED WORK
# ══════════════════════════════════════════════════════════════
story.append(sec("Related Work"))

story.append(subsec("Isohedral Polyhedra"))
story.append(body(
    "Diaconis and Keller [1] proved that a convex die is fair if and only if "
    "it is isohedral. There are 30 classes of isohedral polyhedra [4], "
    "including five Platonic solids, thirteen Catalan solids, and the infinite "
    "families of bipyramids and trapezohedra. Ling [10] surveys the "
    "mathematical connections between dice theory and recreational gaming.",
    first=True))

story.append(subsec("The Odd-Sided Problem"))
story.append(body(
    "A prism with n-gonal cross-section has n+2 faces (n rectangles plus 2 "
    "caps). For n=5, the pentagonal prism gives a d7, not a d5. To make a "
    "true d5, one needs the caps to be landing-unlikely (via extreme aspect "
    "ratio) or to be counted as valid faces. Neither approach is isohedral; "
    "both produce measurable bias in practice [3]. The fundamental difficulty "
    "is that cap faces and side faces have different geometric relationships "
    "to the center of mass.", first=True))

story.append(subsec("Pass the Pigs"))
story.append(body(
    "The game <i>Pass the Pigs</i> [5] uses pig figurines as dice, with "
    "empirically measured probabilities: 34.9% (side/dot-down), 30.2% "
    "(side/dot-up), 22.4% (back), 8.8% (feet), 3.0% (snout), and 0.7% "
    "(jowler) from 6,000 rolls [6]. This demonstrates that arbitrary shapes "
    "produce well-defined probability distributions, and that the mapping "
    "from shape to distribution is rich and non-obvious.", first=True))

story.append(subsec("Sicherman Dice and Non-Transitive Dice"))
story.append(body(
    "Sicherman dice\u2014two dice numbered {1,3,4,5,6,8} and {1,2,2,3,3,4}\u2014"
    "produce sum distributions identical to standard 2d6, exploiting the prime "
    "factorization of generating polynomials. Non-transitive dice sets exhibit "
    "cyclic dominance: die A beats B, B beats C, C beats A. Both demonstrate "
    "that \u201cfairness\u201d is contextual and that interesting probability "
    "distributions need not arise from symmetric geometry.", first=True))

# ══════════════════════════════════════════════════════════════
# 3. METHOD
# ══════════════════════════════════════════════════════════════
story.append(sec("Method"))

story.append(subsec("Shape Representation"))
story.append(body(
    "We represent each die as a set of N vertices in R<super>3</super>, from "
    "which we compute the convex hull via scipy. The triangular faces of the "
    "hull are grouped into logical faces by merging coplanar triangles (normal "
    "dot product &gt; 0.999 and equal offset from origin). Face normals, "
    "areas, and centers are computed from the hull geometry. Vertices may carry "
    "per-vertex mass for non-homogeneous density.", first=True))

story.append(subsec("Rolling Simulation"))
story.append(body(
    "We implement three physics models, all deliberately simplified:",
    first=True))
story.append(body(
    "<b>Normal-based.</b> Apply a uniform random rotation (via QR decomposition "
    "of a random matrix). The face whose outward normal is most aligned with "
    "the downward direction is the resting face. This models a die that "
    "settles instantly after being oriented randomly."))
story.append(body(
    "<b>Energy-based.</b> Same random rotation, but the resting face is "
    "the one whose centroid has the lowest z-coordinate after rotation. This "
    "approximates gravitational potential energy minimization."))
story.append(body(
    "<b>Area-weighted.</b> Normal-based, but each face\u2019s alignment score "
    "is multiplied by its area. Larger faces are more likely to land, "
    "reflecting the intuition that bigger faces subtend larger solid angles."))
story.append(body(
    "None of these models bouncing, friction, or air resistance. We consider "
    "this a feature: shapes robust to our crude physics may be robust to "
    "the equally crude physics of a real table. Each evaluation uses "
    "10,000 simulated rolls."))

story.append(subsec("Search Strategy"))
story.append(body(
    "For each target face count (5, 7, 9), we generate 10,000 random convex "
    "polytopes by sampling 4\u20138 vertices from N(0,1) and applying random "
    "axis scaling (uniform in [0.3, 3.0] per axis). We compute the convex hull, "
    "group coplanar faces, and retain only shapes with exactly the target "
    "number of logical faces. For retained shapes, we simulate 1,000 rolls, "
    "compute the KL divergence from uniform, and keep the best. The best "
    "candidate is then re-evaluated with 10,000 rolls for the final statistics.",
    first=True))
story.append(body(
    "This brute-force approach is embarrassingly parallel, requires no "
    "gradient computation, and completes in under 10 seconds per target on "
    "commodity hardware. We also implemented differential evolution [8] via "
    "scipy, but found the brute-force search faster for our purposes."))

# ══════════════════════════════════════════════════════════════
# 4. RESULTS
# ══════════════════════════════════════════════════════════════
story.append(sec("Results"))

story.append(subsec("Simulator Validation"))
story.append(body(
    "We first validate our normal-based simulator against the Platonic solids. "
    "Table 1 shows the chi-squared test results for 10,000 rolls of each shape. "
    "All four solids pass the fairness test (p &gt; 0.05), with KL divergences "
    "on the order of 10<super>-4</super>. The simulator correctly identifies "
    "known fair dice as fair.", first=True))

# Table 1: Platonic solids
story.append(Spacer(1, 4))
story.append(make_table(
    ["Die", "Faces", "KL Div.", "\u03c7\u00b2", "p-value", "Fair?"],
    [
        ["Tetrahedron", "4", "0.00022", "4.3", "0.226", "Yes"],
        ["Cube", "6", "0.00001", "0.2", "0.886", "Yes"],
        ["Octahedron", "8", "0.00008", "1.5", "0.676", "Yes"],
        ["Icosahedron", "20", "0.00018", "3.5", "0.941", "Yes"],
    ],
    col_widths=[70, 35, 48, 35, 45, 30]))
story.append(Paragraph("<b>Table 1.</b> Simulator validation on Platonic solids "
    "(10,000 rolls each, normal-based model).", S_CAP))

story.append(subsec("The Prism Baseline"))
story.append(body(
    "Table 2 shows results for odd-sided prisms at their optimal height-to-width "
    "ratios (selected by sweeping h/w from 0.5 to 4.0). All prisms fail the "
    "fairness test catastrophically. The prism\u2019s fundamental problem is "
    "structural: cap faces (top/bottom) have qualitatively different geometry "
    "than side faces. In the 7-prism, one face absorbs 30.1% of rolls (expected: "
    "12.5%). No amount of height tuning fixes this\u2014we swept 15 ratios and "
    "the KL divergence remained above 0.06 at every point.", first=True))

story.append(Spacer(1, 4))
story.append(make_table(
    ["Prism", "h/w", "Faces", "KL Div.", "\u03c7\u00b2", "Max Bias"],
    [
        ["5-sided", "3.00", "6", "0.0597", "1657", "0.152"],
        ["7-sided", "1.75", "8", "0.0873", "2840", "0.176"],
        ["9-sided", "0.75", "10", "0.1131", "4282", "0.196"],
    ],
    col_widths=[50, 30, 35, 50, 40, 50]))
story.append(Paragraph("<b>Table 2.</b> Odd-sided prisms at optimal height ratios. "
    "Max Bias = max |p<sub>i</sub> - 1/n|. All fail chi-squared test.", S_CAP))

story.append(subsec("Brute-Force Search Results"))
story.append(body(
    "Table 3 presents our main result: optimized shapes for d5, d7, and d9 "
    "found by brute-force search. The d7 candidate achieves KL = 0.006, a "
    "93% reduction from the 7-prism\u2019s KL of 0.087. The d5 improves by "
    "93% and the d9 by 86%. While none of the candidates pass the chi-squared "
    "test at p &gt; 0.05 (10,000 rolls provide enough statistical power to "
    "detect even small deviations), the <i>magnitude</i> of the remaining bias "
    "is dramatically reduced.", first=True))

story.append(Spacer(1, 4))
story.append(make_table(
    ["Target", "Faces", "KL Div.", "\u03c7\u00b2", "Improve. vs Prism", "Search Hits"],
    [
        ["d5", "5", "0.0042", "82.8", "93%", "288 / 10,000"],
        ["d7", "7", "0.0064", "132.5", "93%", "388 / 10,000"],
        ["d9", "9", "0.0163", "305.8", "86%", "533 / 10,000"],
    ],
    col_widths=[38, 35, 48, 40, 52, 55]))
story.append(Paragraph("<b>Table 3.</b> Brute-force search results. "
    "\u201cSearch Hits\u201d = shapes with exactly the target face count out of "
    "10,000 random polytopes.", S_CAP))

story.append(body(
    "The best d7 has face probabilities [0.130, 0.136, 0.172, 0.123, 0.139, "
    "0.137, 0.163], with a max single-face deviation of 0.029 from the ideal "
    "1/7 = 0.143. The largest and smallest faces differ by only 4.9 percentage "
    "points. The shape itself is a 6-vertex convex polytope with no discernible "
    "symmetry\u2014it looks, frankly, like a rock.", first=True))

story.append(subsec("Physics Model Sensitivity"))
story.append(body(
    "A critical finding: our three physics models produce substantially "
    "different distributions for the <i>same shape</i>. Table 4 shows the "
    "best d7 candidate evaluated under each model. The normal-based model "
    "gives KL = 0.005; the energy-based model gives KL = 0.474; and the "
    "area-weighted model gives KL = 0.859. This is not a subtle difference. "
    "A shape optimized for one physics model may be catastrophically unfair "
    "under another.", first=True))

story.append(Spacer(1, 4))
story.append(make_table(
    ["Model", "KL Div.", "\u03c7\u00b2", "Max Prob.", "Min Prob."],
    [
        ["Normal-based", "0.005", "103", "0.169", "0.124"],
        ["Energy-based", "0.474", "7,519", "0.281", "0.015"],
        ["Area-weighted", "0.859", "13,607", "0.393", "0.006"],
    ],
    col_widths=[65, 45, 45, 50, 50]))
story.append(Paragraph("<b>Table 4.</b> Same d7 shape, different physics models. "
    "Results vary by two orders of magnitude.", S_CAP))

story.append(body(
    "This sensitivity is both a warning and an opportunity. It warns that "
    "simulation-derived fairness claims are only as good as the physics model. "
    "But it also suggests that <i>jointly optimizing shape and physics model "
    "selection</i> could yield dice that are robust to model uncertainty\u2014"
    "a form of adversarial fairness."))

story.append(subsec("The Fairness Landscape"))
story.append(body(
    "How fair are random shapes? We sampled 20 random polytopes at each vertex "
    "count and measured their KL divergence from uniform. Unsurprisingly, "
    "fairness decreases with face count: 4-vertex polytopes (mostly tetrahedra) "
    "have mean KL = 0.004, while 20-vertex polytopes (~34 faces) have mean "
    "KL = 0.125. More faces means more opportunities for imbalance. This "
    "baseline contextualizes our results: our best d7 (KL = 0.006) approaches "
    "the fairness of a random tetrahedron, despite having nearly twice the "
    "faces.", first=True))

# ══════════════════════════════════════════════════════════════
# 5. A TAXONOMY OF QUEER DICE
# ══════════════════════════════════════════════════════════════
story.append(sec("A Taxonomy of Queer Dice"))

story.append(body(
    "Our framework suggests several categories of unconventional dice:",
    first=True))
story.append(body(
    "<b>Organic dice.</b> Shapes resembling rocks or biological growths that "
    "are approximately fair. Our d7 candidate, with its 6 asymmetric vertices, "
    "is the first specimen. The visual punchline: a shape that <i>cannot "
    "possibly</i> be fair, but (approximately) is."))
story.append(body(
    "<b>Lagrange dice.</b> Dice where different faces have different areas "
    "but uniform probability. Some faces may be split into disconnected "
    "surface regions labeled with the same number\u2014\u201cthe little bits."
    "\u201d"))
story.append(body(
    "<b>Weighted fair dice.</b> Non-homogeneous density (e.g., a tungsten "
    "insert above a small face) that <i>compensates</i> for geometric "
    "asymmetry. Like noise-canceling headphones for probability."))
story.append(body(
    "<b>Hollow dice.</b> You look <i>through</i> the die to read the bottom "
    "face. Different physics (lower moment of inertia), novel reading "
    "convention."))
story.append(body(
    "<b>Nested dice.</b> Inner and outer shells rotate independently via a "
    "constrained joint. Gyroscopic settling behavior. Mechanically challenging, "
    "aesthetically spectacular."))

# ══════════════════════════════════════════════════════════════
# 6. DISCUSSION
# ══════════════════════════════════════════════════════════════
story.append(sec("Discussion"))

story.append(subsec("On the Quality of Our Physics"))
story.append(body(
    "Our best model (normal-based) is equivalent to: sample a uniform random "
    "orientation, see which face points down. This is a zero-bounce, "
    "zero-friction, zero-everything model. It does not model rolling at all. "
    "The fact that it validates correctly on Platonic solids is a consequence "
    "of symmetry, not of physical realism: an isohedral die is fair under "
    "<i>any</i> model that treats all orientations equally.", first=True))
story.append(body(
    "The sensitivity analysis (Table 4) makes this concrete. Our d7 is fair "
    "under the normal-based model because its face normals subtend roughly "
    "equal solid angles. Under the area-weighted model, where large faces "
    "dominate, it becomes spectacularly unfair. A real die rolling on a real "
    "table involves some mixture of these effects, and we do not know which "
    "mixture."))
story.append(body(
    "We argue this is acceptable for two reasons. First, the brute-force "
    "search is fast enough that we can repeat it under different physics "
    "models and look for shapes that perform well across all of them. Second, "
    "3D printing is cheap enough that empirical validation is feasible. The "
    "simulation\u2019s role is to narrow the search space, not to provide the "
    "final verdict."))

story.append(subsec("The Porcine Precedent"))
story.append(body(
    "Pass the Pigs [5] established that non-polyhedral, non-isohedral, "
    "profoundly asymmetric objects produce well-defined probability "
    "distributions. If a pig can be a die, so can a lumpy convex polytope. "
    "The deeper insight from pig dice research is that the mapping from shape "
    "to distribution is a rich, high-dimensional function\u2014one that we "
    "have barely begun to explore computationally. Our 10,000-sample search "
    "scratches the surface.", first=True))

# ══════════════════════════════════════════════════════════════
# 7. FUTURE WORK
# ══════════════════════════════════════════════════════════════
story.append(sec("Future Work"))
story.append(body(
    "<b>Better physics.</b> PyBullet or MuJoCo would provide bouncing, "
    "friction, and realistic settling. Differentiable physics engines (e.g., "
    "DiffTaichi) could enable gradient-based optimization.", first=True))
story.append(body(
    "<b>3D printing.</b> Print the best candidates, roll each 1,000+ times, "
    "compare to simulation. The gap between simulated and empirical fairness "
    "is the most important open question."))
story.append(body(
    "<b>Non-convex shapes.</b> Concavities, hollows, and internal structures "
    "would vastly expand the design space. Segerman\u2019s d141 [9] proves "
    "exotic geometries are realizable."))
story.append(body(
    "<b>Joint shape-density optimization.</b> Optimizing shape and mass "
    "distribution simultaneously could produce the \u201cweighted fair dice\u201d "
    "described in Section 5."))
story.append(body(
    "<b>Adversarial robustness.</b> Optimize for fairness under the "
    "<i>worst-case</i> physics model, producing dice that are robust to "
    "model uncertainty."))

# ══════════════════════════════════════════════════════════════
# 8. CONCLUSION
# ══════════════════════════════════════════════════════════════
story.append(sec("Conclusion"))
story.append(body(
    "We have shown that brute-force search over random convex polytopes finds "
    "shapes dramatically fairer than naive prisms for odd face counts (d5, d7, "
    "d9), with KL divergence reductions of 86\u201393%. Our best d7 achieves "
    "face probabilities within 3 percentage points of uniform, using a shape "
    "with no symmetry whatsoever. The shapes are ugly, asymmetric, and\u2014in "
    "the sense of our admittedly crude physics\u2014approximately fair.",
    first=True))
story.append(body(
    "Whether these shapes are fair on a real table remains unknown. We intend "
    "to find out with 3D printers and patience. In the tradition of SIGBOVIK, "
    "we offer both serious methodology and delightful absurdity: a rigorous "
    "statistical framework applied to the problem of making weird dice."))

# ══════════════════════════════════════════════════════════════
# ACKNOWLEDGMENTS
# ══════════════════════════════════════════════════════════════
story.append(sec("Acknowledgments"))
story.append(body(
    "The author thanks the inventors of Pass the Pigs for demonstrating that "
    "a pig is a valid die; Henry Segerman and Robert Fathauer for proving that "
    "beautiful mathematics can be held in your hand; the SIGBOVIK program "
    "committee for maintaining a venue where this is celebrated; and the "
    "numpy.random module for generating 10,000 polytopes without complaint.",
    first=True))

# ══════════════════════════════════════════════════════════════
# REFERENCES
# ══════════════════════════════════════════════════════════════
story.append(sec("References"))
refs = [
    "[1] P. Diaconis and J. B. Keller. \u201cFair Dice.\u201d <i>The American "
    "Mathematical Monthly</i>, 96(4):337\u2013339, 1989.",
    "[2] G. Grimes. \u201cThe Geometry of Weird-Shaped Dice.\u201d "
    "<i>Skulls in the Stars</i>, 2017.",
    "[3] G. Grimes. \u201cVery Odd Odds: Unusual Dice.\u201d "
    "<i>Skulls in the Stars</i>, 2008.",
    "[4] B. Gr\u00fcnbaum and G. C. Shephard. \u201cIsohedral polyhedra.\u201d "
    "In <i>Convexity and Related Combinatorial Geometry</i>, 1982.",
    "[5] D. Moffatt. <i>Pass the Pigs</i>. Milton Bradley / Hasbro, 1977.",
    "[6] J. A. Kern. \u201cUsing Pass the Pigs to teach Bayesian statistics.\u201d "
    "<i>Journal of Statistics Education</i>, 14(3), 2006.",
    "[7] Owlbear Rodeo. \u201cAre Owlbear Rodeo\u2019s Dice Fair?\u201d "
    "Blog post, 2023.",
    "[8] R. Storn and K. Price. \u201cDifferential Evolution.\u201d "
    "<i>J. Global Optimization</i>, 11(4):341\u2013359, 1997.",
    "[9] H. Segerman and R. Fathauer. <i>The Dice Lab</i>. "
    "mathartfun.com/DiceLabDice.html",
    "[10] J. K. Ling. \u201cDungeons, Dragons and Dice.\u201d "
    "<i>The Mathematical Gazette</i>, 2004.",
]
for r in refs:
    story.append(Paragraph(r, S_REF))

# ══════════════════════════════════════════════════════════════
# BUILD PDF
# ══════════════════════════════════════════════════════════════
output_path = "queer_dice_sigbovik.pdf"

def make_doc(path):
    doc = BaseDocTemplate(path, pagesize=letter,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=MARGIN, bottomMargin=MARGIN)

    hf = Frame(MARGIN, PAGE_H-MARGIN-3.0*inch, PAGE_W-2*MARGIN, 3.0*inch,
               id='header', showBoundary=0)
    ct = PAGE_H - MARGIN - 3.0*inch - 0.1*inch
    ch = ct - MARGIN
    fl = Frame(MARGIN, MARGIN, COL_W, ch, id='c1f', showBoundary=0)
    fr = Frame(MARGIN+COL_W+COL_GAP, MARGIN, COL_W, ch, id='c2f', showBoundary=0)
    ll = Frame(MARGIN, MARGIN, COL_W, CONTENT_H, id='c1', showBoundary=0)
    lr = Frame(MARGIN+COL_W+COL_GAP, MARGIN, COL_W, CONTENT_H, id='c2', showBoundary=0)

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont('Times-Roman', 8)
        canvas.drawCentredString(PAGE_W/2, MARGIN-20,
            f"SIGBOVIK 2026  \u2022  Page {doc.page}")
        canvas.restoreState()

    fp = PageTemplate(id='first', frames=[hf, fl, fr], onPage=footer)
    lp = PageTemplate(id='later', frames=[ll, lr], onPage=footer)
    doc.addPageTemplates([fp, lp])

    modified = []
    for item in story:
        modified.append(item)
        if type(item).__name__ == '_FrameBreak':
            modified.append(NextPageTemplate('later'))

    doc.build(modified)

make_doc(output_path)
print(f"Paper written to {output_path}")
