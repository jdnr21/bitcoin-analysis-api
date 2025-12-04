import random
import time
import networkx as nx
import numpy as np

class TransactionGenerator:
    def __init__(self, num_wallets=100, suspicious_ratio=0.05):
        self.num_wallets = num_wallets
        self.suspicious_ratio = suspicious_ratio
        self.wallets = [f"wallet_{i}" for i in range(num_wallets)]
        self.graph = nx.DiGraph()
        self.graph.add_nodes_from(self.wallets)
        
        # Initialize some random balances (not strictly tracked for validity in this simple sim, but good for features)
        self.balances = {w: random.uniform(0.1, 10.0) for w in self.wallets}

    def generate_transaction(self):
        """
        Generates a single transaction.
        Returns:
            dict: {
                'sender': str,
                'receiver': str,
                'amount': float,
                'timestamp': float,
                'is_suspicious': bool,
                'pattern': str
            }
        """
        is_suspicious = random.random() < self.suspicious_ratio
        
        if is_suspicious:
            return self._generate_suspicious_transaction()
        else:
            return self._generate_normal_transaction()

    def _generate_normal_transaction(self):
        sender = random.choice(self.wallets)
        receiver = random.choice(self.wallets)
        while sender == receiver:
            receiver = random.choice(self.wallets)
            
        amount = random.uniform(0.001, 1.0)
        timestamp = time.time()
        
        return {
            'sender': sender,
            'receiver': receiver,
            'amount': amount,
            'timestamp': timestamp,
            'is_suspicious': False,
            'pattern': 'normal'
        }

    def _generate_suspicious_transaction(self):
        pattern = random.choice(['structuring', 'layering'])
        
        if pattern == 'structuring':
            # Structuring: Multiple small transactions to the same receiver
            # We'll just return one of them here, but in a real sim we might burst them.
            # For this step-by-step sim, we'll just mark it.
            sender = random.choice(self.wallets)
            receiver = random.choice(self.wallets)
            while sender == receiver:
                receiver = random.choice(self.wallets)
            
            # Structuring usually implies amounts just below a threshold (e.g., 10k). 
            # Let's say our threshold is 1.0 BTC for this toy example.
            amount = random.uniform(0.9, 0.99) 
            
            return {
                'sender': sender,
                'receiver': receiver,
                'amount': amount,
                'timestamp': time.time(),
                'is_suspicious': True,
                'pattern': 'structuring'
            }
            
        elif pattern == 'layering':
            # Layering: Moving money through many accounts.
            # We simulate a "hop" here.
            sender = random.choice(self.wallets)
            receiver = random.choice(self.wallets)
            while sender == receiver:
                receiver = random.choice(self.wallets)
                
            amount = random.uniform(2.0, 5.0) # Larger amounts moved fast
            
            return {
                'sender': sender,
                'receiver': receiver,
                'amount': amount,
                'timestamp': time.time(),
                'is_suspicious': True,
                'pattern': 'layering'
            }
        
        return self._generate_normal_transaction()

if __name__ == "__main__":
    # Test the generator
    gen = TransactionGenerator()
    print("Generating 5 sample transactions:")
    for _ in range(5):
        print(gen.generate_transaction())
