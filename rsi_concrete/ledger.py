"""Cost ledger, frozen plans and small reporting helpers shared by the labs."""
from __future__ import annotations

import csv
import datetime as _dt
import json
import platform
import time
from contextlib import contextmanager
from pathlib import Path

from .contract import sha256_file, sha256_text


def now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Ledger:
    """Append-only CSV of every unit of work and its measured cost.

    kind is one of: fit, proposal, replay, check, render, outer_proposal.
    Agent/LLM inference cost is recorded as 'unknown' because the research
    procedures here are executable code; the AI coding assistant that wrote the
    code is outside the measured loop.
    """

    FIELDS = ["timestamp", "phase", "kind", "item", "seconds", "fits", "note"]

    def __init__(self, path: Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "w", newline="") as fh:
            csv.writer(fh).writerow(self.FIELDS)
        self.rows: list[dict] = []

    def add(self, phase, kind, item, seconds, fits=0, note=""):
        row = {
            "timestamp": now(),
            "phase": phase,
            "kind": kind,
            "item": item,
            "seconds": round(float(seconds), 6),
            "fits": int(fits),
            "note": note,
        }
        self.rows.append(row)
        with open(self.path, "a", newline="") as fh:
            csv.DictWriter(fh, self.FIELDS).writerow(row)
        return row

    @contextmanager
    def timed(self, phase, kind, item, fits=0, note=""):
        t0 = time.perf_counter()
        yield
        self.add(phase, kind, item, time.perf_counter() - t0, fits, note)

    def totals(self) -> dict:
        out: dict = {}
        for r in self.rows:
            k = (r["phase"], r["kind"])
            s = out.setdefault(k, {"seconds": 0.0, "fits": 0, "n": 0})
            s["seconds"] += r["seconds"]
            s["fits"] += r["fits"]
            s["n"] += 1
        return out

    def totals_markdown(self) -> str:
        lines = ["| Phase | Kind | Units | Fits | Seconds |", "|---|---|---:|---:|---:|"]
        for (phase, kind), s in self.totals().items():
            lines.append(f"| {phase} | {kind} | {s['n']} | {s['fits']} | {s['seconds']:.4f} |")
        lines.append("| *agent / LLM inference* | — | — | — | unknown (not part of the measured loop) |")
        return "\n".join(lines)


def freeze(path: Path, payload: dict | str) -> str:
    """Write a plan/policy/choice file *before* execution and return its hash."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = payload if isinstance(payload, str) else json.dumps(payload, indent=2, sort_keys=True)
    path.write_text(text)
    return sha256_text(text)[:16]


def check_frozen(path: Path, expected_hash: str) -> None:
    text = Path(path).read_text()
    actual = sha256_text(text)[:16]
    if actual != expected_hash:
        raise RuntimeError(f"{path} changed after freezing: {actual} != {expected_hash}")


def env_info() -> dict:
    import numpy, pandas, sklearn  # noqa: E401

    return {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "numpy": numpy.__version__,
        "pandas": pandas.__version__,
        "scikit-learn": sklearn.__version__,
    }


def write_json(path: Path, obj) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=2, default=str)


def md_table(rows: list[dict], cols: list[str], headers: list[str] | None = None) -> str:
    headers = headers or cols
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for r in rows:
        cells = []
        for c in cols:
            v = r.get(c, "")
            if isinstance(v, float):
                v = f"{v:.2e}" if (v != 0 and abs(v) < 0.01) else f"{v:.3f}"
            cells.append("" if v is None else str(v))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def file_hash(path: Path) -> str:
    return sha256_file(Path(path))[:16]


def banner(title: str) -> None:
    print("\n" + "=" * 78)
    print(title)
    print("=" * 78)
