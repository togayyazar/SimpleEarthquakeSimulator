import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.collections import LineCollection


def plot_assignments_with_values(grid, values_by_label, show_boundaries=True, fmt="{:.2f}"):
    vals = np.unique(grid)
    mapped = np.searchsorted(vals, grid)  # map labels -> 0..K-1 for a compact colormap
    K = len(vals)

    base = plt.get_cmap('tab10' if K <= 10 else 'tab20')
    cmap = ListedColormap(base.colors[:K])

    fig, ax = plt.subplots(figsize=(min(12, grid.shape[1] / 3), min(10, grid.shape[0] / 3)))
    im = ax.imshow(mapped, interpolation='nearest', origin='upper',
                   cmap=cmap, vmin=-0.5, vmax=K - 0.5)
    ax.set_xticks([]);
    ax.set_yticks([])
    ax.set_aspect('equal')

    if show_boundaries:
        edges = np.zeros_like(mapped, dtype=bool)
        edges[:-1, :] |= mapped[:-1, :] != mapped[1:, :]
        edges[:, :-1] |= mapped[:, :-1] != mapped[:, 1:]
        ax.contour(edges.astype(float), levels=[0.5], colors='k', linewidths=0.8)

    H, W = grid.shape
    visited = np.zeros((H, W), dtype=bool)
    nbrs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    fontsize = max(7, int(0.25 * (H + W) / 10))  # light auto-scaling

    for r0 in range(H):
        for c0 in range(W):
            if visited[r0, c0]:
                continue
            lab = grid[r0, c0]
            stack = [(r0, c0)]
            visited[r0, c0] = True
            comp_rows, comp_cols = [], []
            while stack:
                r, c = stack.pop()
                comp_rows.append(r);
                comp_cols.append(c)
                for dr, dc in nbrs:
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < H and 0 <= cc < W and not visited[rr, cc] and grid[rr, cc] == lab:
                        visited[rr, cc] = True
                        stack.append((rr, cc))

            rr_mean = np.mean(comp_rows);
            cc_mean = np.mean(comp_cols)
            comp_idx = np.argmin((np.array(comp_rows) - rr_mean) ** 2 + (np.array(comp_cols) - cc_mean) ** 2)
            rr, cc = comp_rows[comp_idx], comp_cols[comp_idx]

            val = values_by_label.get(lab, np.nan)
            ax.text(cc, rr, fmt.format(val),
                    ha='center', va='center',
                    bbox=dict(facecolor='white', alpha=0.7, edgecolor='none', boxstyle='round,pad=0.2'),
                    fontsize=fontsize)

    plt.tight_layout()
    plt.show()


def plot_region_boundaries(grid, ax=None, *,
                           boundary_lw=2.0,
                           grid_lw=0.6,
                           grid_alpha=0.4,
                           show_ticks=True,
                           origin='upper',
                           annotate='region',  # 'region' | 'cell' | None
                           text_kw=None):
    """
    Plot boundaries between differing neighboring labels on an m×n label grid,
    plus a light cell grid. Optionally annotate labels (0–9) on regions or cells.

    Parameters
    ----------
    grid : np.ndarray (H×W of ints)
        Label map (e.g., 0..9).
    ax : matplotlib.axes.Axes or None
    boundary_lw : float
    grid_lw : float
    grid_alpha : float
    show_ticks : bool
    origin : {'upper','lower'}
    annotate : {'region','cell',None}
        'region' -> one digit per connected component (default)
        'cell'   -> digit in every cell
        None     -> no digits
    text_kw : dict
        Extra kwargs forwarded to ax.text (e.g., fontsize, color, bbox, etc.)

    Returns
    -------
    ax, lc : (Axes, LineCollection)
    """
    grid = np.asarray(grid)
    H, W = grid.shape

    # Masks for boundaries
    hmask = grid[:-1, :] != grid[1:, :]
    vmask = grid[:, :-1] != grid[:, 1:]

    segments = []
    # Horizontal boundary segments at y = r+0.5
    if hmask.any():
        for r, c in np.argwhere(hmask):
            y = r + 0.5
            segments.append([(c - 0.5, y), (c + 0.5, y)])
    # Vertical boundary segments at x = c+0.5
    if vmask.any():
        for r, c in np.argwhere(vmask):
            x = c + 0.5
            segments.append([(x, r - 0.5), (x, r + 0.5)])

    if ax is None:
        fig, ax = plt.subplots(figsize=(max(5, W / 3), max(5, H / 3)))

    lc = LineCollection(segments, colors='k', linewidths=boundary_lw)
    ax.add_collection(lc)

    # Limits and aspect
    ax.set_xlim(-0.5, W - 0.5)
    if origin == 'upper':
        ax.set_ylim(H - 0.5, -0.5)  # (row 0, col 0) at top-left
    else:
        ax.set_ylim(-0.5, H - 0.5)  # (row 0, col 0) at bottom-left
    ax.set_aspect('equal')

    # Light cell grid at edges
    ax.set_xticks(np.arange(-0.5, W, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, H, 1), minor=True)
    ax.grid(which='minor', linestyle='-', linewidth=grid_lw, alpha=grid_alpha)

    # Major ticks at cell centers (optional)
    ax.set_xticks(np.arange(W))
    ax.set_yticks(np.arange(H))
    if show_ticks:
        ax.set_xlabel("col")
        ax.set_ylabel("row")
    else:
        ax.set_xticklabels([])
        ax.set_yticklabels([])

    # ---- Annotations (digits 0–9 from the grid) ----
    if annotate is not None:
        # sensible default text style
        if text_kw is None:
            text_kw = {}
        defaults = dict(ha='center', va='center', color='k', zorder=3)
        # auto font-size based on grid size (smaller for large grids)
        defaults.setdefault('fontsize', max(6, int(140 / max(H, W))))
        # light background to keep digits legible over grid lines
        defaults.setdefault('bbox', dict(facecolor='white', alpha=0.7, edgecolor='none', boxstyle='round,pad=0.15'))
        defaults.update(text_kw)

        if annotate == 'cell':
            for r in range(H):
                for c in range(W):
                    ax.text(c, r, str(int(grid[r, c])), **defaults)

        elif annotate == 'region':
            visited = np.zeros((H, W), dtype=bool)
            nbrs = [(1, 0), (-1, 0), (0, 1), (0, -1)]
            for r0 in range(H):
                for c0 in range(W):
                    if visited[r0, c0]:
                        continue
                    lab = grid[r0, c0]
                    # flood fill to get this connected component
                    stack = [(r0, c0)]
                    visited[r0, c0] = True
                    rows, cols = [], []
                    while stack:
                        r, c = stack.pop()
                        rows.append(r);
                        cols.append(c)
                        for dr, dc in nbrs:
                            rr, cc = r + dr, c + dc
                            if 0 <= rr < H and 0 <= cc < W and not visited[rr, cc] and grid[rr, cc] == lab:
                                visited[rr, cc] = True
                                stack.append((rr, cc))
                    # centroid snapped to an in-component cell
                    rr_mean, cc_mean = np.mean(rows), np.mean(cols)
                    i = np.argmin((np.array(rows) - rr_mean) ** 2 + (np.array(cols) - cc_mean) ** 2)
                    rr, cc = rows[i], cols[i]
                    ax.text(cc, rr, str(int(lab)), **defaults)
    plt.show()

    return ax, lc

def plot_region_boundaries_with_mask(grid, is_empty=None, ax=None, *,
                           boundary_lw=2.0,
                           grid_lw=0.6,
                           grid_alpha=0.4,
                           show_ticks=True,
                           origin='upper',
                           annotate='region',       # 'region' | 'cell' | None
                           text_kw=None,
                           marker_lw=1.2,
                           marker_size=None):
    """
    Plot boundaries between differing neighboring labels on an m×n label grid,
    plus a light cell grid. Optionally annotate labels and mark filled cells.

    Parameters
    ----------
    grid : (H, W) int np.ndarray
        Label map (e.g., 0..9).
    is_empty : (H, W) bool np.ndarray or None
        True for EMPTY cells, False for FILLED. Filled cells are marked with 'o'.
    ax : matplotlib.axes.Axes or None
    boundary_lw : float
        Width of boundary lines.
    grid_lw : float
    grid_alpha : float
    show_ticks : bool
    origin : {'upper','lower'}
        'upper' -> row 0 at top (default). 'lower' -> row 0 at bottom.
    annotate : {'region','cell',None}
        'region' -> one digit per connected component (default).
        'cell'   -> digit in every cell.
        None     -> no digits.
    text_kw : dict
        Extra kwargs for ax.text (fontsize, color, bbox, etc.).
    marker_lw : float
        Line width for the 'o' markers (filled cells).
    marker_size : float or None
        Scatter size (points^2). If None, chosen automatically.

    Returns
    -------
    ax, lc : (Axes, LineCollection)
    """
    grid = np.asarray(grid)
    H, W = grid.shape

    # ---- Build boundary segments ----
    hmask = grid[:-1, :] != grid[1:, :]
    vmask = grid[:, :-1] != grid[:, 1:]
    segments = []

    if hmask.any():
        for r, c in np.argwhere(hmask):
            y = r + 0.5
            segments.append([(c - 0.5, y), (c + 0.5, y)])
    if vmask.any():
        for r, c in np.argwhere(vmask):
            x = c + 0.5
            segments.append([(x, r - 0.5), (x, r + 0.5)])

    if ax is None:
        fig, ax = plt.subplots(figsize=(max(5, W/3), max(5, H/3)))

    lc = LineCollection(segments, colors='k', linewidths=boundary_lw, zorder=2)
    ax.add_collection(lc)

    # ---- Axes & grid ----
    ax.set_xlim(-0.5, W - 0.5)
    if origin == 'upper':
        ax.set_ylim(H - 0.5, -0.5)
    else:
        ax.set_ylim(-0.5, H - 0.5)
    ax.set_aspect('equal')

    # Light cell grid at edges
    ax.set_xticks(np.arange(-0.5, W, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, H, 1), minor=True)
    ax.grid(which='minor', linestyle='-', linewidth=grid_lw, alpha=grid_alpha, zorder=1)

    # Major ticks at centers
    ax.set_xticks(np.arange(W))
    ax.set_yticks(np.arange(H))
    if show_ticks:
        ax.set_xlabel("col")
        ax.set_ylabel("row")
    else:
        ax.set_xticklabels([])
        ax.set_yticklabels([])

    # ---- Mark filled cells with 'o' ----
    if is_empty is not None:
        is_empty = np.asarray(is_empty, dtype=bool)
        if is_empty.shape != grid.shape:
            raise ValueError(f"is_empty shape {is_empty.shape} must match grid shape {grid.shape}")
        rr, cc = np.where(~is_empty)  # filled cells
        if rr.size:
            if marker_size is None:
                marker_size = max(24, int(1600 / max(H, W)))
            ax.scatter(cc, rr, s=marker_size, facecolors='none',
                       edgecolors='k', linewidths=marker_lw, marker='o', zorder=4)

    if annotate is not None:
        if text_kw is None:
            text_kw = {}
        defaults = dict(ha='center', va='center', color='k', zorder=5)
        defaults.setdefault('fontsize', max(10, int(140 / max(H, W))))
        defaults.setdefault('bbox', dict(facecolor='white', alpha=0.7, edgecolor='none', boxstyle='round,pad=0.15'))
        defaults.update(text_kw)

        if annotate == 'cell':
            for r in range(H):
                for c in range(W):
                    ax.text(c, r, str(int(grid[r, c])), **defaults)

        elif annotate == 'region':
            visited = np.zeros((H, W), dtype=bool)
            nbrs = [(1,0), (-1,0), (0,1), (0,-1)]
            for r0 in range(H):
                for c0 in range(W):
                    if visited[r0, c0]:
                        continue
                    lab = grid[r0, c0]
                    stack = [(r0, c0)]
                    visited[r0, c0] = True
                    rows, cols = [], []
                    while stack:
                        r, c = stack.pop()
                        rows.append(r); cols.append(c)
                        for dr, dc in nbrs:
                            rr, cc = r + dr, c + dc
                            if 0 <= rr < H and 0 <= cc < W and not visited[rr, cc] and grid[rr, cc] == lab:
                                visited[rr, cc] = True
                                stack.append((rr, cc))
                    rr_mean, cc_mean = np.mean(rows), np.mean(cols)
                    i = np.argmin((np.array(rows)-rr_mean)**2 + (np.array(cols)-cc_mean)**2)
                    rr_c, cc_c = rows[i], cols[i]
                    ax.text(cc_c, rr_c, f"{lab:.2f}", **defaults)
        plt.show()
    return ax, lc

def histogram_res_factor_structures(city,save=None):
    data = []
    for structure in city.structures:
        data.append(structure.resilience_factor)
    edges = np.linspace(0.0, 1.0, 6)  # avoids float-step issues

    counts, _ = np.histogram(data, bins=edges)

    plt.hist(data, bins=edges, edgecolor='black')
    plt.xticks(edges)
    plt.xlabel('Resilience Factor')
    plt.ylabel('Number of Buildings')
    plt.title('Histogram (bin width = 0.2)')
    plt.show()
    return counts