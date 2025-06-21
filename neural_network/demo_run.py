import numpy as np
from neural_network.graph import NeuralGraph
from neural_network.visualize import plot_graph
from neural_network.learning import hebbian_learning, reward_modulation, decay_edges

def generate_complex_neural_graph():
    ng = NeuralGraph()
    input_layer = ["Input_1", "Input_2", "Input_3"]
    hidden_layer1 = ["Hidden1_1", "Hidden1_2", "Hidden1_3", "Hidden1_4"]
    hidden_layer2 = ["Hidden2_1", "Hidden2_2", "Hidden2_3"]
    output_layer = ["Output_1", "Output_2"]
    id_to_node = {}

    def add_layer_nodes(layer_ids, layer_idx, node_type):
        for node_id in layer_ids:
            meta = {
                "layer": layer_idx,
                "activation_function": "relu" if node_type != "output" else "softmax",
                "bias": np.round(np.random.uniform(-1, 1), 3)
            }
            internal_id = ng.add_module(name=node_id, module_type=node_type, meta=meta)
            id_to_node[node_id] = internal_id

    add_layer_nodes(input_layer, 0, "input")
    add_layer_nodes(hidden_layer1, 1, "hidden")
    add_layer_nodes(hidden_layer2, 2, "hidden")
    add_layer_nodes(output_layer, 3, "output")

    for src in input_layer:
        for dst in hidden_layer1:
            ng.connect(
                id_to_node[src],
                id_to_node[dst],
                event_type="signal",
                weight=np.round(np.random.uniform(0.1, 1.0), 3),
                synapse_type="excitatory"
            )

    for src in hidden_layer1:
        for dst in hidden_layer2:
            syn_type = "excitatory" if np.random.rand() > 0.3 else "inhibitory"
            ng.connect(
                id_to_node[src],
                id_to_node[dst],
                event_type="signal",
                weight=np.round(np.random.uniform(0.05, 0.9), 3),
                synapse_type=syn_type
            )

    for src in hidden_layer2:
        for dst in output_layer:
            ng.connect(
                id_to_node[src],
                id_to_node[dst],
                event_type="signal",
                weight=np.round(np.random.uniform(0.3, 1.2), 3),
                synapse_type="excitatory"
            )

    ng.connect(
        id_to_node["Hidden2_1"], id_to_node["Hidden2_2"], event_type="recurrent", weight=0.6, synapse_type="excitatory"
    )
    ng.connect(
        id_to_node["Hidden2_2"], id_to_node["Hidden2_1"], event_type="recurrent", weight=0.4, synapse_type="excitatory"
    )

    # Random initial activations
    for node in input_layer:
        ng.set_activation(id_to_node[node], np.random.rand())

    return ng

if __name__ == "__main__":
    ng = generate_complex_neural_graph()
    plot_graph(ng)
    print("==> Propagating activity...")
    ng.propagate_activity(steps=3)
    print("==> Applying Hebbian learning...")
    hebbian_learning(ng)
    print("==> Reward modulation...")
    reward_modulation(ng, reward_signal=1.0)
    print("==> Edge decay (synaptic pruning)...")
    decay_edges(ng, decay_rate=0.08)
    print("==> Saving to JSON...")
    ng.save_json("dante_complex_neural_graph.json")
