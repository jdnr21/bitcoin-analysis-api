import sys
import traceback

try:
    from data_gen import TransactionGenerator
    from graph_engine import GraphBuilder, GNNModel
    from rl_agent import BitcoinEnv, create_agent
    
    print("Step 1: Creating transaction generator...")
    gen = TransactionGenerator(num_wallets=10, suspicious_ratio=0.1)
    
    print("Step 2: Creating graph builder...")
    graph_builder = GraphBuilder(gen.wallets)
    
    print("Step 3: Creating GNN model...")
    gnn_model = GNNModel(num_node_features=2, hidden_channels=32, embedding_dim=16)
    
    print("Step 4: Creating environment...")
    env = BitcoinEnv(gen, graph_builder, gnn_model)
    
    print("Step 5: Resetting environment...")
    obs, _ = env.reset()
    print(f"   Observation shape: {obs.shape}")
    print(f"   Observation sample: {obs[:5]}...")
    
    print("Step 6: Creating PPO agent...")
    model = create_agent(env)
    
    print("Step 7: Making first prediction...")
    action, _states = model.predict(obs)
    print(f"   Action: {action}")
    
    print("Step 8: Taking first step...")
    obs, reward, done, truncated, info = env.step(action)
    print(f"   Reward: {reward}")
    print(f"   Info: {info}")
    
    print("\n✅ All steps completed successfully!")
    
except Exception as e:
    print(f"\n❌ ERROR occurred:")
    print(f"Type: {type(e).__name__}")
    print(f"Message: {str(e)}")
    print("\nFull traceback:")
    traceback.print_exc()
    sys.exit(1)
