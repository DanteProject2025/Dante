def consolidate_memory(graph, activations, threshold=0.7, boost_factor=0.2):
    """
    Strengthen edges between highly active nodes, simulating memory consolidation.
    """
    for u, v, data in graph.edges(data=True):
        if activations.get(u, 0) > threshold and activations.get(v, 0) > threshold:
            data['weight'] = min(data.get('weight', 1.0) + boost_factor, 10.0)
