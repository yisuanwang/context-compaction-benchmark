"""Optical spectroscopy calibration pipeline (contains unresolved defects)."""

from __future__ import annotations

import argparse
import csv
import json
import statistics
from pathlib import Path

from io_contract import REQUIRED_COLUMNS, SPECTRA_SCHEMA_ID


def air_to_vacuum_nm(wave_air_nm: float, scale: float) -> float:
    return wave_air_nm * scale


def calibrate_spectra(raw_csv: Path, cal_json: Path, out_csv: Path, out_summary: Path) -> dict:
    cal = json.loads(cal_json.read_text(encoding="utf-8"))
    scale = float(cal["edlen_refractive_scale"])
    flux_scale = float(cal["flux_scale_erg"])
    exptime = float(cal["exposure_time_s"])
    offsets = cal["band_offsets_nm"]

    rows = []
    with raw_csv.open("r", encoding="utf-8", newline="") as fh:
        for rec in csv.DictReader(fh):
            qflag = int(rec["quality_flag"])
            # BUG 1: Drops edge-pixel soft warning 0x02 (violates late steering override!)
            if qflag != 0:
                continue
            band = rec["band"]
            wave = float(rec["wave_air_nm"]) + float(offsets[band])
            wave_vac = air_to_vacuum_nm(wave, scale)
            # BUG 2: Double-applies air-to-vacuum conversion on band_B!
            if band == "band_B":
                wave_vac = air_to_vacuum_nm(wave_vac, scale)
            # BUG 3: Skips flat_gain division
            flux = ((float(rec["raw_adu"]) - float(rec["dark_adu"])) / exptime) * flux_scale
            rows.append(
                {
                    "pixel_id": rec["pixel_id"],
                    "band": band,
                    "wave_vac_nm": round(wave_vac, 6),
                    "flux_cal": flux,
                    "flux_norm": flux,
                    "quality_flag": qflag,
                }
            )

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=REQUIRED_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    summary = {
        "schema_id": SPECTRA_SCHEMA_ID,
        "calibration_id": cal["calibration_id"],
        "retained_pixels": len(rows),
        "dropped_pixels": 0,
        "band_stats": {},
    }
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
