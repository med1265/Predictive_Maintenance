import joblib
import os

from skfuzzy import control as ctrl

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

FUZZY_PATH = os.path.join(
    BASE_DIR,
    "models",
    "fuzzy_maintenance_system.pkl"
)

# Chargement du système flou
maintenance_ctrl = joblib.load(FUZZY_PATH)


def calculate_maintenance_priority(
    failure_probability,
    tool_wear,
    overheating
):

    simulation = ctrl.ControlSystemSimulation(
        maintenance_ctrl
    )

    simulation.input["failure_probability"] = float(
        failure_probability
    )

    simulation.input["tool_wear"] = float(
        tool_wear
    )

    simulation.input["overheating"] = float(
        overheating
    )

    simulation.compute()

    priority = simulation.output[
        "maintenance_priority"
    ]

    return float(priority)