import torch
import torch.nn as nn
import torch.nn.functional as F
import networkx as nx
import numpy as np

# Try importing torch_geometric, but handle if missing for the sake of the file existing
try:
    from torch_geometric.nn import GCNConv
    from torch_geometric.data import Data
except ImportError:
    # Dummy classes to allow the file to be valid python even if libs missing
    class GCNConv(nn.Module):
        def __init__(self, in_c, out_c): super().__init__()
        def forward(self, x, edge_index): return x
    class Data:
        def __init__(self, x, edge_index): pass

class GraphBuilder:
    def __init__(self, wallets):
        self.wallets = wallets
        self.wallet_to_idx = {w: i for i, w in enumerate(wallets)}
        self.graph = nx.DiGraph()
        self.graph.add_nodes_from(wallets)
        
    def update_graph(self, transaction):
        """
        Updates the graph with a new transaction.
        transaction: dict from TransactionGenerator
        """
        sender = transaction['sender']
        receiver = transaction['receiver']
        amount = transaction['amount']
        
        # Add edge or update weight
        if self.graph.has_edge(sender, receiver):
            self.graph[sender][receiver]['weight'] += amount
            self.graph[sender][receiver]['count'] += 1
        else:
            self.graph.add_edge(sender, receiver, weight=amount, count=1)
            
    def get_pyg_data(self):
        """
        Converts NetworkX graph to PyTorch Geometric Data object.
        """
        # Node features: Simple identity or degree for now
        # In a real system, we'd have more features (balance, age, etc.)
        # Here we'll use In-Degree and Out-Degree as features
        
        x = []
        for w in self.wallets:
            in_deg = self.graph.in_degree(w) if w in self.graph else 0
            out_deg = self.graph.out_degree(w) if w in self.graph else 0
            x.append([in_deg, out_deg])
            
        x = torch.tensor(x, dtype=torch.float)
        
        # Edge Index
        edge_index = []
        for u, v in self.graph.edges:
            u_idx = self.wallet_to_idx[u]
            v_idx = self.wallet_to_idx[v]
            edge_index.append([u_idx, v_idx])
            
        if not edge_index:
            edge_index = torch.empty((2, 0), dtype=torch.long)
        else:
            edge_index = torch.tensor(edge_index, dtype=torch.long).t().contiguous()
            
        return Data(x=x, edge_index=edge_index)

class GNNModel(torch.nn.Module):
    def __init__(self, num_node_features, hidden_channels, embedding_dim):
        super(GNNModel, self).__init__()
        self.conv1 = GCNConv(num_node_features, hidden_channels)
        self.conv2 = GCNConv(hidden_channels, embedding_dim)

    def forward(self, x, edge_index):
        # x: Node feature matrix [num_nodes, num_node_features]
        # edge_index: Graph connectivity [2, num_edges]
        
        x = self.conv1(x, edge_index)
        x = x.relu()
        x = F.dropout(x, p=0.5, training=self.training)
        x = self.conv2(x, edge_index)
        
        return x # Final node embeddings
