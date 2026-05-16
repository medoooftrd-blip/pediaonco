import os

CONCEPT_MAP_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "concept_maps", "output")

def _hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))

def render_concept_map(module_name, data):
    os.makedirs(CONCEPT_MAP_DIR, exist_ok=True)
    filename = f"{module_name.replace(' ', '_')}.png"
    filepath = os.path.join(CONCEPT_MAP_DIR, filename)

    if os.path.exists(filepath):
        return filepath

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch

    nodes = data["nodes"]
    n = len(nodes)
    cols = 3
    rows = (n + cols - 1) // cols

    fig_width = 11
    fig_height = 0.6 + rows * 2.6

    fig, ax = plt.subplots(1, 1, figsize=(fig_width, fig_height))
    ax.set_xlim(0, cols)
    ax.set_ylim(0, rows * 2.6)
    ax.axis("off")

    bg_color = _hex_to_rgb(data.get("color", "#2563EB"))
    ax.add_patch(FancyBboxPatch((-0.3, rows * 2.6 - 0.4), cols + 0.6, 0.55,
                                 boxstyle="round,pad=0.1,rounding_size=0.08",
                                 facecolor=(*bg_color, 0.9), edgecolor="none"))
    ax.text(cols / 2, rows * 2.6 - 0.05,
            f"Carte Conceptuelle — {data['title']}",
            fontsize=14, fontweight="bold", color="white",
            ha="center", va="top")

    card_w = 0.88
    card_h = 2.3

    for idx, node in enumerate(nodes):
        col = idx % cols
        row = rows - 1 - idx // cols
        x = col * 1.0 + 0.06
        y = row * 2.6 + 2.4
        bg = _hex_to_rgb(node["color"])
        rect = FancyBboxPatch((x, y - card_h), card_w, card_h,
                              boxstyle="round,pad=0.08,rounding_size=0.06",
                              facecolor=(*bg, 0.15),
                              edgecolor=node["color"], linewidth=1.5)
        ax.add_patch(rect)
        ax.text(x + card_w/2, y - 0.18, node["label"], fontsize=6.5, fontweight="bold",
                color=node["color"], ha="center", va="top")
        for i, item in enumerate(node["items"]):
            ax.text(x + 0.08, y - 0.42 - i*0.2, f"\u2022 {item}",
                    fontsize=4.8, color="#334155",
                    va="top", ha="left")

    fig.subplots_adjust(left=0.01, right=0.99, top=0.97, bottom=0.01)
    fig.savefig(filepath, dpi=200, bbox_inches="tight", facecolor="white",
                pad_inches=0.15)
    plt.close(fig)
    return filepath

def get_all_concept_maps():
    from concept_maps.data import CONCEPT_MAPS
    paths = {}
    for name in CONCEPT_MAPS:
        path = render_concept_map(name, CONCEPT_MAPS[name])
        if path:
            paths[name] = path
    return paths
