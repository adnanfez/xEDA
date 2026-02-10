"""Current Mirror Circuit - Version 3"""
PARAMETERS = {
    "wm": 5.0,
    "lm": 0.5,
    "iref": 20e-6,
}

def build_circuit(**params):
    """Build current mirror"""
    return {"type": "current_mirror", "params": params}
