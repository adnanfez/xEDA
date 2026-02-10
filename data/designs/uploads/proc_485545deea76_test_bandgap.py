"""Bandgap Reference Circuit"""  
PARAMETERS = {"vref": 1.2, "tc": 50e-6}
def build_circuit(**p): return {"type": "bandgap"}
