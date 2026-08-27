"""
eRTMAC-NWIS AI/ML & Analytics Engine
Handles Risk Prediction, Offset Depth Correlation, Anomaly Detection & Recommendations
"""
import math
from backend.data_store import WELLS_DATABASE, GEOLOGICAL_FORMATIONS, HISTORICAL_OPERATIONAL_EVENTS

class AnalyticsEngine:
    def __init__(self):
        self.wells = WELLS_DATABASE
        self.formations = GEOLOGICAL_FORMATIONS
        self.events = HISTORICAL_OPERATIONAL_EVENTS

    def compute_offset_correlations(self, active_depth_m=3182.0):
        """
        Correlates target well depth with offset wells' lithological formation tops and past incidents
        """
        # Find current active formation
        active_formation = None
        for f in self.formations:
            if f["top_depth_m"] <= active_depth_m < f["base_depth_m"]:
                active_formation = f
                break
        if not active_formation:
            active_formation = self.formations[-1]

        # Calculate proximity risks from offset wells at or near current depth (+/- 75m window)
        nearby_incidents = []
        for evt in self.events:
            depth_delta = abs(evt["depth_m"] - active_depth_m)
            if depth_delta <= 120.0:
                proximity_score = max(0.0, 1.0 - (depth_delta / 120.0))
                nearby_incidents.append({
                    **evt,
                    "depth_delta_m": round(depth_delta, 1),
                    "is_ahead": evt["depth_m"] > active_depth_m,
                    "proximity_weight": round(proximity_score, 2)
                })

        # Order by depth delta
        nearby_incidents.sort(key=lambda x: x["depth_delta_m"])

        # Offset well depth alignment table
        alignment_tracks = []
        for well_id, well in self.wells.items():
            alignment_tracks.append({
                "well_id": well_id,
                "name": well["name"],
                "is_active": well.get("is_active_target", False),
                "distance_km": well.get("distance_km", 0.0),
                "total_depth_m": well.get("current_depth_m", 0.0),
                "current_formation": well.get("current_formation", "Unknown"),
                "incidents": [e for e in self.events if e["well_id"] == well_id]
            })

        return {
            "active_depth_m": active_depth_m,
            "active_formation": active_formation,
            "nearby_incidents": nearby_incidents,
            "alignment_tracks": alignment_tracks,
            "formations": self.formations
        }

    def predict_realtime_risks(self, telemetry):
        """
        Calculates multi-dimensional risk scores (Mud Loss, Stuck Pipe, Kick, Overpressure, Overall Risk)
        based on active telemetry + offset historical correlations
        """
        depth = telemetry.get("depth_m", 3182.0)
        rop = telemetry.get("rop_mhr", 22.5)
        wob = telemetry.get("wob_klbf", 22.0)
        spp = telemetry.get("spp_psi", 3120.0)
        flow_in = telemetry.get("flow_in_gpm", 720.0)
        flow_out = telemetry.get("flow_out_gpm", 685.0)
        pit_gain = telemetry.get("pit_gain_bbl", -4.5)
        mud_weight = telemetry.get("mud_weight_ppg", 11.2)
        ecd = telemetry.get("ecd_ppg", 11.58)
        gas = telemetry.get("gas_units", 35.0)

        # 1. Mud Loss Risk Calculation (Driven by proximity to 3180m zone + ECD vs Frac Grad + Flow Out < Flow In)
        loss_depth_proximity = 1.0 / (1.0 + (abs(depth - 3180.0) / 15.0)**2)
        flow_delta = max(0.0, flow_in - flow_out)
        flow_loss_factor = min(1.0, flow_delta / 80.0)
        ecd_excess = max(0.0, ecd - 11.3) / 0.5  # 11.3 is frac gradient in Krishna Sand
        mud_loss_score = min(0.98, max(0.05, 0.45 * loss_depth_proximity + 0.35 * flow_loss_factor + 0.20 * ecd_excess))

        # 2. Stuck Pipe Risk Calculation (Differential sticking in Sand-B + static / torque variance)
        torque_spike = max(0.0, (telemetry.get("torque_kftlbs", 11.2) - 10.0) / 5.0)
        overbalance = max(0.0, (mud_weight - 10.4) * 0.052 * depth * 3.28084 - 400.0) / 600.0
        stuck_pipe_score = min(0.95, max(0.08, 0.40 * overbalance + 0.35 * torque_spike + 0.25 * (1.0 if 3200 <= depth <= 3260 else 0.2)))

        # 3. Gas Kick / Influx Risk Calculation (Gas units + Flow Out > Flow In + Pit Gain)
        flow_gain = max(0.0, flow_out - flow_in)
        pit_rate = max(0.0, pit_gain) / 10.0
        gas_factor = min(1.0, gas / 150.0)
        kick_score = min(0.96, max(0.04, 0.45 * pit_rate + 0.35 * (flow_gain / 50.0) + 0.20 * gas_factor))

        # 4. Overpressure Transition Risk
        overpressure_score = 0.15
        if depth >= 3250:
            overpressure_score = min(0.92, 0.40 + ((depth - 3250) / 350.0) * 0.50)

        # 5. Composite Risk Score
        composite_score = max(mud_loss_score, stuck_pipe_score * 0.85, kick_score * 0.90)

        # Key Drivers / SHAP Explanations
        key_drivers = []
        if mud_loss_score >= 0.60:
            key_drivers.append({
                "factor": "Offset Well-07 & 04 severe loss zone proximity (3180m - 3200m)",
                "weight_pct": 44,
                "category": "Geological / Offset Correlation",
                "severity": "CRITICAL"
            })
            key_drivers.append({
                "factor": f"High ECD ({ecd:.2f} ppg) exceeding local fracture threshold (11.30 ppg)",
                "weight_pct": 28,
                "category": "Hydraulics",
                "severity": "HIGH"
            })
            if flow_delta > 15:
                key_drivers.append({
                    "factor": f"Flow out deficit ({flow_delta:.1f} gpm lower than Flow In)",
                    "weight_pct": 18,
                    "category": "Real-time Delta",
                    "severity": "HIGH"
                })
        elif kick_score >= 0.50:
            key_drivers.append({
                "factor": f"Positive pit gain (+{pit_gain:.1f} bbl) & flow out surge",
                "weight_pct": 52,
                "category": "Well Control",
                "severity": "CRITICAL"
            })
            key_drivers.append({
                "factor": f"Gas units spike ({gas:.1f} units) in overpressured shale",
                "weight_pct": 34,
                "category": "Mud Gas",
                "severity": "HIGH"
            })
        else:
            key_drivers.append({
                "factor": "Differential overbalance in high-permeability sand window",
                "weight_pct": 38,
                "category": "Hydrostatic",
                "severity": "MEDIUM"
            })
            key_drivers.append({
                "factor": "Nominal drilling parameters within operating envelope",
                "weight_pct": 62,
                "category": "Operations",
                "severity": "LOW"
            })

        # Prescriptive Actions
        recommendations = self.generate_recommendations(composite_score, mud_loss_score, stuck_pipe_score, kick_score, depth)

        return {
            "composite_risk_score": round(composite_score, 2),
            "risk_level": "CRITICAL" if composite_score >= 0.75 else ("HIGH" if composite_score >= 0.55 else ("MEDIUM" if composite_score >= 0.35 else "LOW")),
            "breakdown": {
                "mud_loss_probability": round(mud_loss_score, 2),
                "stuck_pipe_probability": round(stuck_pipe_score, 2),
                "gas_kick_probability": round(kick_score, 2),
                "overpressure_probability": round(overpressure_score, 2),
                "drillstring_vibration": round(min(0.85, (wob / 30.0) * 0.6), 2)
            },
            "key_drivers": key_drivers,
            "recommendations": recommendations,
            "proactive_alert": {
                "active": composite_score >= 0.65,
                "title": "High Risk of Mud Loss Expected at 3,180 - 3,250 m",
                "offset_source": "Offset Wells: 07, 04, 11",
                "message": "Real-time depth (3,182m) is directly inside the depleted fracture zone. Offset Well-07 lost 65 bbl/hr at 3,180m under identical ECD conditions."
            }
        }

    def generate_recommendations(self, composite, loss_risk, stuck_risk, kick_risk, depth):
        recs = []
        if loss_risk >= 0.60:
            recs.append({
                "id": "REC-001",
                "action": "Adjust Mud Program: Reduce Flow Rate & Mud Weight",
                "detail": "Reduce pump rate from 720 gpm to 620 gpm to drop ECD below 11.1 ppg. Stage mud weight down to 10.8 ppg.",
                "priority": "P1 - Immediate",
                "category": "Fluids & Hydraulics",
                "offset_reference": "Well-07 Lesson Learned (EVT-KG-001)",
                "status": "Pending Action"
            })
            recs.append({
                "id": "REC-002",
                "action": "Pre-mix & Stage 40 bbl High-Viscosity LCM Pill",
                "detail": "Prepare LCM pill with 40 ppb coarse CaCO3 and 15 ppb mica flakes in pill tank #2 ready for immediate spotting.",
                "priority": "P1 - Immediate",
                "category": "Fluids",
                "offset_reference": "Well-07 Resolution Procedure",
                "status": "In Progress"
            })
            recs.append({
                "id": "REC-003",
                "action": "Controlled Penetration Rate (Reduce ROP to <= 14 m/hr)",
                "detail": "Limit ROP across 3180-3220m interval to prevent surge pressure and rapid cutter balling in soft sand boundary.",
                "priority": "P2 - High",
                "category": "Drilling Parameters",
                "offset_reference": "Well-04 Incident Report",
                "status": "Pending Action"
            })
            recs.append({
                "id": "REC-004",
                "action": "Review Offset Well-11 Differential Sticking Hazard",
                "detail": "Enforce strict 10-minute maximum connection static time to avoid differential sticking against filter cake.",
                "priority": "P2 - High",
                "category": "Drilling Procedures",
                "offset_reference": "Well-11 Lesson Learned (EVT-KG-002)",
                "status": "Acknowledged"
            })
        elif kick_risk >= 0.50:
            recs.append({
                "id": "REC-010",
                "action": "Perform Immediate Flow Check (Space Out & Stop Pumps)",
                "detail": "Observe well for 5 minutes with pumps off. Verify zero flow on trip tank indicator.",
                "priority": "P1 - Critical",
                "category": "Well Control",
                "offset_reference": "Well-15 Influx Review",
                "status": "Pending Action"
            })
            recs.append({
                "id": "REC-011",
                "action": "Prepare Weighted Kill Mud (12.1 ppg)",
                "detail": "Increase active reserve suction pit density with barite additions.",
                "priority": "P1 - Critical",
                "category": "Fluids",
                "offset_reference": "Well-15 Kill Procedure",
                "status": "Pending Action"
            })
        else:
            recs.append({
                "id": "REC-020",
                "action": "Maintain Stable Rotary Parameters (WOB 20 klbf, 120 RPM)",
                "detail": "Vibration and stick-slip indicators remain normal in Upper Miocene Shale.",
                "priority": "P3 - Routine",
                "category": "Optimization",
                "offset_reference": "Standard Operating Envelope",
                "status": "Active"
            })
            recs.append({
                "id": "REC-021",
                "action": "Monitor APWD Annular Pressure on Downhole MWD Tool",
                "detail": "Verify continuous ECD telemetry transmission across connections.",
                "priority": "P3 - Routine",
                "category": "Monitoring",
                "offset_reference": "Best Practices Guide",
                "status": "Active"
            })
        return recs
