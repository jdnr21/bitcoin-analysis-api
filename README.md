# ₿ Bitcoin Transaction Analysis API

Real-time Bitcoin transaction fraud detection using Graph Neural Networks (GNN) and Reinforcement Learning (RL).

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.123+-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## 🚀 Features

- **Real-time Transaction Analysis** - Instant fraud detection using advanced ML
- **Graph Neural Networks** - Analyzes transaction patterns across wallet networks
- **Reinforcement Learning** - Adaptive agent that learns from transaction patterns
- **REST API** - Easy integration with existing systems
- **Beautiful Web Interface** - Premium dark-mode UI for interactive analysis
- **Batch Processing** - Analyze multiple transactions simultaneously
- **Risk Scoring** - 0-100 scale risk assessment for each transaction

## 📊 System Architecture

The system treats Bitcoin transactions as a social network:
- **GNN Model** - Generates wallet embeddings based on transaction relationships
- **RL Agent (PPO)** - Makes flagging decisions based on embeddings
- **Graph Builder** - Maintains dynamic transaction graph
- **Risk Scorer** - Calculates confidence and risk metrics

## 🛠️ Installation

### Local Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/bitcoin-analysis-api.git
   cd bitcoin-analysis-api
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the API server**
   ```bash
   python -m uvicorn api:app --reload --host 0.0.0.0 --port 8000
   ```

4. **Open the web interface**
   - Navigate to `http://localhost:8000` in your browser

## 🌐 Deployment

### Deploy to Render (Recommended)

1. Fork this repository
2. Go to [Render Dashboard](https://dashboard.render.com/)
3. Click "New +" → "Web Service"
4. Connect your GitHub repository
5. Configure:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn api:app --host 0.0.0.0 --port $PORT`
6. Click "Create Web Service"

Your API will be live at `https://your-service-name.onrender.com`

### Deploy to Railway

1. Fork this repository
2. Go to [Railway](https://railway.app/)
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your forked repository
5. Railway will auto-detect and deploy!

### Deploy to Heroku

```bash
# Install Heroku CLI, then:
heroku login
heroku create your-app-name
git push heroku main
heroku open
```

## 📖 API Documentation

### Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API information |
| `/analyze` | POST | Analyze single transaction |
| `/batch_analyze` | POST | Analyze multiple transactions |
| `/stats` | GET | Get system statistics |
| `/graph` | GET | Get transaction graph data |

### Example Usage

**Analyze a Transaction (Python)**
```python
import requests

response = requests.post('http://localhost:8000/analyze', json={
    'sender': 'wallet_5',
    'receiver': 'wallet_10',
    'amount': 1.5
})

result = response.json()
print(f"Risk Score: {result['risk_score']}")
print(f"Action: {result['action']}")
```

**Analyze a Transaction (cURL)**
```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "Content-Type: application/json" \
  -d '{"sender":"wallet_5","receiver":"wallet_10","amount":1.5}'
```

**Get Statistics**
```bash
curl http://localhost:8000/stats
```

## 🖥️ Web Interface

The web interface provides:
- Transaction submission form
- Real-time analysis results
- Risk score visualization
- System statistics dashboard
- Batch analysis tools

## 🧪 Testing

Run the simulation locally:
```bash
python main.py
```

This will run 100 transaction analysis steps and display results.

## 📁 Project Structure

```
.
├── api.py                 # FastAPI backend
├── main.py               # Standalone simulation
├── data_gen.py           # Transaction generator
├── graph_engine.py       # GNN model & graph builder
├── rl_agent.py           # RL environment & PPO agent
├── requirements.txt      # Python dependencies
└── static/
    ├── index.html        # Web interface
    ├── style.css         # Styling
    └── script.js         # Client-side logic
```

## 🔧 Configuration

The system can be configured by modifying:

- **Number of wallets:** Change `num_wallets` in `api.py` (default: 50)
- **Suspicious ratio:** Adjust in `TransactionGenerator` (default: 0.1)
- **GNN architecture:** Modify hidden channels and embedding dimensions
- **Risk scoring:** Customize in `analyze_transaction()` method

## 📊 Response Format

**Transaction Analysis Response:**
```json
{
  "sender": "wallet_5",
  "receiver": "wallet_10",
  "amount": 1.5,
  "is_suspicious": true,
  "pattern": "suspicious",
  "action": "FLAGGED",
  "confidence": 0.85,
  "risk_score": 82.5,
  "timestamp": "2025-12-03T23:15:43"
}
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- GNN implementation using [PyTorch Geometric](https://pytorch-geometric.readthedocs.io/)
- RL agent powered by [Stable Baselines3](https://stable-baselines3.readthedocs.io/)

## 📞 Support

For issues and questions, please open an issue on GitHub.

---

**Made with ❤️ using Graph Neural Networks & Reinforcement Learning**
