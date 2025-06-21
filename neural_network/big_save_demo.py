# big_demo_save.py

from neural_network.graph import NeuralGraph
from neural_network.persistence import save_graph, save_activations
import random

ng = NeuralGraph()

# Add Input Nodes
inputs = [ng.add_module(f"Input{i+1}", "input") for i in range(3)]
# Add Hidden Layer 1
hidden1 = [ng.add_module(f"Hid1_{i+1}", "hidden") for i in range(4)]
# Add Hidden Layer 2
hidden2 = [ng.add_module(f"Hid2_{i+1}", "hidden") for i in range(4)]
# Add Output Nodes
outputs = [ng.add_module(f"Output{i+1}", "output") for i in range(2)]

# Fully connect: input -> hidden1
for i in inputs:
    for h1 in hidden1:
        ng.connect(i, h1, "forward", weight=round(random.uniform(0.4, 1.0), 2),
                   synapse_type=random.choice(["excitatory", "inhibitory"]))

# Fully connect: hidden1 -> hidden2
for h1 in hidden1:
    for h2 in hidden2:
        ng.connect(h1, h2, "forward", weight=round(random.uniform(0.4, 1.2), 2),
                   synapse_type=random.choice(["excitatory", "inhibitory"]))

# Fully connect: hidden2 -> outputs
for h2 in hidden2:
    for o in outputs:
        ng.connect(h2, o, "forward", weight=round(random.uniform(0.5, 1.5), 2),
                   synapse_type="excitatory")

# Add skip connections for realism (residual)
for i in inputs:
    for o in outputs:
        if random.random() < 0.3:
            ng.connect(i, o, "skip", weight=round(random.uniform(0.2, 0.6), 2),
                       synapse_type="excitatory")

# Add some recurrent/feedback connections (hidden2 -> hidden1)
for h2 in hidden2:
    h1 = random.choice(hidden1)
    ng.connect(h2, h1, "feedback", weight=round(random.uniform(0.1, 0.4), 2),
               synapse_type="inhibitory")

# Optionally: Randomly set some activations
for node in ng.graph.nodes:
    ng.activations[node] = round(random.uniform(0, 1), 2)

# Save
save_graph(ng, "neural_graph.gml")
save_activations(ng, "activations.json")
print("Large neural network saved!")