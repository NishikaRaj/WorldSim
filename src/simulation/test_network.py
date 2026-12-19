
from build_network import build_network

# Create two independent networks
network_1 = build_network()
network_2 = build_network()

print("NETWORK 1")
print("Junctions:", network_1.junction_name_list)
print("Pipes:", network_1.pipe_name_list)

print("\nNETWORK 2")
print("Junctions:", network_2.junction_name_list)
print("Pipes:", network_2.pipe_name_list)

# Introduce a leak only in network 2
network_2.get_node("J3").emitter_coefficient = 0.0001

print("\nNETWORK INDEPENDENCE CHECK")

print(
    "Network 1 J3 emitter:",
    network_1.get_node("J3").emitter_coefficient
)

print(
    "Network 2 J3 emitter:",
    network_2.get_node("J3").emitter_coefficient
)
