#---------GRAPH--------#

class Graph:
    def __init__(self):
        self.adj_list = {}

    def add_vertex(self, vertex):
        if vertex not in self.adj_list:
            self.adj_list[vertex] = []

    def add_edge(self, v1, v2):
        # Ensure both vertices exist in the graph
        self.add_vertex(v1)
        self.add_vertex(v2)
        # Add undirected edge;
        if v2 not in self.adj_list[v1]:
            self.adj_list[v1].append(v2)
        if v1 not in self.adj_list[v2]:
            self.adj_list[v2].append(v1)

    def display(self):
        for vertex, neighbors in self.adj_list.items():
            print(f"{vertex} -> {neighbors}")


# Example usage
g = Graph()
g.add_edge("A", "B")
g.add_edge("A", "C")
g.add_edge("B", "D")
g.add_edge("C", "D")
g.add_edge("A","F")
g.display()

from collections import deque

def build(n,edge):
    adj = [[]for i in range(n)]
    for u,v in edge:
        adj[u].append(v)
        adj[v].append(u)
    return adj

def connected_components (n,adj):
    visited = [False]*n
    component = []

    for s in range(n):
        if visited(s):
            continue
        comp = []
        q = deque([s])
        visited[s] = True

        while q :
            u=q.popleft()
            comp.append(u)


            for v in adj[u]:
                if v in adj [u]: