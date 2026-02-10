"""VCO with separate analyses"""
PARAMETERS = {"kvco": 2e7, "iref": 10e-6}
def build_circuit(**p): return {"type": "vco"}
