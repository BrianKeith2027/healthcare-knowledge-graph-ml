# Healthcare Knowledge Graph with ML Predictions

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Neo4j](https://img.shields.io/badge/Neo4j-5.x-green.svg)](https://neo4j.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![CI/CD](https://github.com/BrianKeith2027/healthcare-knowledge-graph-ml/actions/workflows/ci.yml/badge.svg)](https://github.com/BrianKeith2027/healthcare-knowledge-graph-ml/actions)

A reference architecture, in development, for a healthcare analytics platform that combines **knowledge graph architecture**, **machine learning predictions**, and **LLM-powered natural language querying** on synthetic patient data. Nothing in this repo has been deployed or trained; the status block below says exactly what exists.

---

> ### 📍 Project Status — In Active Development
>
> **Committed so far:** `.github/workflows/ci.yml`, `docker/docker-compose.yml`, `src/__init__.py`, `src/config.py`, `src/knowledge_graph/__init__.py`, `src/knowledge_graph/queries.py`, `src/knowledge_graph/schema.py`
>
> **Still to be implemented:** `src/ingestion/pipeline.py`, `src/knowledge_graph/build_graph.py`, `src/ml_models/train.py`, `setup.py`, `synthea_loader.py`, `fhir_transformer.py`, `ontology_mapper.py`, `readmission_model.py`, `graph_features.py`, `evaluation.py`, `query_engine.py`, `graph_retriever.py`, `prompts.py`, `main.py`, `patients.py`, `predictions.py`, `schemas.py`, `01_data_exploration.ipynb`, `02_graph_analysis.ipynb`, `03_model_training.ipynb`, `test_ingestion.py`, `test_ml_models.py`, `test_api.py`, `tests/test_knowledge_graph.py`
>
> The architecture, setup, and usage sections below describe the target design for this project. Components listed as still to be implemented are tracked in the Roadmap at the end of this README — some setup or usage commands will not run until those land.

## 🎯 Executive Summary

This project demonstrates an end-to-end healthcare analytics solution that:

- **Ingests and harmonizes** synthetic patient data using healthcare ontology standards (SNOMED-CT, ICD-10)
- **Builds a knowledge graph** in Neo4j modeling patient journeys, conditions, medications, and outcomes
- **Trains machine learning models** to predict patient readmission risk and adverse outcomes
- **Integrates LLMs via GraphRAG** for natural language clinical queries
- **Targets containerized deployment** with Docker, FastAPI, and CI/CD (compose file and CI workflow committed; API not yet)

### Design targets (not measurements)

No model has been trained and nothing has been deployed. These are the targets the design
is built toward; each row is replaced by a measured number, with the notebook or run that
produced it, when the component lands.

| Target | Value | Status |
|--------|-------|--------|
| Patient readmission prediction AUC | ≥ 0.80 on a held-out synthetic set | not yet measured |
| Knowledge graph entities (synthetic Synthea cohort) | 50,000+ | graph builder not yet committed |
| Query response time (p95, GraphRAG endpoint) | < 200 ms excluding LLM generation | API not yet committed |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           DATA INGESTION LAYER                          │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐    │
│  │   Synthea   │  │   HL7/FHIR  │  │   ICD-10    │  │  SNOMED-CT  │    │
│  │   Patient   │  │   Clinical  │  │   Codes     │  │  Ontology   │    │
│  │   Data      │  │   Records   │  │             │  │             │    │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘    │
│         └────────────────┴────────────────┴────────────────┘           │
│                                    │                                    │
│                          ┌─────────▼─────────┐                         │
│                          │  Data Pipeline    │                         │
│                          │  (PySpark/Python) │                         │
│                          └─────────┬─────────┘                         │
└────────────────────────────────────┼────────────────────────────────────┘
                                     │
┌────────────────────────────────────┼────────────────────────────────────┐
│                        KNOWLEDGE GRAPH LAYER                            │
│                          ┌─────────▼─────────┐                         │
│                          │      Neo4j        │                         │
│                          │  Knowledge Graph  │                         │
│                          └─────────┬─────────┘                         │
│                                    │                                    │
│    ┌───────────┐    ┌───────────┐  │  ┌───────────┐    ┌───────────┐   │
│    │  Patient  │◄──►│ Condition │◄─┴─►│Medication │◄──►│ Procedure │   │
│    │   Node    │    │   Node    │     │   Node    │    │   Node    │   │
│    └───────────┘    └───────────┘     └───────────┘    └───────────┘   │
│                                                                         │
└────────────────────────────────────┬────────────────────────────────────┘
                                     │
┌────────────────────────────────────┼────────────────────────────────────┐
│                         ML & ANALYTICS LAYER                            │
│    ┌───────────────┐    ┌─────────▼─────────┐    ┌───────────────┐     │
│    │   Graph ML    │    │   Scikit-Learn    │    │   R Analysis  │     │
│    │  Embeddings   │    │   XGBoost/PyTorch │    │   Statistics  │     │
│    └───────┬───────┘    └─────────┬─────────┘    └───────┬───────┘     │
│            └──────────────────────┼──────────────────────┘             │
│                                   │                                     │
│                          ┌────────▼────────┐                           │
│                          │ Model Registry  │                           │
│                          │   (MLflow)      │                           │
│                          └────────┬────────┘                           │
└───────────────────────────────────┼─────────────────────────────────────┘
                                    │
┌───────────────────────────────────┼─────────────────────────────────────┐
│                          LLM INTEGRATION LAYER                          │
│                          ┌────────▼────────┐                           │
│                          │   LangChain     │                           │
│                          │   GraphRAG      │                           │
│                          └────────┬────────┘                           │
│                                   │                                     │
│    ┌───────────────┐    ┌────────▼────────┐    ┌───────────────┐       │
│    │    Prompt     │───►│   LLM (GPT-4/   │───►│   Response    │       │
│    │   Templates   │    │   Claude/Local) │    │   Generation  │       │
│    └───────────────┘    └─────────────────┘    └───────────────┘       │
└───────────────────────────────────┬─────────────────────────────────────┘
                                    │
┌───────────────────────────────────┼─────────────────────────────────────┐
│                            API & DEPLOYMENT                             │
│                          ┌────────▼────────┐                           │
│                          │    FastAPI      │                           │
│                          │   Endpoints     │                           │
│                          └────────┬────────┘                           │
│                                   │                                     │
│    ┌───────────────┐    ┌────────▼────────┐    ┌───────────────┐       │
│    │    Docker     │    │   Kubernetes    │    │   AWS/Cloud   │       │
│    │   Compose     │    │   (Optional)    │    │   Deployment  │       │
│    └───────────────┘    └─────────────────┘    └───────────────┘       │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- Docker & Docker Compose
- Neo4j 5.x (or use Docker)
- R 4.x (for statistical analysis)

### Installation

```bash
# Clone the repository
git clone https://github.com/BrianKeith2027/healthcare-knowledge-graph-ml.git
cd healthcare-knowledge-graph-ml

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start Neo4j (via Docker)
docker-compose up -d neo4j

# Run data pipeline
python src/ingestion/pipeline.py

# Build knowledge graph
python src/knowledge_graph/build_graph.py

# Train ML models
python src/ml_models/train.py

# Start API server
uvicorn src.api.main:app --reload
```

### Using Docker (Recommended)

```bash
# Build and run all services
docker-compose up --build

# Access services:
# - API: http://localhost:8000
# - Neo4j Browser: http://localhost:7474
# - API Docs: http://localhost:8000/docs
```

---

## 📊 Knowledge Graph Schema

### Ontology Design

The knowledge graph follows healthcare interoperability standards and models the following entities and relationships:

```
(:Patient)-[:HAS_CONDITION]->(:Condition)
(:Patient)-[:TAKES_MEDICATION]->(:Medication)
(:Patient)-[:UNDERWENT]->(:Procedure)
(:Patient)-[:HAD_ENCOUNTER]->(:Encounter)
(:Condition)-[:TREATED_BY]->(:Medication)
(:Condition)-[:MAPPED_TO]->(:SNOMED_Concept)
(:Medication)-[:INTERACTS_WITH]->(:Medication)
(:Procedure)-[:PERFORMED_FOR]->(:Condition)
(:Encounter)-[:RESULTED_IN]->(:Outcome)
```

### Entity Definitions

| Entity | Properties | Standards |
|--------|------------|-----------|
| Patient | id, birthDate, gender, race, ethnicity | HL7 FHIR Patient |
| Condition | code, description, onsetDate, status | ICD-10-CM |
| Medication | code, description, dosage, frequency | RxNorm |
| Procedure | code, description, performedDate | CPT/HCPCS |
| Encounter | type, date, duration, facility | HL7 FHIR Encounter |
| SNOMED_Concept | conceptId, term, hierarchy | SNOMED-CT |

---

## 🤖 Machine Learning Models

### 1. Patient Readmission Prediction

Predicts 30-day hospital readmission risk using patient history, conditions, and social determinants.

**Model:** XGBoost Classifier with Graph Feature Engineering

**Features:**
- Patient demographics
- Comorbidity index (Charlson)
- Medication count and interactions
- Prior admission frequency
- Graph-based features (PageRank, community detection)

**Target performance (not yet measured):** AUC-ROC ≥ 0.80 on a held-out synthetic set,
with precision and recall reported per threshold once the model exists. The comparison
against non-graph baselines is the point of the experiment and will be published with the
training notebook.

### 2. Adverse Drug Event Prediction

Predicts potential adverse drug events based on patient profile and medication combinations.

**Model:** Graph Neural Network (GNN) with medication interaction embeddings

### 3. Disease Progression Modeling

Models disease progression pathways using temporal graph analysis.

**Model:** Temporal Graph Networks with attention mechanisms

---

## 💬 LLM Integration (GraphRAG)

Natural language interface for querying clinical insights powered by LangChain and Neo4j retrieval.

### Example Queries

```python
from src.llm_integration.query_engine import ClinicalQueryEngine

engine = ClinicalQueryEngine()

# Natural language queries
response = engine.query("Which patients with diabetes are at high risk for readmission?")
response = engine.query("What are the common medication interactions for patients over 65?")
response = engine.query("Show me the care pathway for patients with heart failure")
```

### GraphRAG Architecture

1. **Query Understanding:** LLM parses natural language into intent + entities
2. **Graph Retrieval:** Cypher queries fetch relevant subgraph
3. **Context Assembly:** Retrieved nodes/relationships formatted as context
4. **Response Generation:** LLM generates answer with citations

---

## 📁 Project Structure

```
healthcare-knowledge-graph-ml/
│
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── setup.py                           # Package setup
├── .env.example                       # Environment variables template
│
├── data/
│   ├── raw/                           # Raw Synthea output
│   └── processed/                     # Cleaned, transformed data
│
├── docs/
│   ├── architecture.md                # Detailed architecture documentation
│   ├── ontology-design.md             # Knowledge graph schema details
│   ├── model-evaluation.md            # ML model performance analysis
│   └── images/                        # Documentation images
│
├── src/
│   ├── __init__.py
│   ├── config.py                      # Configuration management
│   │
│   ├── ingestion/                     # Data ingestion pipeline
│   │   ├── __init__.py
│   │   ├── pipeline.py                # Main ETL orchestration
│   │   ├── synthea_loader.py          # Synthea data parser
│   │   └── fhir_transformer.py        # FHIR data transformation
│   │
│   ├── knowledge_graph/               # Neo4j graph operations
│   │   ├── __init__.py
│   │   ├── build_graph.py             # Graph construction
│   │   ├── schema.py                  # Node/relationship definitions
│   │   ├── queries.py                 # Cypher query library
│   │   └── ontology_mapper.py         # SNOMED/ICD mapping
│   │
│   ├── ml_models/                     # Machine learning models
│   │   ├── __init__.py
│   │   ├── train.py                   # Model training pipeline
│   │   ├── readmission_model.py       # Readmission prediction
│   │   ├── graph_features.py          # Graph-based feature engineering
│   │   └── evaluation.py              # Model evaluation metrics
│   │
│   ├── llm_integration/               # LLM and GraphRAG
│   │   ├── __init__.py
│   │   ├── query_engine.py            # Natural language query processing
│   │   ├── graph_retriever.py         # Neo4j context retrieval
│   │   └── prompts.py                 # Prompt templates
│   │
│   └── api/                           # FastAPI application
│       ├── __init__.py
│       ├── main.py                    # API entrypoint
│       ├── routes/                    # API route handlers
│       │   ├── patients.py
│       │   ├── predictions.py
│       │   └── queries.py
│       └── schemas.py                 # Pydantic models
│
├── notebooks/
│   ├── 01_data_exploration.ipynb      # EDA and data profiling
│   ├── 02_graph_analysis.ipynb        # Knowledge graph exploration
│   └── 03_model_training.ipynb        # ML experimentation
│
├── r_analysis/
│   ├── statistical_analysis.R         # R statistical analysis
│   └── survival_analysis.R            # Kaplan-Meier, Cox regression
│
├── tests/
│   ├── __init__.py
│   ├── test_ingestion.py
│   ├── test_knowledge_graph.py
│   ├── test_ml_models.py
│   └── test_api.py
│
├── docker/
│   ├── Dockerfile                     # Application container
│   ├── Dockerfile.neo4j               # Neo4j with plugins
│   └── docker-compose.yml             # Multi-service orchestration
│
└── .github/
    └── workflows/
        └── ci.yml                     # GitHub Actions CI/CD
```

---

## 🔧 Configuration

Copy `.env.example` to `.env` and configure:

```env
# Neo4j Connection
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password

# LLM Configuration
OPENAI_API_KEY=your_api_key
LLM_MODEL=gpt-4

# Data Paths
DATA_RAW_PATH=./data/raw
DATA_PROCESSED_PATH=./data/processed

# API Settings
API_HOST=0.0.0.0
API_PORT=8000
```

---

## 📈 Results & Evaluation

Nothing to report yet. This section fills in as components land, in this order:

1. **Knowledge graph statistics** from the committed graph builder on the synthetic Synthea cohort: node and relationship counts by type, average relationships per patient.
2. **Model comparison** on a held-out split: logistic regression, random forest, XGBoost, and XGBoost with graph features (PageRank, community membership, comorbidity paths). Same split, same metrics (AUC, precision, recall, F1), seeds committed.
3. **GraphRAG retrieval quality** scored separately from generation: recall@k of the governing subgraph, then answer faithfulness.

Numbers appear here only with the notebook or script that produced them.

---

## 🧪 Testing

The test suite is on the roadmap and not yet committed; these are the commands it will run under.

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test module
pytest tests/test_knowledge_graph.py -v
```

---

## 📚 Documentation

Design documents (architecture deep dive, ontology design, model evaluation) are on the
roadmap and will live under `docs/` when written. Until then this README is the design.

---

## 🤝 Contributing

Contributions are welcome! Please read our [Contributing Guidelines](CONTRIBUTING.md) and [Code of Conduct](CODE_OF_CONDUCT.md).

---

## 🗺️ Roadmap

**Built**

- [x] `.github/workflows/ci.yml`
- [x] `docker/docker-compose.yml`
- [x] `src/__init__.py`
- [x] `src/config.py`
- [x] `src/knowledge_graph/__init__.py`
- [x] `src/knowledge_graph/queries.py`
- [x] `src/knowledge_graph/schema.py`

**Planned**

- [ ] `src/ingestion/pipeline.py`
- [ ] `src/knowledge_graph/build_graph.py`
- [ ] `src/ml_models/train.py`
- [ ] `setup.py`
- [ ] `synthea_loader.py`
- [ ] `fhir_transformer.py`
- [ ] `ontology_mapper.py`
- [ ] `readmission_model.py`
- [ ] `graph_features.py`
- [ ] `evaluation.py`
- [ ] `query_engine.py`
- [ ] `graph_retriever.py`
- [ ] `prompts.py`
- [ ] `main.py`
- [ ] `patients.py`
- [ ] `predictions.py`
- [ ] `schemas.py`
- [ ] `01_data_exploration.ipynb`
- [ ] `02_graph_analysis.ipynb`
- [ ] `03_model_training.ipynb`
- [ ] `test_ingestion.py`
- [ ] `test_ml_models.py`
- [ ] `test_api.py`
- [ ] `tests/test_knowledge_graph.py`

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👤 Author

**Brian Stratton**
- LinkedIn: [briankstratton](https://linkedin.com/in/briankstratton)
- GitHub: [BrianKeith2027](https://github.com/BrianKeith2027)

---

## 🙏 Acknowledgments

- [Synthea](https://synthea.mitre.org/) for synthetic patient data generation
- [Neo4j](https://neo4j.com/) for graph database technology
- [LangChain](https://langchain.com/) for LLM orchestration
- [SNOMED International](https://www.snomed.org/) for clinical terminology standards
