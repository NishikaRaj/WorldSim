
import wntr


def build_network():
    """
    Construct and return a fresh WorldSim water distribution network.
    """

    # Create network
    wn = wntr.network.WaterNetworkModel()

    # Add water source
    wn.add_reservoir(
        name="R1",
        base_head=100
    )

    # Add junctions
    wn.add_junction("J1", base_demand=0.005, elevation=10)
    wn.add_junction("J2", base_demand=0.004, elevation=12)
    wn.add_junction("J3", base_demand=0.006, elevation=15)
    wn.add_junction("J4", base_demand=0.003, elevation=11)

    # Add pipes
    wn.add_pipe("P1", "R1", "J1",
                length=500, diameter=0.3, roughness=100)

    wn.add_pipe("P2", "J1", "J2",
                length=300, diameter=0.2, roughness=100)

    wn.add_pipe("P3", "J1", "J3",
                length=400, diameter=0.2, roughness=100)

    wn.add_pipe("P4", "J2", "J4",
                length=250, diameter=0.15, roughness=100)

    wn.add_pipe("P5", "J3", "J4",
                length=350, diameter=0.15, roughness=100)

    # Configure hydraulic simulation
    wn.options.time.duration = 0
    wn.options.hydraulic.demand_model = "DDA"

    return wn
