import networkx as nx

# ========= Configuration =========
INPUT_FILE = "email-Eu-core.txt"
OUTPUT_FILE = "email-Eu-core-hypergraph.txt"
MAX_NODES = 9         # Number of nodes in the hypergraph <= 9
MIN_NODES = 6         # Avoid very small samples so some structure is retained
MIN_HYPEREDGE_SIZE = 2  # Hyperedges contain at least this many nodes

# ========= Step 1: Load the original network =========
def load_email_graph(path):
    G = nx.Graph()
    with open(path, "r") as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            u, v = line.strip().split()
            G.add_edge(int(u), int(v))
    return G

G = load_email_graph(INPUT_FILE)
print(f"Loaded graph with {G.number_of_nodes()} nodes and {G.number_of_edges()} edges.")

# ========= Step 2: Select a small ego subgraph =========
def choose_small_ego_subgraph(G, min_nodes=MIN_NODES, max_nodes=MAX_NODES):
    # Sort nodes by degree in descending order and prefer representative nodes
    nodes_by_degree = sorted(G.degree, key=lambda x: x[1], reverse=True)
    
    # Try to find an ego network whose size is within [min_nodes, max_nodes]
    for node, deg in nodes_by_degree:
        ego = nx.ego_graph(G, node, radius=1)  # Node plus neighbors
        ego_nodes = list(ego.nodes())
        if min_nodes <= len(ego_nodes) <= max_nodes:
            return ego

    # If none is found, trim the ego network of the highest-degree node
    print("No ego-network in desired size range, fallback to trimming the highest-degree ego.")
    node, _ = nodes_by_degree[0]
    ego = nx.ego_graph(G, node, radius=1)
    ego_nodes = list(ego.nodes())

    if len(ego_nodes) > max_nodes:
        # Keep the center node plus the top (max_nodes - 1) neighbors by degree
        neighbors = [n for n in ego_nodes if n != node]
        neighbors_sorted = sorted(neighbors, key=lambda x: G.degree[x], reverse=True)
        selected = [node] + neighbors_sorted[:max_nodes - 1]
        ego = G.subgraph(selected).copy()

    return ego

H = choose_small_ego_subgraph(G)
print(f"Selected subgraph with {H.number_of_nodes()} nodes and {H.number_of_edges()} edges.")
print("Nodes in subgraph:", sorted(H.nodes()))

# ========= Step 3: Build hyperedges from the subgraph based on cliques =========
def build_hyperedges_from_cliques(H, min_size=MIN_HYPEREDGE_SIZE):
    cliques = list(nx.find_cliques(H))
    hyperedges = set()
    for clique in cliques:
        if len(clique) >= min_size:
            hyperedges.add(tuple(sorted(clique)))
    return sorted(hyperedges, key=lambda x: (len(x), x))

hyperedges = build_hyperedges_from_cliques(H)
print(f"Found {len(hyperedges)} hyperedges (cliques of size >= {MIN_HYPEREDGE_SIZE}).")

# If no clique is found, construct small hyperedges from high-degree nodes
if not hyperedges:
    print("No cliques of size >= 3 found, constructing hyperedges from high-degree nodes.")
    nodes_sorted = sorted(H.nodes(), key=lambda x: H.degree[x], reverse=True)
    # Construct several size-3 hyperedges with a sliding window
    for i in range(0, min(len(nodes_sorted) - 2, 3)):
        he = tuple(sorted(nodes_sorted[i:i+3]))
        hyperedges.append(he)

# ========= Step 4: Write the hypergraph to file =========
def write_hypergraph(output_path, H, hyperedges):
    """
    Write the extracted hypergraph to file and remap original node IDs to consecutive IDs starting from 1.
    Output format:
        First line: all new node IDs (1, 2, ..., n).
        Each following line: hyperedge ID plus the corresponding new node IDs.
    """

    # 1. Build the node renumbering map: old ID -> new ID
    node_list = sorted(H.nodes())
    id_map = {old_id: new_id for new_id, old_id in enumerate(node_list, start=1)}

    # 2. Write the file
    with open(output_path, "w") as f:
        # Write the node set with new IDs
        f.write(" ".join(str(id_map[n]) for n in node_list) + "\n")

        # Write hyperedges after replacing node IDs with new IDs
        for idx, he in enumerate(hyperedges, start=1):
            mapped_nodes = [str(id_map[n]) for n in he]
            line = [str(idx)] + mapped_nodes
            f.write(" ".join(line) + "\n")

    print(f"Hypergraph written to {output_path}")
    print("Node mapping (old -> new):", id_map)

write_hypergraph(OUTPUT_FILE, H, hyperedges)
print(f"Hypergraph written to {OUTPUT_FILE}")




"""
cliques of size >=2:
# Hypergraph extracted from email-Eu-core
# Nodes:
# 5 62 82 106 107 118 160 279 333
# Hyperedges: one per line: id node1 node2 ...
1 118 279
2 5 82 106 279
3 5 82 279 333
4 62 82 106 107 279
5 62 82 107 279 333
6 82 106 107 160 279
7 82 107 160 279 333

cliques of size >=3:
# Hypergraph extracted from email-Eu-core
# Nodes:
# 5 62 82 106 107 118 160 279 333
# Hyperedges: one per line: id node1 node2 ...
1 5 82 106 279
2 5 82 279 333
3 62 82 106 107 279
4 62 82 107 279 333
5 82 106 107 160 279
6 82 107 160 279 333


"""