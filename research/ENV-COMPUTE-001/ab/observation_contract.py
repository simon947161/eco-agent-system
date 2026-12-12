"""Offline ClimateOS environmental observation admission checks.

This validates metadata and value shape only. It does not fetch, transform,
interpolate, or promote data. All test records are synthetic.
"""
from dataclasses import dataclass
from datetime import datetime, timezone
from math import isfinite
from math import cos

ALLOWED_STATUS = {"LIVE", "DELAYED", "STALE", "OFFLINE", "FALLBACK", "RECOVERING", "UNVERIFIED"}
ALLOWED_KIND = {"OBSERVED_STATE", "CONSTRAINED_ESTIMATE", "SIMULATED_STATE", "SYNTHETIC_TEST"}


@dataclass(frozen=True)
class Observation:
    source_id: str
    variable: str
    value: float
    unit: str
    valid_time_utc: str
    support: str
    evidence_kind: str
    licence: str
    version: str
    quality: str
    uncertainty: str
    provenance_url: str
    status: str


def validate(record: Observation) -> list[str]:
    """Return stable, human-readable admission errors; [] means schema-valid only."""
    errors: list[str] = []
    required = ("source_id", "variable", "unit", "support", "licence", "version",
                "quality", "uncertainty", "provenance_url")
    for name in required:
        if not str(getattr(record, name, "")).strip():
            errors.append(f"missing:{name}")
    if record.status not in ALLOWED_STATUS:
        errors.append("invalid:status")
    if record.evidence_kind not in ALLOWED_KIND:
        errors.append("invalid:evidence_kind")
    if record.evidence_kind == "SYNTHETIC_TEST" and record.status not in {"UNVERIFIED", "OFFLINE"}:
        errors.append("synthetic_cannot_be_live")
    if not isinstance(record.value, (int, float)) or not isfinite(record.value):
        errors.append("invalid:value")
    try:
        stamp = datetime.fromisoformat(record.valid_time_utc.replace("Z", "+00:00"))
        if stamp.tzinfo is None or stamp.utcoffset() != timezone.utc.utcoffset(stamp):
            errors.append("time:not_utc_aware")
    except (TypeError, ValueError, AttributeError):
        errors.append("time:invalid_iso8601")
    if record.unit in {"", "unknown", "unspecified"}:
        errors.append("unit:unknown")
    if record.support in {"", "unknown", "unspecified"}:
        errors.append("support:unknown")
    return errors


def admit(record: Observation) -> Observation:
    errors = validate(record)
    if errors:
        raise ValueError(";".join(errors))
    return record


def saastamoinen_zhd_m(surface_pressure_hpa: float, latitude_rad: float, station_height_km: float) -> float:
    """Hydrostatic zenith delay in metres; caller must supply station-height pressure."""
    if not all(isfinite(x) for x in (surface_pressure_hpa, latitude_rad, station_height_km)):
        raise ValueError("inputs_must_be_finite")
    if surface_pressure_hpa <= 0:
        raise ValueError("pressure_must_be_positive")
    denominator = 1 - 0.00266 * cos(2 * latitude_rad) - 0.00028 * station_height_km
    if denominator <= 0:
        raise ValueError("invalid_geometry")
    return 0.0022768 * surface_pressure_hpa / denominator


def pwv_conversion_factor_kg_m2_per_m(t_mean_k: float, rho_water_kg_m3: float = 1000.0,
                                      rv_j_kg_k: float = 461.5, k2_prime_k_hpa: float = 22.1,
                                      k3_k2: float = 373900.0) -> float:
    """Return Pi for PWV[kg m-2] = Pi * ZWD[m]; constants/temperature are explicit."""
    if not all(isfinite(x) for x in (t_mean_k, rho_water_kg_m3, rv_j_kg_k, k2_prime_k_hpa, k3_k2)):
        raise ValueError("inputs_must_be_finite")
    if min(t_mean_k, rho_water_kg_m3, rv_j_kg_k, k2_prime_k_hpa, k3_k2) <= 0:
        raise ValueError("inputs_must_be_positive")
    return 1e6 / (rho_water_kg_m3 * rv_j_kg_k * (k3_k2 / t_mean_k + k2_prime_k_hpa))
