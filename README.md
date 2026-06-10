Fraud Graph Engine (C++ GNN System)

A high-performance Graph Neural Network (GNN) based fraud detection engine built in C++. The system models financial and identity data as a dynamic graph to detect fraud patterns in real time.

Overview

This project builds a full pipeline for fraud detection:

Data → Graph Construction → Feature Extraction → Risk Scoring → GNN Embeddings

It combines:

Graph-based fraud detection
Feature engineering
Rule-based risk scoring
GraphSAGE-style GNN inference (C++ implementation)
 
 FEATURES

Custom in-memory graph engine (nodes + edges)
Device/account relationship tracking
Fraud ring (cluster) detection
Feature extraction system
Rule-based risk scoring engine
Simple GraphSAGE-style GNN forward pass
ReLU activation + neural computation layer


ARCHITECTURE


fraud-graph-engine/

include/
├── graph/          # Core graph structures
├── features/       # Feature extraction
├── risk/           # Risk scoring logic
├── ml/             # Dataset + tensor utilities
├── gnn/            # GraphSAGE + activations

src/
├── graph/
├── features/
├── risk/
├── ml/
├── gnn/

main.cpp
  System Flow
Transaction Data
      ↓
Graph Builder
      ↓
Feature Engine
      ↓
Risk Engine (rules)
      ↓
GNN (GraphSAGE forward pass)
      ↓
Node Embeddings
      ↓
Fraud Score Output
 
 
 CURRENT CAPABILITIES


Detects shared-device fraud patterns
Identifies connected fraud clusters
Computes node-level fraud risk scores
Generates embedding vectors using GNN forward pass
🧠 GNN Model (Simplified GraphSAGE)

Node update rule:

h_v = ReLU(W · (h_v + mean(neighbors)))

Implemented in pure C++ for performance and control.

 Build Instructions
mkdir build
cd build
cmake ..
make
./engine
 Example Output
Accounts on device 100: 4
Device risk score: 60

Node embeddings:
0.12 0.44 0.03
0.09 0.51 0.11
...
 Roadmap
 Graph engine
 Fraud ring detection
 Feature extraction
 Risk scoring
 GraphSAGE forward pass
 Training loop (backpropagation)
 Real-time streaming ingestion
 Optimized CSR graph storage