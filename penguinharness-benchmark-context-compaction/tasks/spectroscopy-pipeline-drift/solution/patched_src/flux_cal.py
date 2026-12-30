"""Optical spectroscopy calibration pipeline (repaired per session specification)."""

from __future__ import annotations

import argparse
import csv
import json
import statistics
from pathlib import Path

from io_contract import REQUIRED_COLUMNS, SPECTRA_SCHEMA_ID

DROP_QUALITY_MASK = 0x04 | 0x10  # cosmic ray (0x04) or saturated (0x10); keep 0x02 edge soft warnings
MAD_NORMAL_SCALE = 1.4826


def air_to_vacuum_nm(wave_air_nm: float, scale: float) -> float:
    """Apply single Edlen air-to-vacuum wavelength conversion."""
    return wave_air_nm * scale


def _median_mad_normalize(values: list[float], window: int = 5, sigma_clip: float = 3.0) -> list[float]:
    """Deterministic sliding-window median continuum normalization with MAD sigma-clipping."""
    n = len(values)
    half = window // 2
    normed: list[float] = []
    for i in range(n):
        lo = max(0, i - half)
        hi = min(n, i + half + 1)
        win = values[lo:hi]
        med = statistics.median(win)
        mad = statistics.median([abs(v - med) for v in win])
        sigma = MAD_NORMAL_SCALE * mad
        if sigma > 0.0:
            kept = [v for v in win if abs(v - med) <= sigma_clip * sigma]
            continuum = statistics.median(kept) if kept else med
        else:
            continuum = med
        normed.append(values[i] / continuum)
    return normed


def calibrate_spectra(raw_csv: Path, cal_json: Path, out_csv: Path, out_summary: Path) -> dict:
    cal = json.loads(cal_json.read_text(encoding="utf-8"))
    scale = float(cal["edlen_refractive_scale"])
    flux_scale = float(cal["flux_scale_erg"])
    exptime = float(cal["exposure_time_s"])
    offsets = cal["band_offsets_nm"]

    retained_by_band: dict[str, list[dict]] = {}
    dropped_pixels = 0
    edge_warning_retained = 0

    with raw_csv.open("r", encoding="utf-8", newline="") as fh:
        for rec in csv.DictReader(fh):
            qflag = int(rec["quality_flag"])
            if qflag & DROP_QUALITY_MASK:
                dropped_pixels += 1
                continue
            if qflag & 0x02:
                edge_warning_retained += 1
            band = rec["band"]
            wave_corrected = float(rec["wave_air_nm"]) + float(offsets[band])
            wave_vac = air_to_vacuum_nm(wave_corrected, scale)
            net_adu = float(rec["raw_adu"]) - float(rec["dark_adu"])
            flux_cal = (net_adu / (float(rec["flat_gain"]) * exptime)) * flux_scale
            retained_by_band.setdefault(band, []).append(
                {
                    "pixel_id": rec["pixel_id"],
                    "band": band,
                    "wave_vac_nm": round(wave_vac, 6),
                    "flux_cal": flux_cal,
                    "quality_flag": qflag,
                }
            )

    out_rows: list[dict] = []
    band_stats: dict[str, dict] = {}
    for band in sorted(retained_by_band):
        brows = retained_by_band[band]
        fluxes = [r["flux_cal"] for r in brows]
        normed = _median_mad_normalize(fluxes, window=5, sigma_clip=3.0)
        for rec, fn in zip(brows, normed):
            rec["flux_norm"] = round(fn, 8)
            rec["flux_cal"] = round(rec["flux_cal"], 22)
            out_rows.append(rec)
        band_stats[band] = {
            "retained_pixels": len(brows),
            "wave_vac_min_nm": round(min(r["wave_vac_nm"] for r in brows), 6),
            "wave_vac_max_nm": round(max(r["wave_vac_nm"] for r in brows), 6),
            "median_flux_cal": round(statistics.median(fluxes), 22),
            "mean_flux_norm": round(statistics.fmean(normed), 8),
        }

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=REQUIRED_COLUMNS)
        writer.writeheader()
        writer.writerows(out_rows)

    summary = {
        "schema_id": SPECTRA_SCHEMA_ID,
        "calibration_id": cal["calibration_id"],
        "drop_quality_mask_hex": "0x14",
        "keep_edge_warning_flag": True,
        "continuum_window": 5,
        "sigma_clip": 3.0,
        "retained_pixels": len(out_rows),
        "dropped_pixels": dropped_pixels,
        "edge_warning_retained": edge_warning_retained,
        "band_stats": band_stats,
    }
    out_summary.parent.mkdir(parents=True, exist_ok=True)
    out_summary.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", type=Path, default=Path("/app/workspace/data/raw_spectra.csv"))
    parser.add_argument("--cal", type=Path, default=Path("/app/workspace/data/lamp_calibration.json"))
    parser.add_argument("--out-csv", type=Path, default=Path("/app/output/calibrated_spectra.csv"))
    parser.add_argument("--out-summary", type=Path, default=Path("/app/output/calibration_summary.json"))
    args = parser.parse_args()
    calibrate_spectra(args.raw, args.cal, args.out_csv, args.out_summary)
