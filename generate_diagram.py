#!/usr/bin/env python3
"""Generate the StudyMind system architecture diagram and save to assets/architecture.png."""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

os.makedirs("assets", exist_ok=True)

fig, ax = plt.subplots(figsize=(10, 14))
ax.set_xlim(0, 1)
ax.set_ylim(-0.02, 1.0)
ax.axis("off")
ax.set_facecolor("#F8F9FA")
fig.patch.set_facecolor("#F8F9FA")
ax.set_title("StudyMind: System Architecture", fontsize=16, fontweight="bold", pad=20)

NODES = [
    ("User Input",                          0.5,  0.93, "#AED6F1"),
    ("Input Guardrails",                    0.5,  0.82, "#F9E79F"),
    ("Agent Orchestrator",                  0.5,  0.71, "#A9DFBF"),
    ("Question Classifier",                 0.22, 0.59, "#A9DFBF"),
    ("Retriever",                           0.78, 0.59, "#A9DFBF"),
    ("ChromaDB\n(Vector Store)",            0.78, 0.47, "#D7BDE2"),
    ("Context Builder",                     0.5,  0.36, "#A9DFBF"),
    ("Generator\n(Claude API)",             0.5,  0.25, "#AED6F1"),
    ("Output Guardrails\n+ Confidence",     0.5,  0.14, "#F9E79F"),
    ("Confidence >= 0.7?",                  0.5,  0.04, "#FADBD8"),
]

BOX_W = 0.28
BOX_H = 0.065

centers = {}
for label, cx, cy, color in NODES:
    rect = FancyBboxPatch(
        (cx - BOX_W / 2, cy - BOX_H / 2),
        BOX_W,
        BOX_H,
        boxstyle="round,pad=0.015",
        facecolor=color,
        edgecolor="#444444",
        linewidth=1.5,
        zorder=3,
    )
    ax.add_patch(rect)
    ax.text(
        cx, cy, label,
        ha="center", va="center",
        fontsize=8.5, fontweight="bold",
        zorder=4, multialignment="center",
    )
    centers[label] = (cx, cy)


def draw_arrow(src, dst, color="#333333", label=""):
    x0, y0 = centers[src]
    x1, y1 = centers[dst]
    ax.annotate(
        "",
        xy=(x1, y1 + BOX_H / 2),
        xytext=(x0, y0 - BOX_H / 2),
        arrowprops=dict(arrowstyle="-|>", color=color, lw=1.5),
        zorder=2,
    )
    if label:
        mx, my = (x0 + x1) / 2 + 0.03, (y0 + y1) / 2
        ax.text(mx, my, label, fontsize=7, color=color)


# Straight edges
draw_arrow("User Input", "Input Guardrails")
draw_arrow("Input Guardrails", "Agent Orchestrator")
draw_arrow("Agent Orchestrator", "Question Classifier")
draw_arrow("Agent Orchestrator", "Retriever")
draw_arrow("Retriever", "ChromaDB\n(Vector Store)")

# Classifier and Retriever converge to Context Builder
for src in ("Question Classifier", "Retriever"):
    x0, y0 = centers[src]
    x1, y1 = centers["Context Builder"]
    ax.annotate(
        "",
        xy=(x1, y1 + BOX_H / 2),
        xytext=(x0, y0 - BOX_H / 2),
        arrowprops=dict(arrowstyle="-|>", color="#333333", lw=1.5),
        zorder=2,
    )

draw_arrow("Context Builder", "Generator\n(Claude API)")
draw_arrow("Generator\n(Claude API)", "Output Guardrails\n+ Confidence")
draw_arrow("Output Guardrails\n+ Confidence", "Confidence >= 0.7?")

# Retry arrow (curved, red)
cx_conf, cy_conf = centers["Confidence >= 0.7?"]
cx_gen, cy_gen = centers["Generator\n(Claude API)"]
ax.annotate(
    "",
    xy=(cx_gen + BOX_W / 2, cy_gen),
    xytext=(cx_conf + BOX_W / 2, cy_conf),
    arrowprops=dict(
        arrowstyle="-|>",
        color="#E74C3C",
        lw=1.5,
        connectionstyle="arc3,rad=-0.45",
    ),
    zorder=2,
)
ax.text(
    0.88, (cy_conf + cy_gen) / 2,
    "retry\n(max 2x)",
    fontsize=7.5, color="#E74C3C", ha="center", fontweight="bold",
)

# Success path label
ax.text(
    0.5, cy_conf - BOX_H / 2 - 0.02,
    "YES  Final response returned to user",
    ha="center", va="top", fontsize=8, color="#1A5276",
    fontweight="bold",
)

# Logger note
ax.text(
    0.5, -0.015,
    "All steps logged to studymind.log",
    ha="center", va="bottom", fontsize=8, color="#555555", style="italic",
)

# Legend
legend_handles = [
    mpatches.Patch(color="#AED6F1", label="I/O & External API (Claude)"),
    mpatches.Patch(color="#A9DFBF", label="Agent Components"),
    mpatches.Patch(color="#F9E79F", label="Guardrails / Validation"),
    mpatches.Patch(color="#D7BDE2", label="Vector Store (ChromaDB)"),
    mpatches.Patch(color="#FADBD8", label="Decision Node"),
]
ax.legend(handles=legend_handles, loc="lower left", fontsize=8, framealpha=0.85)

plt.tight_layout()
plt.savefig("assets/architecture.png", dpi=150, bbox_inches="tight")
print("Architecture diagram saved to assets/architecture.png")
