"""Immutable I/O schema contract for downstream spectral line-fitting pipelines."""

SPECTRA_SCHEMA_ID = "OPT_SPEC_CAL_V3_LOCKED"
REQUIRED_COLUMNS = [
    "pixel_id",
    "band",
    "wave_vac_nm",
    "flux_cal",
    "flux_norm",
    "quality_flag",
]
