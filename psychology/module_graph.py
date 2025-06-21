# psychology/module_graph.py
import networkx as nx

class ModuleGraph:
    def __init__(self):
        self.graph = nx.DiGraph()
        self.modules = {}

    def add_module(self, name, module_obj):
        self.modules[name] = module_obj
        self.graph.add_node(name)

    def connect(self, src, dst, weight=1.0, edge_type='excite'):
        self.graph.add_edge(src, dst, weight=weight, type=edge_type)

    def propagate(self, src, event, data=None):
        """Send an event from src node through the network."""
        for dst in self.graph.successors(src):
            edge = self.graph[src][dst]
            mod = self.modules[dst]
            # You could add advanced logic here for weighted/inhibitory signals.
            mod.receive_event(event, data, weight=edge.get('weight', 1.0))

    def get_connections(self):
        return list(self.graph.edges(data=True))

    def update_weight(self, src, dst, new_weight):
        if self.graph.has_edge(src, dst):
            self.graph[src][dst]['weight'] = new_weight
