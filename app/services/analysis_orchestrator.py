"""
Analysis Orchestrator: Manages DC, AC, and Transient analyses with proper sequencing
- DC operating point analysis with DC loads
- AC small-signal analysis with DC bias point
- Transient analysis with pulse loads
"""
import os
from pathlib import Path
from typing import Dict, Any, Tuple, List


class AnalysisOrchestrator:
    """Orchestrate separate, properly-sequenced circuit analyses"""
    
    @staticmethod
    def generate_dc_netlist(
        process_id: str,
        circuit_name: str,
        parameters: Dict[str, Any],
        output_dir: Path = Path("data/designs")
    ) -> str:
        """Generate DC operating point netlist with DC loads"""
        output_dir.mkdir(parents=True, exist_ok=True)
        netlist_path = output_dir / f"{process_id}_dc.spice"
        
        with open(netlist_path, "w") as f:
            f.write(f"* DC Operating Point Analysis for {circuit_name}\n")
            f.write(f"* Process ID: {process_id}\n")
            f.write("* Purpose: Establish true DC bias point before AC/transient\n")
            f.write(".title DC Operating Point\n\n")
            
            # Library includes
            f.write(".include /opt/open_pdks/sky130/sky130A/libs.tech/ngspice/sky130.lib.spice\n\n")
            
            # Parameters from design
            f.write("* Design Parameters\n")
            for k, v in parameters.items():
                f.write(f".param {k}={v}\n")
            
            # DC power supply
            f.write("\n* DC Power Supplies\n")
            f.write("VDD vdd 0 DC 1.8\n")
            f.write("VIN vin 0 DC 1.0\n")
            
            # DC load (resistive, for quiescent operating point)
            f.write("\n* DC Load (Resistive for Quiescent Point)\n")
            f.write("RLoad vout 0 100k\n")
            
            # Minimal placeholder circuit
            f.write("\n* Circuit Stub (user provides actual netlist)\n")
            f.write("* Replace with actual circuit implementation\n")
            f.write("M1 vout vin vdd vdd sky130_fd_pr__pfet_01v8 W=10u L=1u\n")
            f.write("M2 vout vin 0 0 sky130_fd_pr__nfet_01v8 W=5u L=1u\n")
            
            # Operating point analysis
            f.write("\n* Analysis\n")
            f.write(".op\n")
            f.write(".print dc v(vdd) v(vout) v(vin) i(VDD)\n")
            f.write(".end\n")
        
        return str(netlist_path)
    
    @staticmethod
    def generate_ac_netlist(
        process_id: str,
        circuit_name: str,
        parameters: Dict[str, Any],
        dc_bias_point: Dict[str, float],
        output_dir: Path = Path("data/designs")
    ) -> str:
        """Generate AC small-signal analysis netlist
        
        Assumes DC bias point has been established; uses DC sources
        to set the bias, then sweeps AC small signal
        """
        output_dir.mkdir(parents=True, exist_ok=True)
        netlist_path = output_dir / f"{process_id}_ac.spice"
        
        with open(netlist_path, "w") as f:
            f.write(f"* AC Small-Signal Analysis for {circuit_name}\n")
            f.write(f"* Process ID: {process_id}\n")
            f.write("* Purpose: Frequency response from established DC bias point\n")
            f.write(".title AC Analysis\n\n")
            
            # Library includes
            f.write(".include /opt/open_pdks/sky130/sky130A/libs.tech/ngspice/sky130.lib.spice\n\n")
            
            # Parameters
            f.write("* Design Parameters\n")
            for k, v in parameters.items():
                f.write(f".param {k}={v}\n")
            
            # DC + AC sources for bias sweep
            f.write("\n* Power Supplies (DC bias + AC sweep)\n")
            f.write("VDD vdd 0 DC 1.8\n")
            f.write("VIN vin 0 DC 1.0 AC 0.01\n")  # 10mV AC input
            
            # DC load (for proper biasing)
            f.write("\n* DC Load\n")
            f.write("RLoad vout 0 100k\n")
            
            # Minimal placeholder circuit
            f.write("\n* Circuit Stub (user provides actual netlist)\n")
            f.write("M1 vout vin vdd vdd sky130_fd_pr__pfet_01v8 W=10u L=1u\n")
            f.write("M2 vout vin 0 0 sky130_fd_pr__nfet_01v8 W=5u L=1u\n")
            
            # AC analysis
            f.write("\n* Analysis: Frequency sweep from 100Hz to 100MHz\n")
            f.write(".ac dec 50 100Hz 100MHz\n")
            f.write(".print ac vdb(vout) vp(vout) cph(vout)\n")
            f.write(".end\n")
        
        return str(netlist_path)
    
    @staticmethod
    def generate_transient_netlist(
        process_id: str,
        circuit_name: str,
        parameters: Dict[str, Any],
        output_dir: Path = Path("data/designs")
    ) -> str:
        """Generate Transient analysis netlist with pulse load"""
        output_dir.mkdir(parents=True, exist_ok=True)
        netlist_path = output_dir / f"{process_id}_tran.spice"
        
        with open(netlist_path, "w") as f:
            f.write(f"* Transient Analysis for {circuit_name}\n")
            f.write(f"* Process ID: {process_id}\n")
            f.write("* Purpose: Time-domain response to load step and settling\n")
            f.write(".title Transient Analysis\n\n")
            
            # Library includes
            f.write(".include /opt/open_pdks/sky130/sky130A/libs.tech/ngspice/sky130.lib.spice\n\n")
            
            # Parameters
            f.write("* Design Parameters\n")
            for k, v in parameters.items():
                f.write(f".param {k}={v}\n")
            
            # Power supplies
            f.write("\n* Power Supplies\n")
            f.write("VDD vdd 0 DC 1.8\n")
            f.write("VIN vin 0 DC 1.0\n")
            
            # Pulse load: 0mA -> 50mA at t=1us, settling window 2us-10us
            f.write("\n* Pulse Load (for transient response)\n")
            f.write("RLoad vout 0 PULSE(100k 20k 1us 1ns 1ns 4us 8us)\n")
            f.write("* Equivalent current source: 0mA (100k) -> 90mA (20k) at t=1us\n")
            
            # Minimal placeholder circuit
            f.write("\n* Circuit Stub (user provides actual netlist)\n")
            f.write("M1 vout vin vdd vdd sky130_fd_pr__pfet_01v8 W=10u L=1u\n")
            f.write("M2 vout vin 0 0 sky130_fd_pr__nfet_01v8 W=5u L=1u\n")
            
            # Transient analysis: settle for 2us, load step at 1us, observe to 10us
            f.write("\n* Analysis: Transient 0-10us with 10ns resolution\n")
            f.write(".tran 0 10us 0 10ns\n")
            f.write(".print tran v(vout) v(vdd) v(vin) i(VDD)\n")
            f.write(".end\n")
        
        return str(netlist_path)
    
    @staticmethod
    def create_analysis_sequence(
        process_id: str,
        circuit_name: str,
        parameters: Dict[str, Any],
        output_dir: Path = Path("data/designs")
    ) -> Dict[str, str]:
        """Create all three analysis netlists in proper sequence
        
        Returns dict: {"dc": path, "ac": path, "transient": path}
        """
        dc_path = AnalysisOrchestrator.generate_dc_netlist(
            process_id, circuit_name, parameters, output_dir
        )
        
        # In a real scenario, parse DC results for bias point
        dc_bias = {"vout": 0.9, "vin": 1.0, "vdd": 1.8}
        
        ac_path = AnalysisOrchestrator.generate_ac_netlist(
            process_id, circuit_name, parameters, dc_bias, output_dir
        )
        
        transient_path = AnalysisOrchestrator.generate_transient_netlist(
            process_id, circuit_name, parameters, output_dir
        )
        
        return {
            "dc": dc_path,
            "ac": ac_path,
            "transient": transient_path,
            "sequence": ["dc", "ac", "transient"]
        }


def get_circuit_type_from_filename(filename: str) -> str:
    """Infer circuit type from filename"""
    filename_lower = filename.lower()
    if "ldo" in filename_lower:
        return "ldo"
    elif "vco" in filename_lower:
        return "vco"
    elif "mirror" in filename_lower:
        return "current_mirror"
    elif "opamp" in filename_lower:
        return "opamp"
    elif "bandgap" in filename_lower:
        return "bandgap"
    else:
        return "unknown"
