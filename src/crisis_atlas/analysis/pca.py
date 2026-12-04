"""PCA hai chế độ.

Historical Atlas: chuẩn hóa và PCA fit trên toàn bộ lịch sử (phân tích hồi cứu).
Blind Replay:     chuẩn hóa và PCA fit trên các tháng <= calibration_end rồi đóng băng; các tháng sau chỉ được chiếu.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.manifold import trustworthiness

from crisis_atlas.config import settings

from .spaces import Scaler, calibration_mask, space_columns, space_matrix


@dataclass
class PcaRun:
    mode: str
    space: str
    scaling: str
    scaler: Scaler
    pca: PCA
    columns: list[str]
    X: np.ndarray            # không gian gốc đã chuẩn hóa và nhân trọng số nhóm (n × d)
    coords: pd.DataFrame     # date, country, PC1.., in_fit
    explained: np.ndarray
    loadings: pd.DataFrame   # d × n_components


def run_pca(df: pd.DataFrame, mode: str, space: str, scaling: str | None = None) -> PcaRun:
    """mode: 'historical' hoặc 'blind'. scaling: 'pooled' hoặc 'per_country' (mặc định theo config)."""
    cfg = settings()["features"]
    scaling = scaling or cfg["scaling"]
    cols = space_columns(space)
    fit_mask = np.ones(len(df), bool) if mode == "historical" else calibration_mask(df)
    scaler = Scaler.fit(df, cols, mask=fit_mask, per_country=(scaling == "per_country"))
    z = scaler.transform(df, cols)
    X, names = space_matrix(z, space)
    n_comp = min(cfg["pca_components"], X.shape[1])
    pca = PCA(n_components=n_comp, random_state=0).fit(X[fit_mask])
    # Dấu của PCA tùy ý: quy ước loading có |giá trị| lớn nhất của mỗi thành phần là dương, để kết quả lặp lại được.
    flip = np.sign(pca.components_[np.arange(n_comp), np.abs(pca.components_).argmax(axis=1)])
    pca.components_ = pca.components_ * flip[:, None]
    scores = pca.transform(X)
    coords = df[["date", "country"]].copy()
    for i in range(n_comp):
        coords[f"PC{i + 1}"] = scores[:, i]
    coords["in_fit"] = fit_mask
    loadings = pd.DataFrame(pca.components_.T, index=names, columns=[f"PC{i + 1}" for i in range(n_comp)])
    return PcaRun(mode, space, scaling, scaler, pca, names, X, coords, pca.explained_variance_ratio_, loadings)


def trust_2d(run: PcaRun, n_neighbors: int = 20, sample: int = 2500, seed: int = 0) -> float:
    """Độ tin cậy của bản chiếu PC1–PC2 (sklearn trustworthiness): 1 = láng giềng trong 2D đúng như trong không gian gốc."""
    rng = np.random.default_rng(seed)
    idx = np.sort(rng.choice(len(run.X), size=min(sample, len(run.X)), replace=False))
    return float(trustworthiness(run.X[idx], run.coords[["PC1", "PC2"]].to_numpy()[idx], n_neighbors=n_neighbors))


def phase_separation(coords: pd.DataFrame, phase: pd.Series, comps: tuple[str, ...] = ("PC1", "PC2")) -> pd.DataFrame:
    """Khác biệt chuẩn hóa (Cohen's d) giữa pha pre và normal trên từng thành phần: mô tả, không phải kiểm định."""
    rows = []
    for c in comps:
        a, b = coords.loc[phase == "pre", c], coords.loc[phase == "normal", c]
        sp = np.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1)) / (len(a) + len(b) - 2))
        rows.append({"component": c, "mean_pre": a.mean(), "mean_normal": b.mean(),
                     "cohens_d": (a.mean() - b.mean()) / sp, "n_pre": len(a), "n_normal": len(b)})
    return pd.DataFrame(rows)
