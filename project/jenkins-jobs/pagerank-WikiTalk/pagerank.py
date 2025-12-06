import sys
import networkx as nx
from timeit import default_timer as timer
import os

# main

# input format: each line in the input file contains two integers u and v, 
# separated by a whitespace (space, tab etc.); there is a directed edge 
# from u to v in the graph
edgelist_filepath = sys.argv[1]
output_filepath = "pagerank_" + str(sys.argv[1])

graph = nx.DiGraph()

with open(edgelist_filepath, 'r') as input_file:
    for line in input_file:
        line = line.strip(' \t\n\r')
        if "#" in line:
            continue
        # print(line)
        s = line.split()[0].strip(' \t\n\r')
        t = line.split()[1].strip(' \t\n\r')
        graph.add_edge(int(s), int(t))

print("#Vertices: " + str(graph.number_of_nodes()))
print("#Edges: " + str(graph.number_of_edges()))

# sys.exit()

# not implemented for directed type
# print("Is Connected: " + str(nx.is_connected(graph))) 

vertex_count = int(graph.number_of_nodes())

vertex_init_rank = dict()

for vertex in list(graph.nodes()):
    # vertex_init_rank[vertex] = 1.0
    vertex_init_rank[vertex] = 1 / vertex_count

# print(vertex_init_rank[10])	 

print("PageRank ... ")

start_time = timer()

pageranks = nx.pagerank(graph, alpha=0.85, nstart=vertex_init_rank, max_iter=10, tol=1e-03)

end_time = timer()
elapsed_time = end_time - start_time
print("PageRank computation time: " + str(elapsed_time) + " seconds")

print("\nvertex pagerank")
tmp_vertex_count = 0
for k, v in pageranks.items():
    print(str(k) + " " + str(v))
    tmp_vertex_count = tmp_vertex_count + 1
    if tmp_vertex_count >= 10:
        break
print("...\n")

print("Write output ... ")

# Ensure the output directory exists
output_dir = os.path.dirname(output_filepath)
if output_dir and not os.path.exists(output_dir):
    os.makedirs(output_dir, exist_ok=True)

# Write the output file
with open(output_filepath, "w") as file:
    for k, v in pageranks.items():
        file.write(str(k) + " " + str(v) + "\n")

print("Done.")

sys.exit()
