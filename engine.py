"""
Buckley-Leverett Fractional Flow & Frontal Advance Calculation Engine.

Implements Corey relative permeability, fractional flow, Welge tangent
construction, frontal advance, and recovery factor computations.
"""

import numpy as np
from scipy.optimize import minimize_scalar
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class BLParams:
    """Input parameters for Buckley-Leverett analysis."""
    Swc: float = 0.20
    Sor: float = 0.25
    krw_end: float = 0.40
    kro_end: float = 0.90
    nw: float = 2.0
    no: float = 3.0
    mu_w: float = 1.0
    mu_o: float = 5.0
    phi: float = 0.20
    area: float = 1000.0
    length: float = 500.0
    qt: float = 200.0
    Swi: float = 0.20
    time: float = 100.0
    include_gravity: bool = False
    delta_rho: float = 0.0
    dip_angle: float = 0.0
    perm: float = 100.0


@dataclass
class BLResults:
    """Output results from Buckley-Leverett analysis."""
    Sw: np.ndarray = field(default_factory=lambda: np.array([]))
    krw: np.ndarray = field(default_factory=lambda: np.array([]))
    kro: np.ndarray = field(default_factory=lambda: np.array([]))
    fw: np.ndarray = field(default_factory=lambda: np.array([]))
    dfw: np.ndarray = field(default_factory=lambda: np.array([]))
    Swf: float = 0.0
    fw_Swf: float = 0.0
    Sw_avg: float = 0.0
    dfw_Swf: float = 0.0
    tBT: float = 0.0
    xf: float = 0.0
    vf: float = 0.0
    RF_BT: float = 0.0
    RF_1PVI: float = 0.0
    fw_BT: float = 0.0
    crossover_Sw: float = 0.0
    tangent_Sw_range: np.ndarray = field(default_factory=lambda: np.array([]))
    tangent_fw_range: np.ndarray = field(default_factory=lambda: np.array([]))
    profile_x: np.ndarray = field(default_factory=lambda: np.array([]))
    profile_Sw: np.ndarray = field(default_factory=lambda: np.array([]))
    recovery_PVI: np.ndarray = field(default_factory=lambda: np.array([]))
    recovery_RF: np.ndarray = field(default_factory=lambda: np.array([]))
    PVI_BT: float = 0.0
    PVI_current: float = 0.0
    RF_current: float = 0.0
    warnings: list = field(default_factory=list)
    valid: bool = True
    error: str = ""


class BLEngine:
    """Buckley-Leverett calculation engine."""

    N_POINTS = 500

    def compute(self, params: BLParams) -> BLResults:
        results = BLResults()
        results.warnings = []

        # Validate inputs
        if params.Swc + params.Sor >= 1.0:
            results.valid = False
            results.error = "Swc + Sor must be < 1.0"
            return results

        Swi = params.Swi
        if Swi < params.Swc:
            Swi = params.Swc
            results.warnings.append(f"Swi clamped to Swc ({params.Swc:.2f})")

        Swc = params.Swc
        Sor = params.Sor
        Sw_min = Swc
        Sw_max = 1.0 - Sor

        Sw = np.linspace(Sw_min, Sw_max, self.N_POINTS)
        results.Sw = Sw

        # 1. Relative permeability (Corey)
        Sn = (Sw - Swc) / (1.0 - Swc - Sor)
        Sn = np.clip(Sn, 0.0, 1.0)
        krw = params.krw_end * Sn ** params.nw
        kro = params.kro_end * (1.0 - Sn) ** params.no
        results.krw = krw
        results.kro = kro

        # Crossover point
        diff_kr = krw - kro
        sign_changes = np.where(np.diff(np.sign(diff_kr)))[0]
        if len(sign_changes) > 0:
            idx = sign_changes[0]
            frac = abs(diff_kr[idx]) / (abs(diff_kr[idx]) + abs(diff_kr[idx + 1]))
            results.crossover_Sw = Sw[idx] + frac * (Sw[idx + 1] - Sw[idx])
        else:
            results.crossover_Sw = (Sw_min + Sw_max) / 2.0

        # 2. Fractional flow
        with np.errstate(divide='ignore', invalid='ignore'):
            ratio = np.where(kro > 1e-15, krw / kro, 1e10)

        mobility_ratio = ratio * (params.mu_o / params.mu_w)

        if params.include_gravity:
            g = 32.174  # ft/s^2
            alpha_rad = np.radians(params.dip_angle)
            k_ft2 = params.perm * 1.0133e-14 / (0.3048**2)
            gravity_term = (kro * k_ft2 * params.delta_rho * 62.428 *
                            g * np.sin(alpha_rad) * params.area) / (params.mu_o * params.qt)
            fw = (1.0 + gravity_term) / (1.0 + mobility_ratio)
        else:
            safe_ratio = np.where(mobility_ratio > 1e-15, mobility_ratio, 1e-15)
            fw = 1.0 / (1.0 + 1.0 / safe_ratio)
            fw = np.where(mobility_ratio > 1e10, 1.0, fw)

        fw = np.clip(fw, 0.0, 1.0)
        results.fw = fw

        # 3. Derivative dfw/dSw (central differences)
        dfw = np.gradient(fw, Sw)
        results.dfw = dfw

        # 4. Welge tangent construction
        Swi_idx = np.searchsorted(Sw, Swi)
        Swi_idx = min(Swi_idx, len(Sw) - 2)
        fwi = np.interp(Swi, Sw, fw)

        try:
            Swf, dfw_Swf = self._welge_tangent(Sw, fw, dfw, Swi, fwi)
        except Exception:
            Swf = Sw[len(Sw) // 2]
            dfw_Swf = np.interp(Swf, Sw, dfw)
            results.warnings.append("Welge tangent approximated")

        results.Swf = Swf
        results.fw_Swf = np.interp(Swf, Sw, fw)
        results.dfw_Swf = dfw_Swf

        # Tangent slope
        tangent_slope = dfw_Swf

        # Average water saturation at breakthrough
        if tangent_slope > 1e-10:
            Sw_avg = Swi + (1.0 - fwi) / tangent_slope
        else:
            Sw_avg = Sw_max
        Sw_avg = min(Sw_avg, Sw_max)
        results.Sw_avg = Sw_avg

        # Tangent line for plotting
        tangent_Sw = np.array([Swi, Sw_avg])
        tangent_fw = fwi + tangent_slope * (tangent_Sw - Swi)
        tangent_fw = np.clip(tangent_fw, 0.0, 1.0)
        results.tangent_Sw_range = tangent_Sw
        results.tangent_fw_range = tangent_fw

        # fw at breakthrough
        results.fw_BT = results.fw_Swf

        # 5. Frontal advance
        PV = params.area * params.phi * params.length
        qt_per_day = params.qt * 5.615  # RB/day to ft³/day

        # Front velocity
        if params.area * params.phi > 0:
            results.vf = (qt_per_day * dfw_Swf) / (params.area * params.phi)
        else:
            results.vf = 0.0

        # Front position at current time
        results.xf = results.vf * params.time

        # 6. Breakthrough time
        if results.vf > 1e-10:
            results.tBT = params.length / results.vf
        else:
            results.tBT = float('inf')

        # PVI at breakthrough
        if dfw_Swf > 1e-10:
            results.PVI_BT = 1.0 / dfw_Swf
        else:
            results.PVI_BT = float('inf')

        # Current PVI
        PV_rb = PV / 5.615  # ft³ to RB
        if PV_rb > 0:
            results.PVI_current = params.qt * params.time / PV_rb
        else:
            results.PVI_current = 0.0

        # 7. Saturation profile at current time
        results.profile_x, results.profile_Sw = self._saturation_profile(
            Sw, fw, dfw, Swi, Swf, dfw_Swf, params, Sw_max
        )

        # 8. Recovery factor vs PVI
        results.recovery_PVI, results.recovery_RF = self._recovery_curve(
            Sw, fw, dfw, Swi, Swf, dfw_Swf, Sw_avg, fwi, Sw_max, results.PVI_BT
        )

        # RF at breakthrough
        if 1.0 - Swi > 1e-10:
            results.RF_BT = (Sw_avg - Swi) / (1.0 - Swi) * 100.0
        else:
            results.RF_BT = 0.0

        # RF at 1.0 PVI
        if len(results.recovery_PVI) > 0:
            results.RF_1PVI = float(np.interp(1.0, results.recovery_PVI, results.recovery_RF))
        else:
            results.RF_1PVI = 0.0

        # RF at current time
        if len(results.recovery_PVI) > 0:
            results.RF_current = float(np.interp(
                results.PVI_current, results.recovery_PVI, results.recovery_RF
            ))
        else:
            results.RF_current = 0.0

        results.valid = True
        return results

    def _welge_tangent(self, Sw, fw, dfw, Swi, fwi):
        """Find shock front via Welge tangent (maximize secant slope)."""
        eps = 0.005
        lo = Swi + eps
        hi = Sw[-1] - eps

        if lo >= hi:
            mid = (Swi + Sw[-1]) / 2.0
            return mid, float(np.interp(mid, Sw, dfw))

        def neg_secant(s):
            f = float(np.interp(s, Sw, fw))
            return -(f - fwi) / (s - Swi) if (s - Swi) > 1e-12 else 0.0

        result = minimize_scalar(neg_secant, bounds=(lo, hi), method='bounded',
                                 options={'xatol': 1e-8, 'maxiter': 500})
        Swf = result.x
        dfw_Swf = -result.fun  # secant slope at tangent = derivative at tangent
        return Swf, dfw_Swf

    def _saturation_profile(self, Sw, fw, dfw, Swi, Swf, dfw_Swf, params, Sw_max):
        """Construct Sw(x) saturation profile at given time."""
        qt_ft3 = params.qt * 5.615
        factor = qt_ft3 * params.time / (params.area * params.phi) if (params.area * params.phi) > 0 else 0

        # Behind the shock: Sw from Sw_max down to Swf
        mask = (Sw >= Swf) & (Sw <= Sw_max)
        Sw_behind = Sw[mask]

        if len(Sw_behind) < 2:
            return np.array([0, params.length]), np.array([Swi, Swi])

        dfw_behind = np.interp(Sw_behind, Sw, dfw)
        x_behind = factor * dfw_behind

        # Sort by x
        sort_idx = np.argsort(x_behind)
        x_behind = x_behind[sort_idx]
        Sw_behind = Sw_behind[sort_idx]

        # Front position
        xf = factor * dfw_Swf

        # Build profile
        x_profile = list(x_behind)
        Sw_profile = list(Sw_behind)

        # Add shock discontinuity
        x_profile.append(xf)
        Sw_profile.append(Swf)
        x_profile.append(xf)
        Sw_profile.append(Swi)

        # Ahead of shock
        x_end = max(xf * 1.5, params.length * 1.2)
        x_profile.append(x_end)
        Sw_profile.append(Swi)

        return np.array(x_profile), np.array(Sw_profile)

    def _recovery_curve(self, Sw, fw, dfw, Swi, Swf, dfw_Swf, Sw_avg, fwi, Sw_max, PVI_BT):
        """Compute recovery factor vs PVI."""
        PVI_list = []
        RF_list = []

        if 1.0 - Swi < 1e-10:
            return np.array([0, 1]), np.array([0, 0])

        # Before breakthrough: RF = PVI / (1 - Swi) * 100
        n_pre = 50
        if PVI_BT > 0 and np.isfinite(PVI_BT):
            pvi_pre = np.linspace(0, PVI_BT, n_pre)
            rf_pre = pvi_pre / (1.0 - Swi) * 100.0
            PVI_list.extend(pvi_pre.tolist())
            RF_list.extend(rf_pre.tolist())

        # After breakthrough: parametric in Sw_outlet from Swf to Sw_max
        n_post = 200
        Sw_outlet_range = np.linspace(Swf, Sw_max - 0.001, n_post)

        for Sw_out in Sw_outlet_range:
            dfw_out = float(np.interp(Sw_out, Sw, dfw))
            fw_out = float(np.interp(Sw_out, Sw, fw))

            if dfw_out > 1e-10:
                pvi = 1.0 / dfw_out
                Sw_avg_out = Sw_out + (1.0 - fw_out) / dfw_out
                rf = (Sw_avg_out - Swi) / (1.0 - Swi) * 100.0
                rf = min(rf, 100.0)

                if pvi >= PVI_BT - 1e-10:
                    PVI_list.append(pvi)
                    RF_list.append(rf)

        if len(PVI_list) == 0:
            return np.array([0, 1]), np.array([0, 0])

        # Sort by PVI
        pairs = sorted(zip(PVI_list, RF_list))
        PVI_arr = np.array([p[0] for p in pairs])
        RF_arr = np.array([p[1] for p in pairs])

        # Remove duplicates in PVI
        mask = np.concatenate([[True], np.diff(PVI_arr) > 1e-10])
        PVI_arr = PVI_arr[mask]
        RF_arr = RF_arr[mask]

        return PVI_arr, RF_arr

    def get_profile_at_time(self, results: BLResults, params: BLParams, time: float):
        """Get saturation profile at a specific time (for ghost profiles)."""
        qt_ft3 = params.qt * 5.615
        factor = qt_ft3 * time / (params.area * params.phi) if (params.area * params.phi) > 0 else 0

        Sw_max = 1.0 - params.Sor
        Swi = max(params.Swi, params.Swc)

        mask = (results.Sw >= results.Swf) & (results.Sw <= Sw_max)
        Sw_behind = results.Sw[mask]

        if len(Sw_behind) < 2:
            return np.array([0, params.length]), np.array([Swi, Swi])

        dfw_behind = np.interp(Sw_behind, results.Sw, results.dfw)
        x_behind = factor * dfw_behind

        sort_idx = np.argsort(x_behind)
        x_behind = x_behind[sort_idx]
        Sw_behind = Sw_behind[sort_idx]

        xf = factor * results.dfw_Swf

        x_profile = list(x_behind)
        Sw_profile = list(Sw_behind)

        x_profile.append(xf)
        Sw_profile.append(results.Swf)
        x_profile.append(xf)
        Sw_profile.append(Swi)

        x_end = max(xf * 1.5, params.length * 1.2)
        x_profile.append(x_end)
        Sw_profile.append(Swi)

        return np.array(x_profile), np.array(Sw_profile)
