"""Test VCO circuit - Version 2"""
PARAMETERS = {
    "kvco": 2.5e7,
    "iref": 15e-6,
    "vdd": 1.8,
}

def build_circuit(**params):
    """Build a simplified VCO"""
    return {
        "type": "vco",
        "params": params
    }
