from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
from datetime import datetime

from data_gen import TransactionGenerator
from graph_engine import GraphBuilder, GNNModel
from rl_agent import BitcoinEnv, create_agent

# Initialize FastAPI app
app = FastAPI(
    title="Bitcoin Transaction Analysis API",
    description="Real-time Bitcoin transaction analysis using GNN and RL",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response Models
class Transaction(BaseModel):
    sender: str
    receiver: str
    amount: float

class AnalysisResult(BaseModel):
    sender: str
    receiver: str
    amount: float
    is_suspicious: bool
    pattern: str
    action: str
    confidence: float
    risk_score: float
    timestamp: str

class SystemStats(BaseModel):
    total_wallets: int
    total_transactions: int
    suspicious_count: int
    normal_count: int
    accuracy: float
    avg_risk_score: float

class GraphData(BaseModel):
    nodes: List[dict]
    edges: List[dict]

# Global state
class AnalysisSystem:
    def __init__(self):
        print("Initializing Bitcoin Transaction Analysis System...", flush=True)
        self.num_wallets = 50
        self.gen = TransactionGenerator(num_wallets=self.num_wallets, suspicious_ratio=0.1)
        self.graph_builder = GraphBuilder(self.gen.wallets)
        self.gnn_model = GNNModel(num_node_features=2, hidden_channels=32, embedding_dim=16)
        self.env = BitcoinEnv(self.gen, self.graph_builder, self.gnn_model)
        self.model = create_agent(self.env)
        
        # Statistics
        self.total_analyzed = 0
        self.suspicious_detected = 0
        self.normal_detected = 0
        self.correct_predictions = 0
        self.total_risk_score = 0.0
        
        # Initialize environment
        self.current_obs, _ = self.env.reset()
        print("System initialized successfully!", flush=True)
    
    def analyze_transaction(self, sender: str, receiver: str, amount: float) -> AnalysisResult:
        """Analyze a single transaction"""
        # Create transaction dict
        tx = {
            'sender': sender,
            'receiver': receiver,
            'amount': amount,
            'timestamp': datetime.now().timestamp()
        }
        
        # Add to graph
        self.graph_builder.update_graph(tx)
        
        # Get prediction from model
        action, _states = self.model.predict(self.current_obs)
        
        # Generate next state (for continuous monitoring)
        next_tx = self.gen.generate_transaction()
        self.graph_builder.update_graph(next_tx)
        self.current_obs = self.env._get_observation()
        
        # Determine result
        is_suspicious = action == 1
        pattern = "suspicious" if is_suspicious else "normal"
        action_str = "FLAGGED" if action == 1 else "PASSED"
        
        # Calculate risk score (0-100)
        risk_score = 75.0 + (amount * 5) if is_suspicious else 25.0 - (amount * 2)
        risk_score = max(0, min(100, risk_score))
        
        confidence = 0.85 if is_suspicious else 0.92
        
        # Update stats
        self.total_analyzed += 1
        self.total_risk_score += risk_score
        if is_suspicious:
            self.suspicious_detected += 1
        else:
            self.normal_detected += 1
        
        return AnalysisResult(
            sender=sender,
            receiver=receiver,
            amount=amount,
            is_suspicious=is_suspicious,
            pattern=pattern,
            action=action_str,
            confidence=confidence,
            risk_score=round(risk_score, 2),
            timestamp=datetime.now().isoformat()
        )
    
    def get_stats(self) -> SystemStats:
        """Get system statistics"""
        accuracy = (self.correct_predictions / self.total_analyzed * 100) if self.total_analyzed > 0 else 0
        avg_risk = (self.total_risk_score / self.total_analyzed) if self.total_analyzed > 0 else 0
        
        return SystemStats(
            total_wallets=self.num_wallets,
            total_transactions=self.total_analyzed,
            suspicious_count=self.suspicious_detected,
            normal_count=self.normal_detected,
            accuracy=round(accuracy, 2),
            avg_risk_score=round(avg_risk, 2)
        )
    
    def get_graph_data(self) -> GraphData:
        """Get current graph state for visualization"""
        nodes = []
        for wallet in self.gen.wallets[:20]:  # Limit to first 20 for visualization
            idx = self.graph_builder.wallet_to_idx[wallet]
            in_deg = self.graph_builder.graph.in_degree(wallet)
            out_deg = self.graph_builder.graph.out_degree(wallet)
            nodes.append({
                'id': wallet,
                'label': wallet.replace('wallet_', 'W'),
                'in_degree': in_deg,
                'out_degree': out_deg,
                'total_degree': in_deg + out_deg
            })
        
        edges = []
        for u, v, data in self.graph_builder.graph.edges(data=True):
            if u in [n['id'] for n in nodes] and v in [n['id'] for n in nodes]:
                edges.append({
                    'source': u,
                    'target': v,
                    'weight': data.get('weight', 1),
                    'count': data.get('count', 1)
                })
        
        return GraphData(nodes=nodes, edges=edges)

# Initialize system
system = AnalysisSystem()

# API Endpoints
@app.get("/")
async def root():
    return {
        "message": "Bitcoin Transaction Analysis API",
        "version": "1.0.0",
        "endpoints": {
            "POST /analyze": "Analyze a single transaction",
            "POST /batch_analyze": "Analyze multiple transactions",
            "GET /stats": "Get system statistics",
            "GET /graph": "Get transaction graph data"
        }
    }

@app.post("/analyze", response_model=AnalysisResult)
async def analyze_transaction(transaction: Transaction):
    """Analyze a single Bitcoin transaction"""
    try:
        result = system.analyze_transaction(
            sender=transaction.sender,
            receiver=transaction.receiver,
            amount=transaction.amount
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/batch_analyze", response_model=List[AnalysisResult])
async def batch_analyze(transactions: List[Transaction]):
    """Analyze multiple transactions at once"""
    try:
        results = []
        for tx in transactions:
            result = system.analyze_transaction(
                sender=tx.sender,
                receiver=tx.receiver,
                amount=tx.amount
            )
            results.append(result)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats", response_model=SystemStats)
async def get_stats():
    """Get system statistics"""
    try:
        return system.get_stats()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/graph", response_model=GraphData)
async def get_graph():
    """Get transaction graph data"""
    try:
        return system.get_graph_data()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Mount static files (for the web interface)
try:
    app.mount("/", StaticFiles(directory="static", html=True), name="static")
except RuntimeError:
    # Static directory doesn't exist yet
    pass

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
