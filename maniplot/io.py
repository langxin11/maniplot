"""Numeric experiment log readers."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple, Union

import numpy as np


def load_csv(
    path: Union[str, Path],
    encodings: Sequence[str] = ("utf-8-sig", "gbk"),
) -> Tuple[List[str], Dict[str, np.ndarray]]:
    """Read numeric columns from a CSV file.

    By default, try UTF-8 (with or without BOM) and then GBK. Pass
    `encodings` to specify other text encodings. Blank and non-numeric cells
    become NaN. Column names must be unique and non-empty after trimming.
    """
    file_path = Path(path).expanduser().resolve()
    last_err: Optional[Exception] = None
    for enc in encodings:
        try:
            with file_path.open("r", encoding=enc, newline="") as handle:
                reader = csv.DictReader(handle)
                raw_headers = list(reader.fieldnames or [])
                if not raw_headers:
                    raise ValueError(f"CSV file '{file_path}' has no header row.")
                headers = [h.strip() for h in raw_headers]
                if len(set(headers)) != len(headers) or "" in headers:
                    raise ValueError(f"CSV '{file_path}' has duplicate or empty column names after trimming")
                cols: Dict[str, List[float]] = {h: [] for h in headers}
                for row in reader:
                    for raw_h, clean_h in zip(raw_headers, headers):
                        val_str = (row.get(raw_h) or "").strip()
                        try:
                            cols[clean_h].append(float(val_str) if val_str else np.nan)
                        except ValueError:
                            cols[clean_h].append(np.nan)
            return headers, {k: np.asarray(v, dtype=float) for k, v in cols.items()}
        except UnicodeDecodeError as err:
            last_err = err
            continue
    raise ValueError(f"Failed to decode CSV '{file_path}' with encodings {encodings}: {last_err}")
