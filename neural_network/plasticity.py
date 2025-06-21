def decay_edges(neural_graph, decay_rate=0.01, min_weight=0.05):
    """
    Decay edge weights to simulate synaptic pruning (use after activity cycles).
    Removes edges whose weights fall below `min_weight`.
    """
    for src, dst, data in list(neural_graph.edges(data=True)):
        old_weight = data.get('weight', 1.0)
        new_weight = old_weight * (1 - decay_rate)
        data['weight'] = new_weight
        if new_weight < min_weight:
            print(f"[Plasticity] Pruning edge {src} -> {dst} (weight dropped from {old_weight:.4f} to {new_weight:.4f})")
            neural_graph.remove_edge(src, dst)
        else:
            print(f"[Plasticity] Decayed edge {src} -> {dst}: {old_weight:.4f} -> {new_weight:.4f}")

def strengthen_connection(neural_graph, src, dst, amount=0.1, cap=10.0):
    """
    Strengthen an existing connection by `amount`, capped at `cap`.
    """
    if neural_graph.has_edge(src, dst):
        current_weight = neural_graph[src][dst].get('weight', 1.0)
        new_weight = min(current_weight + amount, cap)
        neural_graph[src][dst]['weight'] = new_weight
        print(f"[Plasticity] Strengthened edge {src} -> {dst}: {current_weight:.4f} -> {new_weight:.4f}")

def hebbian_learning(neural_graph, activations, learning_rate=0.05):
    """
    Hebbian learning rule:
    Increase weights between nodes active above threshold.
    """
    threshold = 0.6
    for src, dst in neural_graph.edges():
        src_act = activations.get(src, 0)
        dst_act = activations.get(dst, 0)
        if src_act > threshold and dst_act > threshold:
            old_weight = neural_graph[src][dst].get('weight', 1.0)
            new_weight = old_weight + learning_rate
            neural_graph[src][dst]['weight'] = new_weight
            print(f"[Hebbian] Strengthened edge {src} -> {dst}: {old_weight:.4f} -> {new_weight:.4f}")
