"""
eRTMAC Real-time Drilling Telemetry Simulator
Generates physics-based real-time telemetry stream with operational scenario injection
"""
import time
import math
import random

class TelemetrySimulator:
    def __init__(self):
        self.mode = "APPROACHING_LOSS_ZONE"  # Default scenario showcasing the architecture's proactive alert
        self.depth_m = 3182.0
        self.tvd_m = 2945.0
        self.rop_mhr = 22.4
        self.wob_klbf = 22.5
        self.rpm = 125.0
        self.torque_kftlbs = 11.2
        self.spp_psi = 3120.0
        self.flow_in_gpm = 720.0
        self.flow_out_gpm = 685.0
        self.pit_volume_bbl = 850.0
        self.pit_gain_bbl = -4.5
        self.mud_weight_ppg = 11.2
        self.ecd_ppg = 11.58
        self.gas_units = 34.0
        self.inclination_deg = 18.5
        self.azimuth_deg = 142.0
        self.step_counter = 0

    def set_scenario(self, scenario_name):
        self.mode = scenario_name
        self.step_counter = 0
        if scenario_name == "NORMAL_DRILLING":
            self.flow_in_gpm = 700.0
            self.flow_out_gpm = 700.0
            self.pit_gain_bbl = 0.0
            self.mud_weight_ppg = 10.9
            self.ecd_ppg = 11.18
            self.gas_units = 22.0
            self.spp_psi = 2980.0
        elif scenario_name == "APPROACHING_LOSS_ZONE":
            self.depth_m = 3181.8
            self.flow_in_gpm = 720.0
            self.flow_out_gpm = 670.0
            self.pit_gain_bbl = -6.2
            self.mud_weight_ppg = 11.2
            self.ecd_ppg = 11.62
            self.spp_psi = 3040.0
            self.gas_units = 32.0
        elif scenario_name == "GAS_KICK_INFLUX":
            self.depth_m = 3310.2
            self.flow_in_gpm = 650.0
            self.flow_out_gpm = 735.0
            self.pit_gain_bbl = +12.4
            self.rop_mhr = 38.0
            self.spp_psi = 3280.0
            self.gas_units = 185.0
        elif scenario_name == "STUCK_PIPE_WARNING":
            self.depth_m = 3240.0
            self.rop_mhr = 2.1
            self.rpm = 45.0
            self.torque_kftlbs = 19.8
            self.spp_psi = 3450.0

    def next_frame(self):
        self.step_counter += 1
        noise = lambda amp: (random.random() - 0.5) * 2 * amp

        # Physics progression
        if self.mode == "NORMAL_DRILLING":
            self.depth_m += 0.006
            self.rop_mhr = max(10.0, min(30.0, 24.0 + math.sin(self.step_counter * 0.1) * 3.0 + noise(1.5)))
            self.wob_klbf = 20.0 + noise(1.0)
            self.rpm = 120.0 + noise(2.0)
            self.torque_kftlbs = 9.8 + noise(0.4)
            self.spp_psi = 2950.0 + noise(15.0)
            self.flow_in_gpm = 700.0 + noise(5.0)
            self.flow_out_gpm = 700.0 + noise(5.0)
            self.pit_gain_bbl = 0.0 + noise(0.2)
            self.gas_units = 25.0 + noise(3.0)
            self.ecd_ppg = 11.15 + noise(0.02)

        elif self.mode == "APPROACHING_LOSS_ZONE":
            self.depth_m += 0.005
            self.rop_mhr = 22.0 + math.sin(self.step_counter * 0.15) * 4.0 + noise(2.0)
            self.wob_klbf = 23.0 + noise(1.2)
            self.rpm = 125.0 + noise(2.0)
            self.torque_kftlbs = 11.4 + noise(0.6)
            # Standpipe pressure dropping as fluid enters formation fractures
            self.spp_psi = max(2850.0, 3120.0 - (self.step_counter * 1.5) + noise(20.0))
            self.flow_in_gpm = 720.0 + noise(4.0)
            # Flow out deficit widening
            self.flow_out_gpm = max(580.0, 680.0 - (self.step_counter * 1.8) + noise(8.0))
            self.pit_gain_bbl = min(-2.0, -4.5 - (self.step_counter * 0.25) + noise(0.3))
            self.ecd_ppg = 11.58 + noise(0.03)
            self.gas_units = 32.0 + noise(4.0)

        elif self.mode == "GAS_KICK_INFLUX":
            self.depth_m += 0.008
            self.rop_mhr = 36.0 + noise(3.0)
            self.wob_klbf = 18.0 + noise(1.5)
            self.torque_kftlbs = 12.8 + noise(1.0)
            self.spp_psi = 3250.0 + noise(35.0)
            self.flow_in_gpm = 650.0 + noise(5.0)
            # Flow out gaining
            self.flow_out_gpm = min(820.0, 720.0 + (self.step_counter * 2.2) + noise(10.0))
            self.pit_gain_bbl = max(5.0, 10.0 + (self.step_counter * 0.4) + noise(0.5))
            self.gas_units = min(350.0, 150.0 + (self.step_counter * 4.0) + noise(15.0))
            self.ecd_ppg = 11.42 + noise(0.04)

        elif self.mode == "STUCK_PIPE_WARNING":
            self.rop_mhr = max(0.5, 2.0 - (self.step_counter * 0.05))
            self.rpm = max(10.0, 60.0 - (self.step_counter * 1.2))
            self.torque_kftlbs = min(26.0, 18.0 + (self.step_counter * 0.3) + noise(1.5))
            self.spp_psi = min(3800.0, 3350.0 + (self.step_counter * 8.0) + noise(30.0))
            self.flow_in_gpm = 680.0
            self.flow_out_gpm = 675.0
            self.pit_gain_bbl = -0.5
            self.gas_units = 28.0

        self.tvd_m = round(self.depth_m * 0.9255, 1)

        return {
            "timestamp": time.time(),
            "time_str": time.strftime("%H:%M:%S"),
            "scenario": self.mode,
            "depth_m": round(self.depth_m, 2),
            "tvd_m": round(self.tvd_m, 2),
            "rop_mhr": round(self.rop_mhr, 1),
            "wob_klbf": round(self.wob_klbf, 1),
            "rpm": round(self.rpm, 1),
            "torque_kftlbs": round(self.torque_kftlbs, 2),
            "spp_psi": round(self.spp_psi, 0),
            "flow_in_gpm": round(self.flow_in_gpm, 1),
            "flow_out_gpm": round(self.flow_out_gpm, 1),
            "flow_delta_gpm": round(self.flow_in_gpm - self.flow_out_gpm, 1),
            "pit_volume_bbl": round(self.pit_volume_bbl + self.pit_gain_bbl, 1),
            "pit_gain_bbl": round(self.pit_gain_bbl, 1),
            "mud_weight_ppg": round(self.mud_weight_ppg, 2),
            "ecd_ppg": round(self.ecd_ppg, 2),
            "gas_units": round(self.gas_units, 1),
            "inclination_deg": self.inclination_deg,
            "azimuth_deg": self.azimuth_deg
        }
