"""Op-Amp for optimization test"""
PARAMETERS = {"gm": 100e-6, "ibias": 5e-6}
def build_circuit(**p): return {"type": "opamp"}
