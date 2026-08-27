"""
eRTMAC-NWIS Data Platform Store (ONGC Central Drilling Knowledge Base)
Contains Structured Stores, Unstructured Docs, Knowledge Graph & Vector Store items for ONGC Offshore & Onshore Assets
"""
import math

WELLS_DATABASE = {
    "TARGET-09": {
        "id": "TARGET-09",
        "name": "ONGC-KG-DWN-98/2-TARGET-09",
        "field": "Krishna-Godavari Deepwater Block (KG-DWN-98/2 - Cluster II)",
        "operator": "Oil and Natural Gas Corporation Ltd. (ONGC)",
        "basin": "Krishna-Godavari Offshore Basin",
        "rig": "Deepwater Valiant (Rig-04 / ONGC Charter)",
        "water_depth_m": 850,
        "status": "Drilling (Active)",
        "current_depth_m": 3182.0,
        "target_depth_m": 3850.0,
        "current_formation": "Krishna Sand-B (Lower Depleted Horizon)",
        "current_tvds_m": 2945.0,
        "current_inclination_deg": 18.5,
        "current_azimuth_deg": 142.0,
        "latitude": 16.2450,
        "longitude": 82.3520,
        "spud_date": "2026-07-15",
        "active_mud_weight_ppg": 11.2,
        "target_casing_shoe_m": 3350.0,
        "is_active_target": True,
        "current_bha": "12-1/4\" PDC Bit (Smith Matrix) + RSS (AutoTrak) + MWD/LWD (Dual Gamma, APWD, PeriScope)",
        "casing_program": [
            {"type": "Structural Conductor", "size_in": 30.0, "shoe_depth_m": 120.0, "status": "Set & Cemented"},
            {"type": "Surface Casing", "size_in": 20.0, "shoe_depth_m": 850.0, "status": "Set & Cemented"},
            {"type": "Intermediate Casing", "size_in": 13.375, "shoe_depth_m": 2450.0, "status": "Set & Cemented"},
            {"type": "Drilling Liner / Casing", "size_in": 9.625, "shoe_depth_m": 3350.0, "status": "In Progress (Active 12-1/4\" Hole)"},
            {"type": "Production Liner", "size_in": 7.0, "shoe_depth_m": 3850.0, "status": "Planned"}
        ]
    },
    "WELL-07": {
        "id": "WELL-07",
        "name": "ONGC-KG-07-ALOK (Offset)",
        "field": "KG-DWN-98/2",
        "operator": "ONGC",
        "basin": "KG Offshore",
        "rig": "Sagar Vijay",
        "water_depth_m": 840,
        "status": "Suspended / Gas Producer",
        "current_depth_m": 2980.0,
        "target_depth_m": 2980.0,
        "current_formation": "Krishna Sand-B",
        "latitude": 16.2610,
        "longitude": 82.3680,
        "distance_km": 2.4,
        "bearing_deg": 48.0,
        "spud_date": "2025-09-10",
        "mud_weight_used_ppg": 10.8,
        "is_active_target": False,
        "incidents_count": 3,
        "key_hazard": "Severe Mud Loss @ 3180m (65 bbl/hr) in depleted fractured sand"
    },
    "WELL-11": {
        "id": "WELL-11",
        "name": "ONGC-KG-11-RATNA (Offset)",
        "field": "KG-DWN-98/2",
        "operator": "ONGC",
        "basin": "KG Offshore",
        "rig": "Sagar Bhushan",
        "water_depth_m": 865,
        "status": "Completed (Oil & Gas)",
        "current_depth_m": 3050.0,
        "target_depth_m": 3050.0,
        "current_formation": "Deep Overpressured Shale",
        "latitude": 16.2390,
        "longitude": 82.3870,
        "distance_km": 3.8,
        "bearing_deg": 102.0,
        "spud_date": "2024-11-04",
        "mud_weight_used_ppg": 11.8,
        "is_active_target": False,
        "incidents_count": 2,
        "key_hazard": "Differential Stuck Pipe @ 3240m during MWD connection (34 hrs NPT)"
    },
    "WELL-15": {
        "id": "WELL-15",
        "name": "ONGC-KG-15-KRISHNA (Offset)",
        "field": "KG-DWN-98/2",
        "operator": "ONGC",
        "basin": "KG Offshore",
        "rig": "Sagar Jyoti",
        "water_depth_m": 870,
        "status": "Drilling (Development)",
        "current_depth_m": 3120.0,
        "target_depth_m": 3900.0,
        "current_formation": "Krishna Sand-B",
        "latitude": 16.2080,
        "longitude": 82.3830,
        "distance_km": 5.1,
        "bearing_deg": 145.0,
        "spud_date": "2026-03-22",
        "mud_weight_used_ppg": 11.4,
        "is_active_target": False,
        "incidents_count": 4,
        "key_hazard": "Gas Kick (15 bbl) @ 3310m requiring Driller's method kill"
    },
    "WELL-21": {
        "id": "WELL-21",
        "name": "ONGC-KG-21-GODAVARI (Offset)",
        "field": "KG-DWN-98/2",
        "operator": "ONGC",
        "basin": "KG Offshore",
        "rig": "Stena DrillMAX",
        "water_depth_m": 830,
        "status": "Completed (Shut-In)",
        "current_depth_m": 2900.0,
        "target_depth_m": 2900.0,
        "current_formation": "Upper Miocene Shale",
        "latitude": 16.2890,
        "longitude": 82.3050,
        "distance_km": 6.9,
        "bearing_deg": 310.0,
        "spud_date": "2023-08-14",
        "mud_weight_used_ppg": 10.9,
        "is_active_target": False,
        "incidents_count": 1,
        "key_hazard": "Minor tight hole and ballooning @ 2880m"
    },
    "WELL-04": {
        "id": "WELL-04",
        "name": "ONGC-KG-04-SAGAR (Offset)",
        "field": "KG-DWN-98/2",
        "operator": "ONGC",
        "basin": "KG Offshore",
        "rig": "Ensco 8500",
        "water_depth_m": 810,
        "status": "Plugged & Abandoned",
        "current_depth_m": 3450.0,
        "target_depth_m": 3450.0,
        "current_formation": "High Pressure Gas Sand",
        "latitude": 16.2950,
        "longitude": 82.3990,
        "distance_km": 7.4,
        "bearing_deg": 38.0,
        "spud_date": "2022-02-18",
        "mud_weight_used_ppg": 12.4,
        "is_active_target": False,
        "incidents_count": 5,
        "key_hazard": "Total circulation loss @ 3195m followed by gas influx"
    }
}

GEOLOGICAL_FORMATIONS = [
    {
        "id": "FORM-01",
        "name": "Seafloor / Recent Sediments",
        "top_depth_m": 0,
        "base_depth_m": 450,
        "lithology": "Unconsolidated Sand & Marine Silt",
        "color": "#94a3b8",
        "pore_pressure_emw_ppg": 8.6,
        "fracture_gradient_emw_ppg": 11.8,
        "primary_hazard": "Gumbo clay accretion, hole washouts",
        "risk_level": "Low"
    },
    {
        "id": "FORM-02",
        "name": "Oligocene Claystone Formation",
        "top_depth_m": 450,
        "base_depth_m": 1800,
        "lithology": "Reactive Smectite Claystone",
        "color": "#64748b",
        "pore_pressure_emw_ppg": 9.2,
        "fracture_gradient_emw_ppg": 12.9,
        "primary_hazard": "Bit balling, tight hole on connections",
        "risk_level": "Low"
    },
    {
        "id": "FORM-03",
        "name": "Upper Miocene Marine Shale",
        "top_depth_m": 1800,
        "base_depth_m": 2850,
        "lithology": "Laminated Brittle Shale with Hard Calcite Stringers",
        "color": "#475569",
        "pore_pressure_emw_ppg": 10.1,
        "fracture_gradient_emw_ppg": 13.6,
        "primary_hazard": "Wellbore instability, sloughing shale, stick-slip",
        "risk_level": "Medium"
    },
    {
        "id": "FORM-04",
        "name": "Krishna Sand-B (Primary Gas Pay & High Loss Risk)",
        "top_depth_m": 2850,
        "base_depth_m": 3250,
        "lithology": "Turbidite Sandstone with Micro-Fractures & Depletion",
        "color": "#d97706",
        "pore_pressure_emw_ppg": 10.4,
        "fracture_gradient_emw_ppg": 11.3,
        "primary_hazard": "CRITICAL HAZARD: Severe Mud Loss Window (3180-3250m), Differential Sticking",
        "risk_level": "Critical"
    },
    {
        "id": "FORM-05",
        "name": "Deep Overpressured Transition Shale",
        "top_depth_m": 3250,
        "base_depth_m": 3600,
        "lithology": "Organic-Rich Overpressured Marine Shale",
        "color": "#dc2626",
        "pore_pressure_emw_ppg": 11.9,
        "fracture_gradient_emw_ppg": 13.8,
        "primary_hazard": "Ultra-narrow mud window, gas kicks, pack-off",
        "risk_level": "High"
    },
    {
        "id": "FORM-06",
        "name": "High Pressure Gas Sand (Reservoir-A / Godavari Pay)",
        "top_depth_m": 3600,
        "base_depth_m": 4000,
        "lithology": "Coarse Gas Sandstone (Main Payzone)",
        "color": "#2563eb",
        "pore_pressure_emw_ppg": 12.3,
        "fracture_gradient_emw_ppg": 14.5,
        "primary_hazard": "Gas influx, high pressure kick potential",
        "risk_level": "High"
    }
]

HISTORICAL_OPERATIONAL_EVENTS = [
    {
        "id": "EVT-ONGC-001",
        "well_id": "WELL-07",
        "well_name": "ONGC-KG-07-ALOK",
        "event_type": "Severe Mud Loss",
        "severity": "CRITICAL",
        "depth_m": 3180.0,
        "formation": "Krishna Sand-B (Lower)",
        "date": "2025-10-14",
        "loss_rate_bph": 65.0,
        "total_volume_lost_bbl": 420.0,
        "npt_hours": 18.5,
        "cost_incurred_inr": "₹42,50,000",
        "root_cause": "Encountered depleted high-permeability microfractured sand zone with ECD (11.6 ppg) exceeding narrow fracture gradient (11.3 ppg).",
        "mitigation_action": "Pumped 40 bbl high-viscosity cross-linked LCM pill (calcium carbonate + mica flakes), reduced pump rate from 850 gpm to 610 gpm, dropped active mud weight from 11.4 to 10.7 ppg.",
        "lessons_learned": "Pre-mix LCM pill before entering 3180m depth interval in offset wells. Maintain ECD strictly below 11.2 ppg.",
        "status": "Resolved & Documented in ONGC Knowledge Graph"
    },
    {
        "id": "EVT-ONGC-002",
        "well_id": "WELL-11",
        "well_name": "ONGC-KG-11-RATNA",
        "event_type": "Differential Stuck Pipe",
        "severity": "HIGH",
        "depth_m": 3240.0,
        "formation": "Krishna Sand-B / Shale Interface",
        "date": "2024-12-02",
        "npt_hours": 34.0,
        "cost_incurred_inr": "₹78,00,000",
        "root_cause": "Drill string left stationary for 45 minutes during survey connection against thick filter cake with 850 psi hydrostatic overbalance.",
        "mitigation_action": "Spotted 35 bbl oil-based pipe-release pill (Lube-Pill 200). Worked drillstring with 140 klbf downward jar and simultaneous torque rotation to free.",
        "lessons_learned": "Enforce maximum 10-minute static time in 3200-3300m interval. Add 3% poly-glycol lubricant to mud system to reduce friction coefficient below 0.18.",
        "status": "Resolved & Documented in ONGC Knowledge Graph"
    },
    {
        "id": "EVT-ONGC-003",
        "well_id": "WELL-15",
        "well_name": "ONGC-KG-15-KRISHNA",
        "event_type": "Gas Kick / Influx",
        "severity": "HIGH",
        "depth_m": 3310.0,
        "formation": "Deep Overpressured Transition Shale",
        "date": "2026-04-18",
        "gain_volume_bbl": 15.0,
        "sidpp_psi": 380.0,
        "sicp_psi": 520.0,
        "npt_hours": 22.0,
        "cost_incurred_inr": "₹51,00,000",
        "root_cause": "Rapid ROP drill-break (35 m/hr) charged pressurized gas stringer. Swab effect during connection caused underbalance.",
        "mitigation_action": "BOP shut in. Executed Driller's Method well control circulation. Raised kill mud weight from 11.4 to 12.1 ppg.",
        "lessons_learned": "Perform flow check on every drill break exceeding 20 m/hr. Maintain minimum 200 psi trip margin over pore pressure.",
        "status": "Resolved & Documented in ONGC Knowledge Graph"
    },
    {
        "id": "EVT-ONGC-004",
        "well_id": "WELL-04",
        "well_name": "ONGC-KG-04-SAGAR",
        "event_type": "Total Circulation Loss & Ballooning",
        "severity": "CRITICAL",
        "depth_m": 3195.0,
        "formation": "Krishna Sand-B",
        "date": "2022-03-29",
        "loss_rate_bph": 110.0,
        "total_volume_lost_bbl": 750.0,
        "npt_hours": 46.0,
        "cost_incurred_inr": "₹1,15,00,000",
        "root_cause": "Excessive surge pressure during reaming combined with sub-surface fault intersection caused massive formation breakdown.",
        "mitigation_action": "Set cement plug at 3190m. Squeezed 150 sx Class-G thixotropic cement. Drilled out after 18 hrs WOC with 10.6 ppg mud.",
        "lessons_learned": "Avoid high tripping speeds across 3180-3220m. Monitor surge/swab pressure continuously with downhole APWD sub.",
        "status": "Resolved & Documented in ONGC Knowledge Graph"
    },
    {
        "id": "EVT-ONGC-005",
        "well_id": "WELL-21",
        "well_name": "ONGC-KG-21-GODAVARI",
        "event_type": "Torque Spikes & Pack-Off",
        "severity": "MEDIUM",
        "depth_m": 2880.0,
        "formation": "Upper Miocene Marine Shale",
        "date": "2023-09-02",
        "npt_hours": 6.5,
        "cost_incurred_inr": "₹15,00,000",
        "root_cause": "Inadequate hole cleaning in 28° inclined tangent section with insufficient annular velocity (120 ft/min).",
        "mitigation_action": "Pumped 30 bbl tandem high-density/low-viscosity sweeps. Increased flow rate to 820 gpm and back-reamed out of hole.",
        "lessons_learned": "Enforce minimum 160 ft/min annular velocity in inclined sections. Rotate pipe at 120 RPM while circulating sweeps.",
        "status": "Resolved & Documented in ONGC Knowledge Graph"
    }
]

RAG_KNOWLEDGE_DOCUMENTS = [
    {
        "doc_id": "ONGC-WCR-KG-07",
        "title": "ONGC Well Completion Report: ONGC-KG-07-ALOK",
        "type": "Well Completion Report (WCR)",
        "source": "ONGC KDMIPE Dehradun Subsurface Archives",
        "tags": ["Mud Loss", "Krishna Sand-B", "LCM Pill", "ECD Management", "3180m", "ONGC KG Offshore"],
        "content": (
            "ONGC KG-07-ALOK was drilled by rig Sagar Vijay to a TD of 2,980m MD in KG-DWN-98/2 block. "
            "At depth 3,180m MD (2,942m TVD) within the Krishna Sand-B formation, an abrupt mud loss of 65 bbl/hr was observed "
            "immediately upon penetrating the upper permeable sandstone boundary. ECD was 11.62 ppg at 840 gpm. The fracture "
            "gradient at this interval was calculated at 11.28 ppg EMW. Operations were suspended and a 40 bbl "
            "LCM pill containing medium nut plug, coarse calcium carbonate (50 ppb), and mica was spotted. "
            "Pump rate was reduced to 610 gpm, bringing ECD down to 10.95 ppg. Mud weight was subsequently conditioned "
            "from 11.4 ppg to 10.7 ppg. Total NPT incurred was 18.5 hours. Recommended drilling policy for offset "
            "wells is to reduce flow rate to <= 650 gpm and pre-condition mud to <= 10.8 ppg prior to 3,175m MD."
        )
    },
    {
        "doc_id": "ONGC-DDR-KG-11-DAY42",
        "title": "ONGC Daily Drilling Report (DDR) #42: ONGC-KG-11-RATNA",
        "type": "Daily Drilling Report (DDR)",
        "source": "ONGC eRTMAC Mumbai / Kakinada Operations Hub",
        "tags": ["Stuck Pipe", "Differential Sticking", "Overbalance", "Jarring", "3240m", "ONGC"],
        "content": (
            "DDR #42 for Well ONGC-KG-11-RATNA. Depth: 3,240m MD. During MWD survey connection at 3,240m MD, "
            "the string remained static for 45 minutes while resolving telemetry decoder issues. Upon attempting to "
            "resume drilling, string was found differentially stuck with 0 bbl flow restriction. Hydrostatic overbalance "
            "against the depleted reservoir sand was 840 psi. Max overpull attempted was 160 klbf. Spotted 35 bbl "
            "oil-based soaking pill (Lube-Pill 200) across BHA. After 3.5 hours soak time, fired hydraulic jar downward "
            "at 140 klbf with 8,000 ft-lbs left-hand torque. String freed. Recommendation: Implement strict max "
            "connection time of 10 minutes in all offset wells across the 3200-3300m interval. Utilize poly-glycol "
            "lubricants to lower friction factor."
        )
    },
    {
        "doc_id": "ONGC-MUD-PROG-STD",
        "title": "ONGC Drilling Fluids Manual & Mud Program Standard (KG-DWN-98/2)",
        "type": "ONGC Corporate Technical Standard",
        "source": "ONGC IDT (Institute of Drilling Technology) Dehradun",
        "tags": ["Mud Weight", "ECD", "Hydraulics", "Krishna Sand", "Rheology", "IDT Standard"],
        "content": (
            "Hydraulic Operating Window for Krishna Sand-B (2,850m - 3,250m): Pore pressure varies between "
            "10.2 - 10.4 ppg EMW, while fracture gradient drops to 11.2 - 11.4 ppg EMW due to historical reservoir depletion. "
            "The operational mud window is extremely narrow (0.8 ppg). Recommended mud weight is 10.7 - 10.9 ppg. "
            "Plastic Viscosity (PV) must be maintained between 16-22 cP and Yield Point (YP) at 18-24 lb/100ft2. "
            "Maintain active LCM inventory of at least 150 sacks on rig floor. Standpipe pressure (SPP) baseline "
            "at 650 gpm should be calibrated to 2,950 psi +/- 50 psi."
        )
    },
    {
        "doc_id": "ONGC-WCR-KG-15-KICK",
        "title": "ONGC Well Incident Investigation Report: Gas Influx at 3,310m (ONGC-KG-15-KRISHNA)",
        "type": "Incident Investigation Report",
        "source": "ONGC Corporate HSE & Well Control Committee",
        "tags": ["Gas Kick", "Well Control", "Driller's Method", "3310m", "Overpressure"],
        "content": (
            "Investigation Report for Gas Kick in Well ONGC-KG-15-KRISHNA at 3,310m MD in Deep Overpressured Shale. "
            "A fast drilling break occurred from 14 m/hr to 38 m/hr. Total pit gain was 15 bbl over 6 minutes. "
            "Shut-in Drill Pipe Pressure (SIDPP) stabilized at 380 psi, Shut-in Casing Pressure (SICP) at 520 psi. "
            "Well was killed using the First & Second Circulation of the Driller's Method. Kill Mud Weight required "
            "was 12.1 ppg. Root cause was rapid entry into an isolated high-pressure micro-fractured gas sand lens. "
            "Offset wells must enforce mandatory 5-minute flow checks on any ROP increase exceeding 50%."
        )
    }
]

KNOWLEDGE_GRAPH = {
    "nodes": [
        {"id": "WELL-TARGET-09", "label": "ONGC Active Well (KG-DWN-98/2-09)", "type": "Well", "group": "active"},
        {"id": "WELL-07", "label": "Offset Well ONGC-KG-07-ALOK", "type": "Well", "group": "offset"},
        {"id": "WELL-11", "label": "Offset Well ONGC-KG-11-RATNA", "type": "Well", "group": "offset"},
        {"id": "WELL-15", "label": "Offset Well ONGC-KG-15-KRISHNA", "type": "Well", "group": "offset"},
        {"id": "FORM-SAND-B", "label": "Krishna Sand-B Formation (Thief Zone)", "type": "Formation", "group": "geology"},
        {"id": "FORM-SHALE-D", "label": "Deep Overpressured Shale", "type": "Formation", "group": "geology"},
        {"id": "HAZARD-MUD-LOSS", "label": "Severe Mud Loss Hazard (65 bbl/hr @ 3180m)", "type": "Hazard", "group": "risk"},
        {"id": "HAZARD-STUCK-PIPE", "label": "Differential Sticking Hazard (@ 3240m)", "type": "Hazard", "group": "risk"},
        {"id": "HAZARD-KICK", "label": "Gas Influx / Kick Hazard (@ 3310m)", "type": "Hazard", "group": "risk"},
        {"id": "ACTION-LCM-PILL", "label": "Pre-mix & Spot 40 bbl LCM Pill", "type": "Recommendation", "group": "action"},
        {"id": "ACTION-REDUCE-MW", "label": "Reduce Mud Weight to 10.7-10.9 ppg", "type": "Recommendation", "group": "action"},
        {"id": "ACTION-STATIC-LIMIT", "label": "Limit Connection Static Time <= 10 mins", "type": "Recommendation", "group": "action"},
        {"id": "ACTION-FLOW-CHECK", "label": "Mandatory Flow Check on Drill Break", "type": "Recommendation", "group": "action"}
    ],
    "links": [
        {"source": "WELL-TARGET-09", "target": "FORM-SAND-B", "relation": "CURRENTLY_DRILLING_IN", "detail": "Depth 3182m"},
        {"source": "WELL-07", "target": "FORM-SAND-B", "relation": "INTERSECTED", "detail": "At 2850-3250m"},
        {"source": "WELL-07", "target": "HAZARD-MUD-LOSS", "relation": "EXPERIENCED", "detail": "65 bbl/hr loss at 3180m"},
        {"source": "HAZARD-MUD-LOSS", "target": "FORM-SAND-B", "relation": "OCCURRED_IN", "detail": "Fractured thief zone"},
        {"source": "HAZARD-MUD-LOSS", "target": "ACTION-LCM-PILL", "relation": "RESOLVED_BY", "detail": "40 bbl high-visc pill"},
        {"source": "HAZARD-MUD-LOSS", "target": "ACTION-REDUCE-MW", "relation": "CONTROLLED_BY", "detail": "Maintain ECD < 11.2 ppg"},
        {"source": "WELL-11", "target": "HAZARD-STUCK-PIPE", "relation": "EXPERIENCED", "detail": "Stuck at 3240m"},
        {"source": "HAZARD-STUCK-PIPE", "target": "ACTION-STATIC-LIMIT", "relation": "PREVENTED_BY", "detail": "Max 10 min survey"},
        {"source": "WELL-15", "target": "HAZARD-KICK", "relation": "EXPERIENCED", "detail": "15 bbl gas kick at 3310m"},
        {"source": "HAZARD-KICK", "target": "ACTION-FLOW-CHECK", "relation": "DETECTED_BY", "detail": "Check on ROP jump > 20 m/hr"}
    ]
}
