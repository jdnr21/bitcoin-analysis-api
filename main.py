import time
from data_gen import TransactionGenerator
from graph_engine import GraphBuilder, GNNModel
from rl_agent import BitcoinEnv, create_agent

def main():
    print("Initializing Bitcoin Transaction Analysis System...", flush=True)
    
    # 1. Setup Data Generator
    num_wallets = 50
    print(f"Creating {num_wallets} synthetic wallets...", flush=True)
    gen = TransactionGenerator(num_wallets=num_wallets, suspicious_ratio=0.1)
    
    # 2. Setup Graph Engine
    print("Initializing Graph Engine...", flush=True)
    graph_builder = GraphBuilder(gen.wallets)
    
    # 3. Setup GNN Model
    # Features: [in_degree, out_degree] = 2
    # Hidden: 32
    # Embedding: 16
    print("Initializing GNN Model...", flush=True)
    gnn_model = GNNModel(num_node_features=2, hidden_channels=32, embedding_dim=16)
    
    # 4. Setup RL Environment
    print("Setting up RL Environment...", flush=True)
    env = BitcoinEnv(gen, graph_builder, gnn_model)
    
    # 5. Create Agent
    print("Creating RL Agent (PPO)...", flush=True)
    model = create_agent(env)
    
    # 6. Training Loop
    print("\nStarting Simulation & Training...", flush=True)
    print("-" * 50, flush=True)
    
    obs, _ = env.reset()
    total_reward = 0
    
    for i in range(100): # Run for 100 steps
        action, _states = model.predict(obs)
        obs, reward, done, truncated, info = env.step(action)
        
        total_reward += reward
        
        # Display Status
        is_suspicious = info['is_suspicious']
        pattern = info['pattern']
        action_str = "FLAGGED" if action == 1 else "PASSED"
        
        # Color output if possible (using simple markers)
        status_marker = "[!]" if is_suspicious else "[ ]"
        match_marker = "CORRECT" if (action == 1 and is_suspicious) or (action == 0 and not is_suspicious) else "WRONG"
        
        print(f"Step {i+1:03d} | {status_marker} Tx Type: {pattern:12s} | Agent Action: {action_str:8s} | Result: {match_marker} | Reward: {reward:.1f}", flush=True)
        
        if done:
            obs, _ = env.reset()
            
    print("-" * 50, flush=True)
    print(f"Simulation Complete. Total Reward: {total_reward:.1f}", flush=True)

if __name__ == "__main__":
    main()
