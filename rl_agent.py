import gymnasium as gym
from gymnasium import spaces
import numpy as np
import torch

# Try importing stable_baselines3, but handle if missing
try:
    from stable_baselines3 import PPO
except ImportError:
    class PPO:
        def __init__(self, policy, env, verbose=0): pass
        def learn(self, total_timesteps): pass
        def predict(self, obs): return [0], None
        def save(self, path): pass
        @staticmethod
        def load(path): return PPO("MlpPolicy", None)

class BitcoinEnv(gym.Env):
    def __init__(self, transaction_generator, graph_builder, gnn_model):
        super(BitcoinEnv, self).__init__()
        self.generator = transaction_generator
        self.graph_builder = graph_builder
        self.gnn_model = gnn_model
        
        # Action space: 0 (Pass), 1 (Flag as Suspicious)
        self.action_space = spaces.Discrete(2)
        
        # Observation space: 
        # Embedding of Sender (16) + Embedding of Receiver (16) + Amount (1) = 33
        # Assuming embedding_dim = 16
        self.embedding_dim = 16
        self.observation_space = spaces.Box(low=-np.inf, high=np.inf, shape=(self.embedding_dim * 2 + 1,), dtype=np.float32)
        
        self.current_transaction = None
        self.current_step = 0
        self.max_steps = 1000 # Episode length

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.current_step = 0
        self.current_transaction = self.generator.generate_transaction()
        self.graph_builder.update_graph(self.current_transaction)
        return self._get_observation(), {}

    def step(self, action):
        self.current_step += 1
        
        # Calculate Reward
        is_suspicious = self.current_transaction['is_suspicious']
        if action == 1 and is_suspicious:
            reward = 1.0 # True Positive
        elif action == 0 and not is_suspicious:
            reward = 0.1 # True Negative (small reward for keeping flow moving)
        elif action == 1 and not is_suspicious:
            reward = -0.5 # False Positive (annoying the user)
        elif action == 0 and is_suspicious:
            reward = -2.0 # False Negative (missed fraud!)
            
        # Done condition
        done = self.current_step >= self.max_steps
        
        # Get next state
        self.current_transaction = self.generator.generate_transaction()
        self.graph_builder.update_graph(self.current_transaction)
        obs = self._get_observation()
        
        info = {
            'is_suspicious': is_suspicious,
            'pattern': self.current_transaction.get('pattern', 'normal')
        }
        
        return obs, reward, done, False, info

    def _get_observation(self):
        # Run GNN to get embeddings
        data = self.graph_builder.get_pyg_data()
        with torch.no_grad():
            embeddings = self.gnn_model(data.x, data.edge_index)
            
        sender_idx = self.graph_builder.wallet_to_idx[self.current_transaction['sender']]
        receiver_idx = self.graph_builder.wallet_to_idx[self.current_transaction['receiver']]
        
        sender_emb = embeddings[sender_idx].numpy()
        receiver_emb = embeddings[receiver_idx].numpy()
        amount = np.array([self.current_transaction['amount']], dtype=np.float32)
        
        return np.concatenate([sender_emb, receiver_emb, amount])

def create_agent(env):
    model = PPO("MlpPolicy", env, verbose=1)
    return model
