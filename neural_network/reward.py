def apply_reward_modulation(graph, activations, reward_signal, mod_factor=0.5):
    """
    Modulate activations and synaptic weights based on reward signals.
    """
    for node in activations:
        activations[node] *= 1 + reward_signal * mod_factor
        activations[node] = min(activations[node], 1.0)

    for u, v, data in graph.edges(data=True):
        if reward_signal > 0.5:
            data['weight'] = min(data.get('weight', 1.0) + reward_signal * mod_factor, 10.0)
