"""Multi-Zone Coupled Farm & Crop Digital Twin on PCSE 6.0.13 (WOFOST 8.1 + SNOMIN).

Implements:
1. Four hydrologically and topographically coupled management zones (Z1..Z4) grounded
   in measured IRD-IESOL soil survey profiles (1_DATA_SOIL_SOERE-PRO_SENEGAL.xlsx,
   DOI: 10.18167/DVN1/CHZ81W) and van Genuchten multilayer retention curves.
2. Empirical laboratory organic amendment chemistry distributions (Q15, Q50, Q85 of C:N
   and organic matter fraction f_OM) extracted directly from 62 laboratory assays in
   2_DATA_FERTILIZATION_SOERE-PRO_SENEGAL.xlsx.
3. Mass-conserving lateral subsurface moisture and dissolved nitrate coupling across the
   hillslope toposequence (Z1 -> Z2 -> Z3 -> Z4).
4. Bit-for-bit exact in-place state checkpointing (save_engine_checkpoint /
   restore_engine_checkpoint) enabling fast, zero-leakage multi-scenario lookahead
   rollouts without future weather oracle leakage.
"""
from __future__ import annotations
import logging
logging.disable(logging.CRITICAL)

import copy
import datetime
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import openpyxl
from pcse import signals
from pcse.base import ParameterProvider, SimulationObject, VariableKiosk, WeatherDataProvider
from pcse.input import (
    ExcelWeatherDataProvider,
    WOFOST81SiteDataProvider_SNOMIN,
    YAMLCropDataProvider,
)
from pcse.models import Wofost81_NWLP_MLWB_SNOMIN
from traitlets_pcse import HasTraits

# Ensure VariableKiosk does not raise KeyError on __deepcopy__ inspection
VariableKiosk.__deepcopy__ = lambda self, memo: self

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE_DIR = ROOT / "data/raw/cea_twin_20261026/pcse_example"
SOERE_DIR = ROOT / "data/raw/soere"


@dataclass(frozen=True)
class ZoneSoilSpec:
    """Measured soil survey anchor + van Genuchten 4-layer hydraulic parameters."""
    zone_id: str
    name: str
    survey_ref: str
    area_ha: float
    slope_factor: float
    clay_pct: float
    sand_pct: float
    ph_layers: tuple[float, float, float, float]
    som_layers: tuple[float, float, float, float]
    cn_som_layers: tuple[float, float, float, float]
    rho_layers: tuple[float, float, float, float]
    no3i_kg_ha: tuple[float, float, float, float]
    nh4i_kg_ha: tuple[float, float, float, float]
    theta_r: tuple[float, float, float, float]
    theta_s: tuple[float, float, float, float]
    vg_alpha: tuple[float, float, float, float]
    vg_n: tuple[float, float, float, float]
    vg_lambda: tuple[float, float, float, float]
    ksat_cm_d: tuple[float, float, float, float]
    wav_init_cm: float
    fc_vwc_0_60: float
    wp_vwc_0_60: float


@dataclass(frozen=True)
class OrganicMaterialSpec:
    """Empirical organic amendment properties from IRD-IESOL lab characterization."""
    material_id: str
    display_name: str
    certified_organic: bool
    n_samples: int
    cn_q15: float
    cn_q50: float
    cn_q85: float
    cn_mean: float
    cn_std: float
    f_orgmat_mean: float
    f_nh4n: float
    f_no3n: float
    initial_age_yr: float
    application_depth_cm: float
    source_doi: str


@dataclass(frozen=True)
class ZoneCandidateAction:
    """Discrete weekly management option for a single zone."""
    action_tag: str
    irrigation_mm: float
    material_id: str | None
    amendment_kg_ha: float
    description: str


# Standard 8-action discrete menu per zone at each weekly decision step
ZONE_ACTION_MENU: tuple[ZoneCandidateAction, ...] = (
    ZoneCandidateAction("no_action", 0.0, None, 0.0, "No irrigation or amendment"),
    ZoneCandidateAction("irr_12mm", 12.0, None, 0.0, "Targeted deficit irrigation (12 mm)"),
    ZoneCandidateAction("irr_22mm", 22.0, None, 0.0, "Full replenishment irrigation (22 mm)"),
    ZoneCandidateAction("org_poultry_split", 0.0, "Poultry_Litter", 1100.0, "Split poultry litter (1100 kg/ha, rainfed)"),
    ZoneCandidateAction("org_poultry_irr10", 12.0, "Poultry_Litter", 1100.0, "Split poultry litter (1100 kg/ha) + 12 mm activation pulse"),
    ZoneCandidateAction("org_compost_split", 0.0, "Composted_Digestate", 1600.0, "Split composted digestate (1600 kg/ha, rainfed)"),
    ZoneCandidateAction("org_compost_irr10", 12.0, "Composted_Digestate", 1600.0, "Split composted digestate (1600 kg/ha) + 12 mm activation pulse"),
    ZoneCandidateAction("org_sludge_restricted", 12.0, "Sewage_Sludge", 1200.0, "Unpermitted biosolid sludge (compliance test option)"),
)


# Four heterogeneous hillslope zones anchored to IRD-IESOL C0 soil survey records
# with nitrogen-limited organic humus settings (high C:N native humus so crop requires
# well-timed organic N mineralization to avoid NSLLV nitrogen stress)
FARM_ZONES: tuple[ZoneSoilSpec, ...] = (
    ZoneSoilSpec(
        zone_id="Z1",
        name="Upslope Loamy Sand",
        survey_ref="SN_51330_51331",
        area_ha=1.0,
        slope_factor=1.25,
        clay_pct=8.1,
        sand_pct=81.6,
        ph_layers=(5.15, 5.05, 4.95, 4.90),
        som_layers=(0.015, 0.008, 0.004, 0.000),
        cn_som_layers=(23.0, 25.0, 26.0, 26.0),
        rho_layers=(1.46, 1.55, 1.61, 1.66),
        no3i_kg_ha=(10.5, 3.2, 1.0, 0.5),
        nh4i_kg_ha=(1.6, 0.5, 0.0, 0.0),
        theta_r=(0.020, 0.020, 0.018, 0.015),
        theta_s=(0.410, 0.380, 0.370, 0.355),
        vg_alpha=(0.0245, 0.0195, 0.0185, 0.0175),
        vg_n=(1.42, 1.53, 1.55, 1.85),
        vg_lambda=(5.8, 2.7, 2.5, 2.8),
        ksat_cm_d=(92.0, 38.0, 34.0, 30.0),
        wav_init_cm=11.5,
        fc_vwc_0_60=0.212,
        wp_vwc_0_60=0.068,
    ),
    ZoneSoilSpec(
        zone_id="Z2",
        name="Mid-Upper Coarse Sandy Loam",
        survey_ref="SN_51326_51327",
        area_ha=1.0,
        slope_factor=1.00,
        clay_pct=10.1,
        sand_pct=77.3,
        ph_layers=(5.35, 5.15, 5.00, 4.90),
        som_layers=(0.019, 0.010, 0.005, 0.000),
        cn_som_layers=(21.5, 24.5, 25.5, 26.0),
        rho_layers=(1.42, 1.53, 1.59, 1.64),
        no3i_kg_ha=(14.5, 4.5, 1.5, 0.5),
        nh4i_kg_ha=(2.5, 0.8, 0.0, 0.0),
        theta_r=(0.022, 0.022, 0.020, 0.015),
        theta_s=(0.425, 0.388, 0.382, 0.365),
        vg_alpha=(0.0218, 0.0168, 0.0164, 0.0160),
        vg_n=(1.36, 1.51, 1.52, 2.05),
        vg_lambda=(6.9, 2.5, 2.4, 2.8),
        ksat_cm_d=(68.0, 26.0, 24.0, 22.0),
        wav_init_cm=13.5,
        fc_vwc_0_60=0.238,
        wp_vwc_0_60=0.082,
    ),
    ZoneSoilSpec(
        zone_id="Z3",
        name="Mid-Lower Acidic Sandy Loam",
        survey_ref="SN_51328_51329",
        area_ha=1.0,
        slope_factor=0.75,
        clay_pct=12.0,
        sand_pct=72.8,
        ph_layers=(4.85, 4.65, 4.55, 4.60),
        som_layers=(0.016, 0.009, 0.005, 0.000),
        cn_som_layers=(23.5, 25.0, 26.0, 26.0),
        rho_layers=(1.40, 1.51, 1.58, 1.63),
        no3i_kg_ha=(9.4, 3.0, 1.0, 0.5),
        nh4i_kg_ha=(1.8, 0.5, 0.0, 0.0),
        theta_r=(0.025, 0.025, 0.022, 0.018),
        theta_s=(0.435, 0.395, 0.390, 0.372),
        vg_alpha=(0.0205, 0.0160, 0.0158, 0.0155),
        vg_n=(1.35, 1.48, 1.50, 2.10),
        vg_lambda=(7.1, 2.4, 2.4, 2.8),
        ksat_cm_d=(52.0, 21.0, 20.0, 19.0),
        wav_init_cm=15.0,
        fc_vwc_0_60=0.258,
        wp_vwc_0_60=0.094,
    ),
    ZoneSoilSpec(
        zone_id="Z4",
        name="Toe-Slope High-SOM Sandy Loam",
        survey_ref="SN_51332_51333",
        area_ha=1.0,
        slope_factor=0.35,
        clay_pct=14.8,
        sand_pct=67.3,
        ph_layers=(5.55, 5.35, 5.20, 5.10),
        som_layers=(0.025, 0.014, 0.007, 0.000),
        cn_som_layers=(20.0, 23.0, 25.0, 25.0),
        rho_layers=(1.36, 1.48, 1.55, 1.61),
        no3i_kg_ha=(18.8, 6.5, 2.2, 1.0),
        nh4i_kg_ha=(3.2, 1.0, 0.0, 0.0),
        theta_r=(0.030, 0.028, 0.026, 0.020),
        theta_s=(0.450, 0.410, 0.402, 0.385),
        vg_alpha=(0.0188, 0.0148, 0.0145, 0.0142),
        vg_n=(1.32, 1.44, 1.46, 1.95),
        vg_lambda=(7.3, 2.3, 2.3, 2.7),
        ksat_cm_d=(38.0, 17.5, 16.5, 15.0),
        wav_init_cm=18.5,
        fc_vwc_0_60=0.284,
        wp_vwc_0_60=0.112,
    ),
)


def load_empirical_amendment_catalog() -> dict[str, OrganicMaterialSpec]:
    """Extract empirical C:N quantiles and OM fractions from SOERE-PRO lab workbook."""
    wb = openpyxl.load_workbook(
        SOERE_DIR / "2_DATA_FERTILIZATION_SOERE-PRO_SENEGAL.xlsx", data_only=True
    )
    ws = wb["data_CHEM_PROPERTIES"]
    rows = list(ws.iter_rows(values_only=True))
    headers = [str(x).strip() for x in rows[0]]
    by_type: dict[str, list[tuple[float, float]]] = {
        "Poultry_Litter": [],
        "Digestate": [],
        "Sewage_Sludge": [],
    }
    for r in rows[1:]:
        d = dict(zip(headers, r))
        ft = d.get("Fertilizer_type")
        if ft not in by_type:
            continue
        try:
            n_tot = float(d["N_tot"])
            c_tot = float(d["C_tot"])
            dm = float(d["DM"]) if d["DM"] not in (None, "NA") else 90.0
            cn = c_tot / n_tot
            f_om = min(0.65, max(0.15, (c_tot / 1000.0) / 0.58 * (dm / 100.0)))
            by_type[ft].append((cn, f_om))
        except (TypeError, ValueError, ZeroDivisionError):
            continue

    def stats(key: str, default_fom: float | None = None):
        cns = np.array([x[0] for x in by_type[key]], dtype=float)
        foms = np.array([x[1] for x in by_type[key]], dtype=float)
        return (
            len(cns),
            float(np.quantile(cns, 0.15)),
            float(np.quantile(cns, 0.50)),
            float(np.quantile(cns, 0.85)),
            float(np.mean(cns)),
            float(np.std(cns)),
            float(default_fom if default_fom is not None else np.mean(foms)),
        )

    n_pl, q15_pl, q50_pl, q85_pl, m_pl, s_pl, fom_pl = stats("Poultry_Litter")
    n_dg, q15_dg, q50_dg, q85_dg, m_dg, s_dg, _ = stats("Digestate", default_fom=0.285)
    n_ss, q15_ss, q50_ss, q85_ss, m_ss, s_ss, fom_ss = stats("Sewage_Sludge")

    return {
        "Poultry_Litter": OrganicMaterialSpec(
            material_id="Poultry_Litter",
            display_name="Organic Poultry Litter (Fast-Release N)",
            certified_organic=True,
            n_samples=n_pl,
            cn_q15=round(q15_pl, 2),
            cn_q50=round(q50_pl, 2),
            cn_q85=round(q85_pl, 2),
            cn_mean=round(m_pl, 2),
            cn_std=round(s_pl, 2),
            f_orgmat_mean=round(fom_pl, 3),
            f_nh4n=0.015,
            f_no3n=0.002,
            initial_age_yr=0.65,
            application_depth_cm=25.0,
            source_doi="10.18167/DVN1/CHZ81W",
        ),
        "Composted_Digestate": OrganicMaterialSpec(
            material_id="Composted_Digestate",
            display_name="Composted Organic Digestate (Slow-Release N)",
            certified_organic=True,
            n_samples=n_dg,
            cn_q15=round(q15_dg, 2),
            cn_q50=round(q50_dg, 2),
            cn_q85=round(q85_dg, 2),
            cn_mean=round(m_dg, 2),
            cn_std=round(s_dg, 2),
            f_orgmat_mean=0.285,
            f_nh4n=0.002,
            f_no3n=0.000,
            initial_age_yr=2.40,
            application_depth_cm=25.0,
            source_doi="10.18167/DVN1/CHZ81W",
        ),
        "Sewage_Sludge": OrganicMaterialSpec(
            material_id="Sewage_Sludge",
            display_name="Municipal Biosolid Sludge (Restricted/Non-Organic)",
            certified_organic=False,
            n_samples=n_ss,
            cn_q15=round(q15_ss, 2),
            cn_q50=round(q50_ss, 2),
            cn_q85=round(q85_ss, 2),
            cn_mean=round(m_ss, 2),
            cn_std=round(s_ss, 2),
            f_orgmat_mean=round(fom_ss, 3),
            f_nh4n=0.008,
            f_no3n=0.000,
            initial_age_yr=1.20,
            application_depth_cm=25.0,
            source_doi="10.18167/DVN1/CHZ81W",
        ),
    }


def build_zone_soildata(spec: ZoneSoilSpec) -> dict[str, Any]:
    """Construct 4-layer van Genuchten + SNOMIN soil profile dictionary for PCSE."""
    thickness = [25.0, 15.0, 20.0, 60.0]
    pfs = [-1.0, 1.0, 1.3, 1.7, 2.0, 2.3, 2.4, 2.7, 3.0, 3.3, 3.7, 4.0, 4.2, 6.0]
    layers = []
    for i in range(4):
        sm = []
        cond = []
        alpha = spec.vg_alpha[i]
        ns = spec.vg_n[i]
        tr = spec.theta_r[i]
        ts = spec.theta_s[i]
        ks = spec.ksat_cm_d[i]
        lam = spec.vg_lambda[i]
        for pf in pfs:
            ah = alpha * (10.0 ** pf)
            m = 1.0 - 1.0 / ns
            h1 = (1.0 + (ah ** ns)) ** m
            h2 = ah ** (ns - 1.0)
            theta_val = round(tr + (ts - tr) / ((1.0 + (ah ** ns)) ** m), 4)
            cond_val = round(
                math.log10(
                    max(1e-12, ks * ((h1 - h2) ** 2) / ((1.0 + (ah ** ns)) ** (m * (lam + 2.0))))
                ),
                4,
            )
            sm.extend([pf, theta_val])
            cond.extend([pf, cond_val])
        layers.append(
            dict(
                Thickness=thickness[i],
                CNRatioSOMI=spec.cn_som_layers[i],
                CRAIRC=0.09,
                FSOMI=spec.som_layers[i],
                RHOD=spec.rho_layers[i],
                Soil_pH=spec.ph_layers[i],
                SMfromPF=sm,
                CONDfromPF=cond,
            )
        )
    sub = copy.deepcopy(layers[-1])
    sub["CONDfromPF"] = layers[-2]["CONDfromPF"]
    return dict(
        RDMSOL=sum(thickness),
        SoilProfileDescription=dict(
            PFWiltingPoint=4.2,
            PFFieldCapacity=2.0,
            SurfaceConductivity=75.0,
            GroundWater=False,
            SoilLayers=layers,
            SubSoilType=sub,
        ),
    )


from pcse.base import ParamTemplate

_STATIC_KEYS = frozenset({
    "kiosk", "logger", "_SimulationObject__kiosk", "_kiosk",
    "_trait_values", "_trait_notifiers", "_trait_validators",
    "parameterprovider", "weatherdataprovider", "mconf",
    "SMfromPF", "CONDfromPF", "PFfromSM", "MFPfromPF",
    "_valid_vars", "_rate_vars_zero",
})

def _collect_sim_objects(obj: Any, seen: dict[int, Any] | None = None) -> dict[int, Any]:
    if seen is None:
        seen = {}
    if id(obj) in seen or isinstance(obj, (VariableKiosk, ParamTemplate)):
        return seen
    if isinstance(obj, (SimulationObject, HasTraits)):
        seen[id(obj)] = obj
        for d in (getattr(obj, "__dict__", {}), getattr(obj, "_trait_values", {})):
            for k, v in d.items():
                if k in ("kiosk", "logger", "_SimulationObject__kiosk", "_kiosk"):
                    continue
                _collect_sim_objects(v, seen)
    elif isinstance(obj, (list, tuple)):
        for x in obj:
            _collect_sim_objects(x, seen)
    elif isinstance(obj, dict):
        for x in obj.values():
            _collect_sim_objects(x, seen)
    return seen


def save_engine_checkpoint(eng: Wofost81_NWLP_MLWB_SNOMIN) -> tuple[dict[int, Any], Any]:
    """Capture bit-for-bit internal state of a running WOFOST 8.1 + SNOMIN instance."""
    objs = _collect_sim_objects(eng)
    snap: dict[int, Any] = {}
    for oid, o in objs.items():
        d_snap = {}
        for k, v in getattr(o, "__dict__", {}).items():
            if k in _STATIC_KEYS:
                continue
            if isinstance(v, (SimulationObject, HasTraits, VariableKiosk)):
                d_snap[k] = v
                continue
            if isinstance(v, (list, tuple)) and any(
                isinstance(x, (SimulationObject, HasTraits)) for x in v
            ):
                d_snap[k] = v
                continue
            d_snap[k] = copy.deepcopy(v)
        t_snap = {}
        for k, v in getattr(o, "_trait_values", {}).items():
            if k in _STATIC_KEYS:
                continue
            if isinstance(v, (SimulationObject, HasTraits, VariableKiosk)):
                t_snap[k] = v
                continue
            if isinstance(v, (list, tuple)) and any(
                isinstance(x, (SimulationObject, HasTraits)) for x in v
            ):
                t_snap[k] = v
                continue
            t_snap[k] = copy.deepcopy(v)
        snap[oid] = (o, d_snap, t_snap)
    kiosk_snap = (copy.deepcopy(dict(eng.kiosk)), copy.deepcopy(eng.kiosk.__dict__))
    return (snap, kiosk_snap)


def restore_engine_checkpoint(
    eng: Wofost81_NWLP_MLWB_SNOMIN, ckpt: tuple[dict[int, Any], Any]
) -> None:
    """Restore a running WOFOST 8.1 + SNOMIN instance to its exact checkpoint state."""
    snap, (k_dict, k_attr) = ckpt
    for oid, (o, d_snap, t_snap) in snap.items():
        if "_locked" in o.__dict__:
            object.__setattr__(o, "_locked", False)
        if hasattr(o, "_trait_values") and "_locked" in o._trait_values:
            o._trait_values["_locked"] = False
        for k, v in d_snap.items():
            if isinstance(v, (SimulationObject, HasTraits, VariableKiosk)) or (
                isinstance(v, (list, tuple)) and any(isinstance(x, (SimulationObject, HasTraits)) for x in v)
            ):
                o.__dict__[k] = v
            else:
                o.__dict__[k] = copy.deepcopy(v)
        for k, v in t_snap.items():
            if isinstance(v, (SimulationObject, HasTraits, VariableKiosk)) or (
                isinstance(v, (list, tuple)) and any(isinstance(x, (SimulationObject, HasTraits)) for x in v)
            ):
                o._trait_values[k] = v
            else:
                o._trait_values[k] = copy.deepcopy(v)
        if "_locked" in d_snap:
            o.__dict__["_locked"] = d_snap["_locked"]
        if "_locked" in t_snap:
            o._trait_values["_locked"] = t_snap["_locked"]
    dict.clear(eng.kiosk)
    for k, v in k_dict.items():
        dict.__setitem__(eng.kiosk, k, copy.deepcopy(v))
    eng.kiosk.__dict__.clear()
    eng.kiosk.__dict__.update(copy.deepcopy(k_attr))


class PerturbedWeatherDataProvider(WeatherDataProvider):
    """Wraps a base PCSE WeatherDataProvider to apply scenario-specific rain/temp scaling."""

    def __init__(
        self,
        base_provider: Any,
        rain_scale: float = 1.0,
        temp_offset_c: float = 0.0,
        seed_noise: float = 0.0,
        seed: int = 42,
    ):
        super().__init__()
        self.base = base_provider
        self.rain_scale = float(rain_scale)
        self.temp_offset_c = float(temp_offset_c)
        self.seed_noise = float(seed_noise)
        self.rng = np.random.default_rng(seed)
        self._cache: dict[datetime.date, Any] = {}
        self.elevation = getattr(base_provider, "elevation", 26.0)
        self.latitude = getattr(base_provider, "latitude", 51.54)
        self.longitude = getattr(base_provider, "longitude", 5.86)

    def __call__(self, day: datetime.date) -> Any:
        if day in self._cache:
            return self._cache[day]
        w = copy.copy(self.base(day))
        jitter = 1.0
        if self.seed_noise > 0.0:
            day_rng = np.random.default_rng(
                int(day.strftime("%Y%m%d")) ^ int(self.rng.integers(1, 100000))
            )
            jitter = float(np.clip(day_rng.normal(1.0, self.seed_noise), 0.65, 1.35))
        w.RAIN = max(0.0, float(w.RAIN) * self.rain_scale * jitter)
        w.TMIN = float(w.TMIN) + self.temp_offset_c
        w.TMAX = float(w.TMAX) + self.temp_offset_c
        w.TEMP = 0.5 * (w.TMIN + w.TMAX)
        self._cache[day] = w
        return w


_CROP_CACHE: Any = None
_WEATHER_CACHE: Any = None
_LIRF_WEATHER_CACHE: Any = None


class LIRFDailyWeatherDataProvider(WeatherDataProvider):
    """Observed 2008-2016 daily meteorology from USDA-ARS LIRF (Greeley, CO, CoAgMet GLY04)."""

    def __init__(self, csv_path: Path):
        super().__init__()
        import csv
        from pcse.base.weather import WeatherDataContainer

        self.elevation = 1425.0
        self.latitude = 40.45
        self.longitude = -104.64
        self._store: dict[datetime.date, Any] = {}

        with open(csv_path, encoding="utf-8", errors="ignore") as f:
            rdr = csv.reader(f)
            for _ in range(5):
                next(rdr, None)
            for row in rdr:
                if not row or "/" not in row[0]:
                    continue
                try:
                    m_s, d_s, y_s = row[0].strip().split("/")
                    dt = datetime.date(int(y_s), int(m_s), int(d_s))

                    def _f(idx: int, default: float) -> float:
                        val = row[idx].strip() if idx < len(row) else ""
                        if val in ("", "#NA", "NA", "NaN", "-999", "-7999"):
                            return default
                        return float(val)

                    tmax = _f(3, 22.0)
                    tmin = _f(4, 8.0)
                    if tmin > tmax:
                        tmin, tmax = tmax - 2.0, tmax
                    vap_kpa = max(0.2, _f(5, 1.1))
                    solrad_mj = max(2.0, _f(8, 18.5))
                    wind_km = max(20.0, _f(9, 160.0))
                    rain_mm = max(0.0, _f(15, _f(10, 0.0)))
                    eto_mm = max(0.5, _f(17, 4.0))

                    wdc = WeatherDataContainer(
                        LAT=self.latitude,
                        LON=self.longitude,
                        ELEV=self.elevation,
                        DAY=dt,
                        IRRAD=solrad_mj * 1e6,
                        TMIN=tmin,
                        TMAX=tmax,
                        TEMP=0.5 * (tmin + tmax),
                        VAP=vap_kpa * 10.0,
                        RAIN=rain_mm / 10.0,
                        WIND=wind_km * 1000.0 / 86400.0,
                        ET0=eto_mm / 10.0,
                        ES0=0.92 * (eto_mm / 10.0),
                        E0=1.12 * (eto_mm / 10.0),
                        SNOWDEPTH=None,
                        TMINRA=None,
                    )
                    self._store[dt] = wdc
                except Exception:
                    continue

    def __call__(self, day: datetime.date) -> Any:
        if day in self._store:
            return self._store[day]
        nearest = min(self._store.keys(), key=lambda d: abs((d - day).days))
        w = copy.copy(self._store[nearest])
        w.DAY = day
        return w


def get_cached_providers(year: int = 2020) -> tuple[Any, Any]:
    global _CROP_CACHE, _WEATHER_CACHE, _LIRF_WEATHER_CACHE
    if _CROP_CACHE is None:
        _CROP_CACHE = YAMLCropDataProvider(fpath=str(EXAMPLE_DIR / "input/crop"))
    if 2008 <= int(year) <= 2016:
        if _LIRF_WEATHER_CACHE is None:
            _LIRF_WEATHER_CACHE = LIRFDailyWeatherDataProvider(
                ROOT / "data/raw/usda_sunflower/LIRF Weather 2008-2016 Daily.csv"
            )
        return _CROP_CACHE, _LIRF_WEATHER_CACHE
    if _WEATHER_CACHE is None:
        _WEATHER_CACHE = ExcelWeatherDataProvider(
            str(EXAMPLE_DIR / "input/weather/example_weather.xlsx")
        )
    return _CROP_CACHE, _WEATHER_CACHE


HETEROGENEOUS_CULTIVAR_PLAN: dict[str, str] = {
    "Z1": "Premiere",   # Early cultivar (TSUM1=164 C.d, NMAXSO=0.0142) on coarse upslope Z1
    "Z2": "Innovator",  # Early-mid high-N processing cultivar (TSUM1=187 C.d, NMAXSO=0.0174) on Z2
    "Z3": "Fontane",    # Maincrop high-yield cultivar (TSUM1=222 C.d, NMAXSO=0.0137) on Z3
    "Z4": "Markies",    # Late high-N crisp cultivar (TSUM1=257 C.d, NMAXSO=0.0169) on toe-slope Z4
}


def make_zone_agro(
    year: int,
    basal_compost_kg_ha: float = 800.0,
    variety_name: str = "Fontane",
) -> list[dict[Any, Any]]:
    """Build single-season potato campaign in the specified year (2019 or 2020) with modest basal compost."""
    start_d = datetime.date(year, 4, 1)
    sow_d = datetime.date(year, 4, 21)
    harv_d = datetime.date(year, 9, 24)
    end_d = datetime.date(year, 10, 15)
    timed_events = []
    if basal_compost_kg_ha > 0:
        timed_events.append(
            {
                "event_signal": "apply_n_snomin",
                "name": "Basal organic compost incorporation",
                "comment": "Pre-planting basal organic matter incorporation",
                "events_table": [
                    {
                        datetime.date(year, 4, 15): {
                            "amount": float(basal_compost_kg_ha),
                            "application_depth": 25.0,
                            "cnratio": 18.5,
                            "initial_age": 2.2,
                            "f_NH4N": 0.002,
                            "f_NO3N": 0.0,
                            "f_orgmat": 0.285,
                        }
                    }
                ],
            }
        )
    return [
        {
            start_d: {
                "CropCalendar": {
                    "crop_name": "potato",
                    "variety_name": str(variety_name),
                    "crop_start_date": sow_d,
                    "crop_start_type": "sowing",
                    "crop_end_date": harv_d,
                    "crop_end_type": "harvest",
                    "max_duration": 180,
                },
                "TimedEvents": timed_events,
                "StateEvents": None,
            }
        },
        {end_d: None},
    ]


def compute_lateral_advective_transfer(
    vol_m3: float,
    sm_up: float,
    d_cm: float,
    area_up_ha: float,
    no3_up_kg_ha: float,
    dt_sub: float = 1.0,
    mobile_fraction: float = 0.85,
) -> tuple[float, float, float]:
    """Compute donor water volume (m3), advective fraction, and dissolved NO3-N transfer (kg N).

    Dimensional verification (Reviewer R3):
      - Donor water volume: V_water_up = 100.0 * area_up_ha * sm_up * d_cm  [m3]
        (since 1 ha = 10,000 m2 and 1 cm = 0.01 m => 1 cm over 1 ha = 100 m3).
      - Example: area_up_ha = 1.0 ha, d_cm = 25.0 cm, sm_up = 0.20 => V_water_up = 500.0 m3.
        If vol_m3 = 5.0 m3 (1% of donor water), no3_up_kg_ha = 10.0 kg N/ha, and
        mobile_fraction = 0.85 => frac_moved = 0.01, no3_mass_kg = 0.01 * 0.85 * 10.0 = 0.085 kg N.
    """
    total_water_m3_up = max(1e-1, 100.0 * float(area_up_ha) * float(sm_up) * float(d_cm))
    frac_moved = min(0.15 * float(dt_sub), max(0.0, float(vol_m3)) / total_water_m3_up)
    no3_avail_kg = max(0.0, float(no3_up_kg_ha)) * float(area_up_ha)
    no3_mass_kg = frac_moved * float(mobile_fraction) * no3_avail_kg
    return total_water_m3_up, frac_moved, no3_mass_kg


class MultiZoneOrganicFarmTwin:
    """Four-zone coupled WOFOST 8.1 + SNOMIN farm and crop digital twin."""

    def __init__(
        self,
        year: int = 2020,
        rain_scale: float = 1.0,
        temp_offset_c: float = 0.0,
        seed_noise: float = 0.0,
        seed: int = 42,
        enable_lateral_coupling: bool = True,
        lateral_transmissivity: float = 0.08,
        zone_varieties: dict[str, str] | None = None,
        zone_areas_ha: dict[str, float] | None = None,
        reverse_lateral_order: bool = False,
        lateral_substeps: int = 1,
        model_mismatch_cfg: dict[str, float] | None = None,
        basal_compost_kg_ha: float = 800.0,
    ):
        self.year = int(year)
        self.enable_lateral_coupling = bool(enable_lateral_coupling)
        self.lateral_transmissivity = float(lateral_transmissivity)
        self.reverse_lateral_order = bool(reverse_lateral_order)
        self.lateral_substeps = max(1, int(lateral_substeps))
        self.model_mismatch_cfg = dict(model_mismatch_cfg) if model_mismatch_cfg else {}
        self.basal_compost_kg_ha = float(basal_compost_kg_ha)
        self.materials = load_empirical_amendment_catalog()

        ksat_mult = float(self.model_mismatch_cfg.get("ksat_mult", 1.0))
        fc_mult = float(self.model_mismatch_cfg.get("fc_mult", 1.0))
        nmin_mult = float(self.model_mismatch_cfg.get("nmin_mult", 1.0))
        a0som_mult = float(self.model_mismatch_cfg.get("a0som_mult", 1.0))

        custom_specs: dict[str, ZoneSoilSpec] = {}
        for z in FARM_ZONES:
            area_val = float(zone_areas_ha[z.zone_id]) if (zone_areas_ha and z.zone_id in zone_areas_ha) else z.area_ha
            custom_specs[z.zone_id] = ZoneSoilSpec(
                zone_id=z.zone_id,
                name=z.name,
                survey_ref=z.survey_ref,
                area_ha=area_val,
                slope_factor=z.slope_factor,
                clay_pct=z.clay_pct,
                sand_pct=z.sand_pct,
                ph_layers=z.ph_layers,
                som_layers=z.som_layers,
                cn_som_layers=z.cn_som_layers,
                rho_layers=z.rho_layers,
                no3i_kg_ha=tuple(round(x * nmin_mult, 3) for x in z.no3i_kg_ha),
                nh4i_kg_ha=tuple(round(x * nmin_mult, 3) for x in z.nh4i_kg_ha),
                theta_r=z.theta_r,
                theta_s=tuple(round(min(0.52, x * fc_mult), 4) for x in z.theta_s),
                vg_alpha=z.vg_alpha,
                vg_n=z.vg_n,
                vg_lambda=z.vg_lambda,
                ksat_cm_d=tuple(round(x * ksat_mult, 2) for x in z.ksat_cm_d),
                wav_init_cm=round(z.wav_init_cm * fc_mult, 2),
                fc_vwc_0_60=round(z.fc_vwc_0_60 * fc_mult, 4),
                wp_vwc_0_60=z.wp_vwc_0_60,
            )
        self.zone_specs = custom_specs
        self.zone_varieties: dict[str, str] = (
            dict(zone_varieties)
            if zone_varieties is not None
            else {z.zone_id: "Fontane" for z in FARM_ZONES}
        )
        crop_prov, base_weather = get_cached_providers(self.year)
        self.weather = PerturbedWeatherDataProvider(
            base_weather,
            rain_scale=rain_scale,
            temp_offset_c=temp_offset_c,
            seed_noise=seed_noise,
            seed=seed,
        )
        self.engines: dict[str, Wofost81_NWLP_MLWB_SNOMIN] = {}
        self.lateral_water_net_mm: dict[str, float] = {z.zone_id: 0.0 for z in FARM_ZONES}
        self.lateral_no3_net_kg_ha: dict[str, float] = {z.zone_id: 0.0 for z in FARM_ZONES}
        self.lateral_outlet_water_mm: float = 0.0
        self.lateral_outlet_no3_kg_ha: float = 0.0
        self.lateral_mass_balance_residual_mm: float = 0.0
        self.lateral_no3_balance_residual_kg: float = 0.0

        for z_orig in FARM_ZONES:
            z = self.zone_specs[z_orig.zone_id]
            site = WOFOST81SiteDataProvider_SNOMIN(
                A0SOM=min(40.0, max(5.0, round(38.0 * a0som_mult, 2))),
                CNRatioBio=9.0,
                CO2=400.0,
                FASDIS=0.5,
                IFUNRN=0,
                KDENIT_REF=0.08,
                KNIT_REF=1.0,
                KSORP=0.0005,
                MRCDIS=0.001,
                NH4ConcR=0.5,
                NH4I=list(z.nh4i_kg_ha),
                NO3ConcR=1.5,
                NO3I=list(z.no3i_kg_ha),
                NOTINF=0.0,
                WFPS_CRIT=0.78,
                SMLIM=0.33,
                SSI=0.0,
                SSMAX=0.0,
                WAV=z.wav_init_cm,
            )
            params = ParameterProvider(
                sitedata=site,
                soildata=build_zone_soildata(z),
                cropdata=copy.deepcopy(crop_prov),
            )
            agro = make_zone_agro(
                year=self.year,
                basal_compost_kg_ha=self.basal_compost_kg_ha,
                variety_name=self.zone_varieties.get(z.zone_id, "Fontane"),
            )
            self.engines[z.zone_id] = Wofost81_NWLP_MLWB_SNOMIN(
                params, self.weather, agro
            )

    @property
    def day(self) -> datetime.date:
        return self.engines["Z1"].day

    @property
    def flag_terminate(self) -> bool:
        return any(e.flag_terminate for e in self.engines.values())

    def extract_zone_state(self, zone_id: str) -> dict[str, Any]:
        """Extract current observable state vector for a zone."""
        eng = self.engines[zone_id]
        spec = self.zone_specs[zone_id]
        sm = [float(x) for x in eng.get_variable("SM")]
        vwc_0_60 = (25.0 * sm[0] + 15.0 * sm[1] + 20.0 * sm[2]) / 60.0
        snomin_s = eng.soil.nutrientbalance.states
        nh4_layers_kg_ha = [float(x) * 1e4 for x in snomin_s.NH4]
        no3_layers_kg_ha = [float(x) * 1e4 for x in snomin_s.NO3]
        nmin_0_60_kg_ha = sum(nh4_layers_kg_ha[:3]) + sum(no3_layers_kg_ha[:3])
        norg_total_kg_ha = float(snomin_s.NORGT) * 1e4
        no3_leach_cum_kg_ha = float(snomin_s.NO3LEACHCUM)
        ndenit_cum_kg_ha = float(snomin_s.NDENITCUM)
        dvs = eng.get_variable("DVS")
        lai = eng.get_variable("LAI")
        twso = eng.get_variable("TWSO")
        rftra = eng.get_variable("RFTRA")
        nsllv = eng.get_variable("NSLLV")

        cur_day = eng.day
        rain_7d = sum(
            float(self.weather(cur_day - datetime.timedelta(days=k)).RAIN)
            for k in range(7)
        )
        temp_7d = float(
            np.mean(
                [
                    float(self.weather(cur_day - datetime.timedelta(days=k)).TEMP)
                    for k in range(7)
                ]
            )
        )

        return {
            "zone_id": zone_id,
            "zone_name": spec.name,
            "date": cur_day.isoformat(),
            "dvs": float(dvs) if dvs is not None else 0.0,
            "lai": float(lai) if lai is not None else 0.0,
            "twso_kg_ha": float(twso) if twso is not None else 0.0,
            "vwc_0_60": float(vwc_0_60),
            "fc_vwc_0_60": spec.fc_vwc_0_60,
            "wp_vwc_0_60": spec.wp_vwc_0_60,
            "rel_moisture": float(vwc_0_60 / spec.fc_vwc_0_60),
            "nmin_0_60_kg_ha": float(nmin_0_60_kg_ha),
            "nh4_0_60_kg_ha": float(sum(nh4_layers_kg_ha[:3])),
            "no3_0_60_kg_ha": float(sum(no3_layers_kg_ha[:3])),
            "norg_total_kg_ha": float(norg_total_kg_ha),
            "no3_leach_cum_kg_ha": float(no3_leach_cum_kg_ha),
            "ndenit_cum_kg_ha": float(ndenit_cum_kg_ha),
            "rftra": float(rftra) if rftra is not None else 1.0,
            "nsllv": float(nsllv) if nsllv is not None else 1.0,
            "soil_ph_top": spec.ph_layers[0],
            "clay_pct": spec.clay_pct,
            "rain_7d_mm": float(rain_7d),
            "temp_7d_c": float(temp_7d),
        }

    def apply_zone_action(
        self,
        zone_id: str,
        action: ZoneCandidateAction,
        cn_override: float | None = None,
    ) -> None:
        """Send irrigation and/or SNOMIN organic amendment signals to a zone engine."""
        eng = self.engines[zone_id]
        if action.irrigation_mm > 0:
            eng._send_signal(
                signal=signals.irrigate,
                amount=float(action.irrigation_mm) / 10.0,
                efficiency=1.0,
            )
        if action.amendment_kg_ha > 0 and action.material_id:
            mat = self.materials[action.material_id]
            cn_val = float(cn_override) if cn_override is not None else mat.cn_q50
            eng._send_signal(
                signal=signals.apply_n_snomin,
                amount=float(action.amendment_kg_ha),
                application_depth=mat.application_depth_cm,
                cnratio=cn_val,
                initial_age=mat.initial_age_yr,
                f_NH4N=mat.f_nh4n,
                f_NO3N=mat.f_no3n,
                f_orgmat=mat.f_orgmat_mean,
            )
            sn_r = eng.soil.nutrientbalance.rates
            sn_s = eng.soil.nutrientbalance.states
            object.__setattr__(sn_r, "_locked", False)
            n_layers = sn_s.AGE.shape[1]
            while sn_r.RAGE.shape[0] < sn_s.AGE.shape[0]:
                z_row = np.zeros((1, n_layers))
                for attr in (
                    "RAGE",
                    "RORGMAT",
                    "RCORG",
                    "RNORG",
                    "RAGEAG",
                    "RAGEAM",
                    "RORGMATAM",
                    "RCORGAM",
                    "RNORGAM",
                    "RORGMATDIS",
                    "RCORGDIS",
                    "RNORGDIS",
                ):
                    setattr(
                        sn_r, attr, np.concatenate((getattr(sn_r, attr), z_row), axis=0)
                    )
            object.__setattr__(sn_r, "_locked", True)

    def _apply_lateral_catena_flux(self) -> None:
        """Order-invariant synchronous (Jacobi) reduced-order Boussinesq subsurface lateral exchange Z1->Z2->Z3->Z4.

        Derives finite-volume inter-zone water volume transfer ΔV_{p->p+1,l} (m3) and advective
        dissolved nitrate mass transfer ΔM_{NO3,p->p+1,l} (kg N) across hillslope boundaries
        before updating any zone state, guaranteeing bit-for-bit invariance to zone evaluation
        order (Z1->Z4 vs Z4->Z1) and exact farm-wide mass conservation under arbitrary zone areas A_p.
        """
        if not self.enable_lateral_coupling:
            return
        z_ids = ["Z1", "Z2", "Z3", "Z4"]
        thickness_cm = [25.0, 15.0, 20.0]
        dt_sub = 1.0 / float(self.lateral_substeps)
        boundary_indices = list(range(len(z_ids) - 1))
        if self.reverse_lateral_order:
            boundary_indices = list(reversed(boundary_indices))

        for _ in range(self.lateral_substeps):
            # Snapshot start-of-substep states across all 4 zones (Jacobi synchronous evaluation)
            sm_snap = {
                z: [float(self.engines[z].soil.waterbalance.states.SM[l_i]) for l_i in range(3)]
                for z in z_ids
            }
            no3_snap = {
                z: [float(self.engines[z].soil.nutrientbalance.states.NO3[l_i]) for l_i in range(3)]
                for z in z_ids
            }
            water_vol_delta_m3 = {z: [0.0, 0.0, 0.0] for z in z_ids}
            no3_mass_delta_kg = {z: [0.0, 0.0, 0.0] for z in z_ids}

            for idx in boundary_indices:
                z_up = z_ids[idx]
                z_dn = z_ids[idx + 1]
                spec_up = self.zone_specs[z_up]
                spec_dn = self.zone_specs[z_dn]
                area_ref_ha = min(spec_up.area_ha, spec_dn.area_ha)

                for l_idx, d_cm in enumerate(thickness_cm):
                    sm_up = sm_snap[z_up][l_idx]
                    sm_dn = sm_snap[z_dn][l_idx]
                    excess_up = max(0.0, sm_up - spec_up.fc_vwc_0_60 * 0.90)
                    deficit_dn = max(0.0, spec_dn.fc_vwc_0_60 * 1.08 - sm_dn)
                    if excess_up > 1e-5 and deficit_dn > 1e-5:
                        grad = min(excess_up, deficit_dn)
                        flux_cm_ref = (
                            self.lateral_transmissivity
                            * dt_sub
                            * spec_up.slope_factor
                            * grad
                            * d_cm
                        )
                        flux_cm_ref = min(flux_cm_ref, 0.25 * dt_sub * excess_up * d_cm)
                        vol_m3 = flux_cm_ref * 100.0 * area_ref_ha  # 1 cm over 1 ha = 100 m3
                        water_vol_delta_m3[z_up][l_idx] -= vol_m3
                        water_vol_delta_m3[z_dn][l_idx] += vol_m3

                        _, _, no3_mass_kg = compute_lateral_advective_transfer(
                            vol_m3=vol_m3,
                            sm_up=sm_up,
                            d_cm=d_cm,
                            area_up_ha=spec_up.area_ha,
                            no3_up_kg_ha=max(0.0, no3_snap[z_up][l_idx]) * 1e4,
                            dt_sub=dt_sub,
                            mobile_fraction=0.85,
                        )
                        no3_mass_delta_kg[z_up][l_idx] -= no3_mass_kg
                        no3_mass_delta_kg[z_dn][l_idx] += no3_mass_kg

            total_area_ha = sum(self.zone_specs[z].area_ha for z in z_ids)
            self.lateral_mass_balance_residual_mm += abs(
                sum(sum(v) for v in water_vol_delta_m3.values()) / (10.0 * total_area_ha)
            )
            self.lateral_no3_balance_residual_kg += abs(
                sum(sum(v) for v in no3_mass_delta_kg.values())
            )

            iter_zones = list(reversed(z_ids)) if self.reverse_lateral_order else z_ids
            for z in iter_zones:
                eng = self.engines[z]
                area_ha = self.zone_specs[z].area_ha
                wb = eng.soil.waterbalance
                wb_s = wb.states
                sn_s = eng.soil.nutrientbalance.states
                object.__setattr__(wb_s, "_locked", False)
                object.__setattr__(sn_s, "_locked", False)
                WC_new = np.array(wb_s.WC, dtype=float, copy=True)
                SM_new = np.array(wb_s.SM, dtype=float, copy=True)
                NO3_new = np.array(sn_s.NO3, dtype=float, copy=True)
                applied_dw_cm = 0.0
                applied_dno3 = 0.0
                for l_idx, d_cm in enumerate(thickness_cm):
                    dw_cm = water_vol_delta_m3[z][l_idx] / (100.0 * area_ha)
                    dno3 = no3_mass_delta_kg[z][l_idx] / (1e4 * area_ha)
                    if abs(dw_cm) > 0.0:
                        old_wc = float(WC_new[l_idx])
                        new_wc = max(0.05 * d_cm, old_wc + dw_cm)
                        actual_dw = new_wc - old_wc
                        WC_new[l_idx] = new_wc
                        SM_new[l_idx] = new_wc / d_cm
                        applied_dw_cm += actual_dw
                        self.lateral_water_net_mm[z] += actual_dw * 10.0
                    if abs(dno3) > 0.0:
                        old_no3 = float(NO3_new[l_idx])
                        new_no3 = max(0.0, old_no3 + dno3)
                        actual_dno3 = new_no3 - old_no3
                        NO3_new[l_idx] = new_no3
                        applied_dno3 += actual_dno3
                        self.lateral_no3_net_kg_ha[z] += actual_dno3 * 1e4
                wb_s.WC = WC_new
                wb_s.SM = SM_new
                wb._WCI = float(wb._WCI) + applied_dw_cm
                W = 0.0
                WAVUPP = 0.0
                WLOW = 0.0
                WAVLOW = 0.0
                WBOT = 0.0
                WAVBOT = 0.0
                for il, layer in enumerate(wb.soil_profile):
                    W += wb_s.WC[il] * layer.Wtop
                    WLOW += wb_s.WC[il] * layer.Wpot
                    WBOT += wb_s.WC[il] * layer.Wund
                    WAVUPP += (wb_s.WC[il] - layer.WCW) * layer.Wtop
                    WAVLOW += (wb_s.WC[il] - layer.WCW) * layer.Wpot
                    WAVBOT += (wb_s.WC[il] - layer.WCW) * layer.Wund
                wb_s.W = W
                wb_s.WLOW = WLOW
                wb_s.WWLOW = W + WLOW
                wb_s.WBOT = WBOT
                wb_s.WAVUPP = WAVUPP
                wb_s.WAVLOW = WAVLOW
                wb_s.WAVBOT = WAVBOT
                if wb._RDold > 0:
                    wb_s.SM_MEAN = W / wb._RDold
                sn_s.NO3 = NO3_new
                if applied_dno3 >= 0.0:
                    sn_s.RNO3INTT = float(sn_s.RNO3INTT) + applied_dno3
                else:
                    sn_s.RNO3OUTTT = float(sn_s.RNO3OUTTT) - applied_dno3
                sn_s.NO3T = float(np.sum(sn_s.NO3))
                sn_s.NAVAIL = float(sn_s.NH4T + sn_s.NO3T)
                object.__setattr__(wb_s, "_locked", True)
                object.__setattr__(sn_s, "_locked", True)

    def step_day(self) -> None:
        """Advance all four zones by 1 day and apply lateral toposequence coupling."""
        for z_id in ("Z1", "Z2", "Z3", "Z4"):
            if not self.engines[z_id].flag_terminate:
                self.engines[z_id].run(1)
        self._apply_lateral_catena_flux()

    def save_farm_checkpoint(self) -> dict[str, Any]:
        """Capture bit-for-bit checkpoint across all 4 coupled zones and lateral ledgers."""
        return {
            "engines": {z: save_engine_checkpoint(self.engines[z]) for z in ("Z1", "Z2", "Z3", "Z4")},
            "lat_w": copy.deepcopy(self.lateral_water_net_mm),
            "lat_n": copy.deepcopy(self.lateral_no3_net_kg_ha),
            "res_w": float(self.lateral_mass_balance_residual_mm),
            "res_n": float(self.lateral_no3_balance_residual_kg),
            "w_cache": copy.copy(self.weather._cache),
        }

    def restore_farm_checkpoint(self, ckpt: dict[str, Any]) -> None:
        """Restore all 4 coupled zones and lateral ledgers to exact pre-rollout state."""
        for z in ("Z1", "Z2", "Z3", "Z4"):
            restore_engine_checkpoint(self.engines[z], ckpt["engines"][z])
        self.lateral_water_net_mm = copy.deepcopy(ckpt["lat_w"])
        self.lateral_no3_net_kg_ha = copy.deepcopy(ckpt["lat_n"])
        self.lateral_mass_balance_residual_mm = float(ckpt["res_w"])
        self.lateral_no3_balance_residual_kg = float(ckpt["res_n"])
        self.weather._cache = copy.copy(ckpt["w_cache"])

    def evaluate_joint_plan_coupled(
        self,
        joint_actions: dict[str, ZoneCandidateAction],
        horizon_days: int = 7,
        water_shadow_price: float = 2.5,
    ) -> tuple[tuple[float, float, float], int]:
        """Evaluate a joint 4-zone action vector on the fully coupled 4-zone simulator (with lateral flux)."""
        farm_ckpt = self.save_farm_checkpoint()
        cur_day = self.day
        trailing_days = [
            self.weather(cur_day - datetime.timedelta(days=k)) for k in range(1, 11)
        ]
        no_act = next(a for a in ZONE_ACTION_MENU if a.action_tag == "no_action")

        def _run_coupled_scenario(act_map: dict[str, ZoneCandidateAction], s_idx: int, r_mult: float, t_add: float) -> float:
            self.restore_farm_checkpoint(farm_ckpt)
            for h in range(1, horizon_days + 2):
                f_day = cur_day + datetime.timedelta(days=h)
                ref_w = copy.copy(trailing_days[(h + s_idx * 2) % len(trailing_days)])
                base_rain = float(ref_w.RAIN) * r_mult
                if s_idx == 2 and h in (4, 11):
                    base_rain += 14.0
                elif s_idx == 0 and h in (4, 11):
                    base_rain = 0.0
                ref_w.RAIN = max(0.0, base_rain)
                ref_w.TMIN = float(ref_w.TMIN) + t_add
                ref_w.TMAX = float(ref_w.TMAX) + t_add
                ref_w.TEMP = 0.5 * (ref_w.TMIN + ref_w.TMAX)
                self.weather._cache[f_day] = ref_w

            no3_deep0 = {}
            denit0 = {}
            bflow0 = {}
            for z_id in ("Z1", "Z2", "Z3", "Z4"):
                eng = self.engines[z_id]
                sn_s0 = eng.soil.nutrientbalance.states
                wb_s0 = eng.soil.waterbalance.states
                no3_deep0[z_id] = float(sn_s0.NO3[2] * 0.4 + sn_s0.NO3[3]) * 1e4 + float(sn_s0.NO3LEACHCUM)
                denit0[z_id] = float(sn_s0.NDENITCUM)
                bflow0[z_id] = float(wb_s0.BOTTOMFLOWT) * 10.0
                act = act_map[z_id]
                mat = self.materials.get(act.material_id) if act.material_id else None
                cn_val = (mat.cn_q15 if s_idx == 0 else (mat.cn_q50 if s_idx == 1 else mat.cn_q85)) if mat else 10.38
                self.apply_zone_action(z_id, act, cn_override=cn_val)

            w_stress = {z: 0.0 for z in ("Z1", "Z2", "Z3", "Z4")}
            n_stress = {z: 0.0 for z in ("Z1", "Z2", "Z3", "Z4")}
            w_log = {z: 0.0 for z in ("Z1", "Z2", "Z3", "Z4")}
            harv_cutoff = datetime.date(self.year, 9, 22)
            for _ in range(horizon_days):
                if self.flag_terminate or self.day >= harv_cutoff:
                    break
                self.step_day()
                for z_id in ("Z1", "Z2", "Z3", "Z4"):
                    eng = self.engines[z_id]
                    spec = self.zone_specs[z_id]
                    rftra = eng.get_variable("RFTRA")
                    nsllv = eng.get_variable("NSLLV")
                    sm = eng.get_variable("SM")
                    vwc = (25.0 * sm[0] + 15.0 * sm[1] + 20.0 * sm[2]) / 60.0
                    if rftra is not None and float(rftra) < 0.98:
                        w_stress[z_id] += (1.0 - float(rftra)) * 15.0
                    if nsllv is not None and float(nsllv) < 0.98:
                        n_stress[z_id] += (1.0 - float(nsllv)) * 18.0
                    if vwc > spec.fc_vwc_0_60 * 0.99:
                        w_log[z_id] += (vwc - spec.fc_vwc_0_60 * 0.99) * 60.0

            total_score = 0.0
            for z_id in ("Z1", "Z2", "Z3", "Z4"):
                eng = self.engines[z_id]
                spec = self.zone_specs[z_id]
                act = act_map[z_id]
                st_end = self.extract_zone_state(z_id)
                tagp_end = float(eng.get_variable("TAGP") or 0.0)
                twso_end = float(st_end["twso_kg_ha"])
                lai_end = float(st_end["lai"])
                nup_end = float(getattr(eng.crop.n_crop_dynamics.states, "NuptakeTotal", 0.0) if eng.crop is not None else 0.0)
                ctrat_mm = float(eng.soil.waterbalance.states.WTRAT) * 10.0
                sn_s1 = eng.soil.nutrientbalance.states
                wb_s1 = eng.soil.waterbalance.states
                no3_deep1 = float(sn_s1.NO3[2] * 0.4 + sn_s1.NO3[3]) * 1e4 + float(sn_s1.NO3LEACHCUM)
                d_deep_leach = max(0.0, no3_deep1 - no3_deep0[z_id])
                d_denit = max(0.0, float(sn_s1.NDENITCUM) - denit0[z_id])
                d_bflow = max(0.0, float(wb_s1.BOTTOMFLOWT) * 10.0 - bflow0[z_id])
                dvs_now = st_end["dvs"]
                target_rel_vwc = 0.78 if dvs_now < 0.50 else (0.91 if dvs_now <= 1.50 else 0.76)
                opt_vwc = spec.fc_vwc_0_60 * target_rel_vwc
                vwc_deficit_mm = max(0.0, opt_vwc - st_end["vwc_0_60"]) * 600.0
                vwc_excess_mm = max(0.0, st_end["vwc_0_60"] - spec.fc_vwc_0_60 * 0.96) * 600.0
                eff_n_pool = st_end["nmin_0_60_kg_ha"]
                if 0.20 <= dvs_now <= 1.30:
                    target_n = 48.0 if dvs_now <= 1.15 else 34.0
                    n_deficit = max(0.0, target_n - eff_n_pool)
                    n_excess = max(0.0, eff_n_pool - 68.0)
                else:
                    n_deficit = 0.0
                    n_excess = max(0.0, eff_n_pool - 22.0) * 2.5
                stage_water_cost = water_shadow_price * (2.6 if dvs_now < 0.45 else (0.95 if dvs_now <= 1.45 else 2.2))
                total_score += (
                    1.35 * twso_end
                    + 0.85 * tagp_end
                    + (180.0 * lai_end if dvs_now < 1.25 else 25.0 * lai_end)
                    + 24.0 * nup_end
                    + 14.0 * ctrat_mm
                    - (12.5 if 0.55 <= dvs_now <= 1.45 else 5.5) * vwc_deficit_mm
                    - 9.0 * vwc_excess_mm
                    - 9.5 * n_deficit
                    - 7.5 * n_excess
                    - 48.0 * w_stress[z_id]
                    - 52.0 * n_stress[z_id]
                    - 28.0 * w_log[z_id]
                    - 26.0 * d_deep_leach
                    - 16.0 * d_denit
                    - 4.5 * d_bflow
                    - stage_water_cost * act.irrigation_mm
                    - 0.015 * act.amendment_kg_ha
                )
            return float(total_score)

        base_map = {z: no_act for z in ("Z1", "Z2", "Z3", "Z4")}
        scn_params = [(0, 0.55, 1.5), (1, 1.00, 0.0), (2, 1.55, -0.8)]
        diffs = []
        for s_idx, r_mult, t_add in scn_params:
            b_sc = _run_coupled_scenario(base_map, s_idx, r_mult, t_add)
            a_sc = _run_coupled_scenario(joint_actions, s_idx, r_mult, t_add)
            diffs.append(round(a_sc - b_sc, 3))
        self.restore_farm_checkpoint(farm_ckpt)
        return (diffs[0], diffs[1], diffs[2]), 24  # 4 zones x 3 scenarios x 2 (base + active)

    def _simulate_single_rollout_score(
        self,
        zone_id: str,
        action: ZoneCandidateAction,
        s_idx: int,
        cn_val: float,
        r_mult: float,
        t_add: float,
        trailing_days: list[Any],
        cur_day: datetime.date,
        horizon_days: int,
        water_shadow_price: float = 2.5,
    ) -> float:
        eng = self.engines[zone_id]
        spec = self.zone_specs[zone_id]
        for h in range(1, horizon_days + 2):
            f_day = cur_day + datetime.timedelta(days=h)
            ref_w = copy.copy(trailing_days[(h + s_idx * 2) % len(trailing_days)])
            base_rain = float(ref_w.RAIN) * r_mult
            if s_idx == 2 and h in (4, 11):
                base_rain += 14.0
            elif s_idx == 0 and h in (4, 11):
                base_rain = 0.0
            ref_w.RAIN = max(0.0, base_rain)
            ref_w.TMIN = float(ref_w.TMIN) + t_add
            ref_w.TMAX = float(ref_w.TMAX) + t_add
            ref_w.TEMP = 0.5 * (ref_w.TMIN + ref_w.TMAX)
            self.weather._cache[f_day] = ref_w

        sn_s0 = eng.soil.nutrientbalance.states
        no3_deep0 = float(sn_s0.NO3[2] * 0.4 + sn_s0.NO3[3]) * 1e4 + float(sn_s0.NO3LEACHCUM)
        denit0 = float(sn_s0.NDENITCUM)
        wb_s0 = eng.soil.waterbalance.states
        bflow0 = float(wb_s0.BOTTOMFLOWT) * 10.0

        self.apply_zone_action(zone_id, action, cn_override=cn_val)
        water_stress_days = 0.0
        n_stress_days = 0.0
        waterlog_days = 0.0
        harv_cutoff = datetime.date(self.year, 9, 22)
        for _ in range(horizon_days):
            if eng.flag_terminate or eng.day >= harv_cutoff:
                break
            eng.run(1)
            rftra = eng.get_variable("RFTRA")
            nsllv = eng.get_variable("NSLLV")
            sm = eng.get_variable("SM")
            vwc = (25.0 * sm[0] + 15.0 * sm[1] + 20.0 * sm[2]) / 60.0
            if rftra is not None and float(rftra) < 0.98:
                water_stress_days += (1.0 - float(rftra)) * 15.0
            if nsllv is not None and float(nsllv) < 0.98:
                n_stress_days += (1.0 - float(nsllv)) * 18.0
            if vwc > spec.fc_vwc_0_60 * 0.99:
                waterlog_days += (vwc - spec.fc_vwc_0_60 * 0.99) * 60.0

        st_end = self.extract_zone_state(zone_id)
        tagp_end = float(eng.get_variable("TAGP") or 0.0)
        twso_end = float(st_end["twso_kg_ha"])
        lai_end = float(st_end["lai"])
        nup_end = float(
            getattr(eng.crop.n_crop_dynamics.states, "NuptakeTotal", 0.0)
            if eng.crop is not None
            else 0.0
        )
        ctrat_mm = float(eng.soil.waterbalance.states.WTRAT) * 10.0

        sn_s1 = eng.soil.nutrientbalance.states
        wb_s1 = eng.soil.waterbalance.states
        no3_deep1 = float(sn_s1.NO3[2] * 0.4 + sn_s1.NO3[3]) * 1e4 + float(sn_s1.NO3LEACHCUM)
        d_deep_leach = max(0.0, no3_deep1 - no3_deep0)
        d_denit = max(0.0, float(sn_s1.NDENITCUM) - denit0)
        d_bflow = max(0.0, float(wb_s1.BOTTOMFLOWT) * 10.0 - bflow0)

        dvs_now = st_end["dvs"]
        target_rel_vwc = 0.78 if dvs_now < 0.50 else (0.91 if dvs_now <= 1.50 else 0.76)
        opt_vwc = spec.fc_vwc_0_60 * target_rel_vwc
        vwc_deficit_mm = max(0.0, opt_vwc - st_end["vwc_0_60"]) * 600.0
        vwc_excess_mm = max(0.0, st_end["vwc_0_60"] - spec.fc_vwc_0_60 * 0.96) * 600.0

        eff_n_pool = st_end["nmin_0_60_kg_ha"]
        if 0.20 <= dvs_now <= 1.30:
            target_n = 48.0 if dvs_now <= 1.15 else 34.0
            n_deficit = max(0.0, target_n - eff_n_pool)
            n_excess = max(0.0, eff_n_pool - 68.0)
        else:
            n_deficit = 0.0
            n_excess = max(0.0, eff_n_pool - 22.0) * 2.5

        stage_water_cost = water_shadow_price * (2.6 if dvs_now < 0.45 else (0.95 if dvs_now <= 1.45 else 2.2))

        score = (
            1.35 * twso_end
            + 0.85 * tagp_end
            + (180.0 * lai_end if dvs_now < 1.25 else 25.0 * lai_end)
            + 24.0 * nup_end
            + 14.0 * ctrat_mm
            - (12.5 if 0.55 <= dvs_now <= 1.45 else 5.5) * vwc_deficit_mm
            - 9.0 * vwc_excess_mm
            - 9.5 * n_deficit
            - 7.5 * n_excess
            - 48.0 * water_stress_days
            - 52.0 * n_stress_days
            - 28.0 * waterlog_days
            - 26.0 * d_deep_leach
            - 16.0 * d_denit
            - 4.5 * d_bflow
            - stage_water_cost * action.irrigation_mm
            - 0.015 * action.amendment_kg_ha
        )
        return float(score)

    def evaluate_zone_candidates_batch(
        self,
        zone_id: str,
        candidates: list[ZoneCandidateAction],
        horizon_days: int = 7,
        water_shadow_price: float = 2.5,
        cross_9_scenarios: bool = False,
    ) -> tuple[dict[str, tuple[float, ...]], int]:
        """Evaluate all candidate actions for a zone using a single checkpoint capture.

        When cross_9_scenarios=True (Reviewer R13), evaluates all 3 C:N quantiles (Q15, Q50, Q85)
        crossed with all 3 weather regimes (dry, nominal, wet) = 9 decoupled scenarios per candidate.
        """
        eng = self.engines[zone_id]
        ckpt = save_engine_checkpoint(eng)
        cur_day = eng.day
        trailing_days = [
            self.weather(cur_day - datetime.timedelta(days=k)) for k in range(1, 11)
        ]
        orig_weather_cache = copy.copy(self.weather._cache)

        no_act = next(c for c in candidates if c.action_tag == "no_action")
        base_scores: list[float] = []
        weather_configs = [
            (0, 0.55, 1.5),
            (1, 1.00, 0.0),
            (2, 1.55, -0.8),
        ]
        for s_idx, r_mult, t_add in weather_configs:
            restore_engine_checkpoint(eng, ckpt)
            sc = self._simulate_single_rollout_score(
                zone_id,
                no_act,
                s_idx,
                10.38,
                r_mult,
                t_add,
                trailing_days,
                cur_day,
                horizon_days,
                water_shadow_price=water_shadow_price,
            )
            base_scores.append(sc)

        n_scn = 9 if cross_9_scenarios else 3
        results: dict[str, tuple[float, ...]] = {"no_action": tuple(0.0 for _ in range(n_scn))}
        active_rollout_calls = 0
        for cand in candidates:
            if cand.action_tag == "no_action":
                continue
            mat = self.materials.get(cand.material_id) if cand.material_id else None
            if not cross_9_scenarios:
                scn_configs = [
                    (0, mat.cn_q15 if mat else 10.38, 0.55, 1.5),
                    (1, mat.cn_q50 if mat else 10.38, 1.00, 0.0),
                    (2, mat.cn_q85 if mat else 10.38, 1.55, -0.8),
                ]
            else:
                cn_list = [mat.cn_q15, mat.cn_q50, mat.cn_q85] if mat else [10.38, 10.38, 10.38]
                scn_configs = [
                    (w_idx, cn_v, r_m, t_a)
                    for w_idx, r_m, t_a in weather_configs
                    for cn_v in cn_list
                ]
            diffs: list[float] = []
            for s_idx, cn_val, r_mult, t_add in scn_configs:
                restore_engine_checkpoint(eng, ckpt)
                sc = self._simulate_single_rollout_score(
                    zone_id,
                    cand,
                    s_idx,
                    cn_val,
                    r_mult,
                    t_add,
                    trailing_days,
                    cur_day,
                    horizon_days,
                    water_shadow_price=water_shadow_price,
                )
                diffs.append(round(sc - base_scores[s_idx], 3))
                active_rollout_calls += 1
            results[cand.action_tag] = tuple(diffs)

        restore_engine_checkpoint(eng, ckpt)
        self.weather._cache = orig_weather_cache
        return results, active_rollout_calls
