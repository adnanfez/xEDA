"""LDO Regulator with separate load profiles"""
PARAMETERS = {
    "w_pass": 500.0,
    "l_pass": 0.5,
    "c_load_pf": 100.0,
    "r1": 10e3,
    "r2": 5e3,
}

def build_circuit(**p):
    return {"type": "ldo", "config": p}
