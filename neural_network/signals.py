from datetime import datetime
import threading

signal_log = []
event_handlers = {}

def broadcast_signal(src, dst, payload, event_type):
    entry = {
        'time': datetime.utcnow().isoformat(),
        'src': src,
        'dst': dst,
        'event_type': event_type,
        'payload': payload,
    }
    signal_log.append(entry)
    print(f"[Signal] {src} --({event_type})--> {dst} : {payload}")
    # Call handlers
    if (dst, event_type) in event_handlers:
        for fn in event_handlers[(dst, event_type)]:
            threading.Thread(target=fn, args=(entry,)).start()

def register_handler(dst, event_type, fn):
    key = (dst, event_type)
    if key not in event_handlers:
        event_handlers[key] = []
    event_handlers[key].append(fn)

def get_signal_log():
    return signal_log

import networkx as nx

def save_graph(neural_graph, path="neural_graph.gml"):
    nx.write_gml(neural_graph.graph, path)
    print(f"[Persistence] Neural graph saved to {path}")

def load_graph(path="neural_graph.gml"):
    G = nx.read_gml(path)
    print(f"[Persistence] Neural graph loaded from {path}")
    return G
