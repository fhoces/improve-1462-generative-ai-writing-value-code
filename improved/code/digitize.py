"""Read the observed shares of Figure 1a of the paper (share choosing the AI-assisted offer at each wage premium)."""
import sys
import numpy as np
import fitz  # PyMuPDF

import settings as S


def figure_array(pdf_path):
    doc = fitz.open(pdf_path)
    page = doc[S.FIG_PAGE_INDEX]
    xref = page.get_images(full=True)[S.FIG_IMAGE_ORDER][0]
    pix = fitz.Pixmap(doc, xref)
    if pix.n - pix.alpha > 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    a = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]
    return a.astype(int)


def color_mask(a, rgb, tol=S.COLOR_TOL):
    return np.abs(a - np.array(rgb)).sum(2) < tol


def _line_centers(counts, min_count):
    """Centers of runs of indices whose count is at least min_count."""
    idx = np.where(counts >= min_count)[0]
    runs, cur = [], [idx[0]]
    for i in idx[1:]:
        if i == cur[-1] + 1:
            cur.append(i)
        else:
            runs.append(cur)
            cur = [i]
    runs.append(cur)
    return [float(np.mean(r)) for r in runs]


def axes(a):
    """Pixel-to-data maps from the grey grid lines."""
    g = color_mask(a, S.GRID_COLOR, 20)
    xs = _line_centers(g.sum(0), 0.5 * a.shape[0] * 0.5)
    ys = _line_centers(g.sum(1), 0.5 * a.shape[1] * 0.5)
    if len(xs) != 7 or len(ys) != 6:
        sys.exit(f"STOP: expected 7 vertical and 6 horizontal grid lines, found {len(xs)} and {len(ys)}")
    xv = np.array([-1.5, -1, -0.5, 0, 0.5, 1, 1.5])
    yv = np.array([1.0, 0.8, 0.6, 0.4, 0.2, 0.0])  # image rows grow downward
    bx = np.polyfit(xv, xs, 1)  # pixel = bx0*x + bx1
    by = np.polyfit(yv, ys, 1)
    return bx, by


def template(mask, cx, cy, half=30):
    """Bounding box of the marker blob nearest to (cx, cy)."""
    sub = mask[int(cy) - half:int(cy) + half, int(cx) - half:int(cx) + half]
    rows = np.where(sub.any(1))[0]
    cols = np.where(sub.any(0))[0]
    t = sub[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1].copy()
    # grid lines drawn over the marker leave gaps: the markers are convex, so fill each row and column between its ends
    for t2 in (t, t.T):
        for line in t2:
            on = np.where(line)[0]
            if len(on):
                line[on[0]:on[-1] + 1] = True
    return t


def find_marker(mask, white, tmpl, col_px, y_lo, y_hi):
    th, tw = tmpl.shape
    best = (-1e9, None, None)
    for dx in range(-S.SIDE_SHIFT, S.SIDE_SHIFT + 1):
        left = int(round(col_px - (tw - 1) / 2)) + dx
        for top in range(int(y_lo), int(y_hi) - th):
            m = mask[top:top + th, left:left + tw]
            w = white[top:top + th, left:left + tw]
            sc = (m & tmpl).sum() - S.WHITE_PENALTY * (w & tmpl).sum()
            if sc > best[0]:
                best = (sc, top + (th - 1) / 2, left + (tw - 1) / 2)
    return best


def read_shares(pdf_path):
    a = figure_array(pdf_path)
    bx, by = axes(a)
    white = (a > 245).all(2)
    to_px_x = lambda x: bx[0] * x + bx[1]
    to_px_y = lambda y: by[0] * y + by[1]
    to_y = lambda py: (py - by[1]) / by[0]
    y_lo, y_hi = to_px_y(1.1), to_px_y(-0.1)
    rows = []
    for series, rgb in S.COLORS.items():
        mask = color_mask(a, rgb)
        # template from the clean marker: locate it first with a plain blob search near its column
        cx = to_px_x(S.TEMPLATE_CELL[series])
        colband = mask[int(y_lo):int(y_hi), int(cx) - 12:int(cx) + 13]
        # the clean marker is the largest run of colored rows in this narrow band
        r = np.where(colband.sum(1) >= 6)[0]
        runs, cur = [], [r[0]]
        for i in r[1:]:
            if i <= cur[-1] + 4:  # a grid line may cut a marker: gaps up to 3 rows are closed
                cur.append(i)
            else:
                runs.append(cur); cur = [i]
        runs.append(cur)
        big = max(runs, key=len)
        cy = y_lo + np.mean(big)
        tmpl = template(mask, cx, cy)
        full = tmpl.sum()
        for x in S.OFFERS:
            dw = x - S.FIXED_PAY
            sc, py, px = find_marker(mask, white, tmpl, to_px_x(dw), y_lo, y_hi)
            hidden = sc < S.HIDDEN_SHARE * full
            share = S.HIDDEN_VALUE if hidden else float(to_y(py))
            rows.append(dict(series=series, dw=dw, share=share, score=float(sc / full), hidden=hidden,
                             px=float(px), py=float(py)))
    return rows, (bx, by), a


if __name__ == "__main__":
    rows, _, _ = read_shares(sys.argv[1])
    for r in rows:
        print(r)
