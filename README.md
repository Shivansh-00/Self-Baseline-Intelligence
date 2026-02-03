# Self-Baseline Intelligence (SBI)

## Architecture Overview
SBI is an NLP-only system that detects gradual cognitive compression by comparing each user against their own historical language patterns. The system measures how language shifts (structure, variability, semantic range) rather than the content itself.

### Core Components
1. **Baseline Builder**: Ingests early samples and stores a per-user feature baseline.
2. **Feature Extraction Module**: Deterministic NLP metrics for lexical, syntactic, and semantic richness.
3. **Drift Detector**: Computes normalized deltas, applies smoothing, and flags sustained degradation.
4. **Cognitive Compression Index (CCI)**: Aggregates multi-feature degradation into a 0–100 index.
5. **Explainability Engine**: Produces structured explanations and plain-language summaries.
6. **Evaluation Suite**: Simulates degradation and runs ablation tests.

## Directory Structure
```
Self-Baseline-Intelligence/
├── api/
│   ├── main.py
│   ├── routes.py
│   └── schemas.py
├── docs/
│   ├── api_example.json
│   └── pseudocode.md
├── examples/
│   └── run_demo.py
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── postcss.config.js
│   ├── tailwind.config.js
│   ├── vite.config.js
│   └── src/
│       ├── App.jsx
│       ├── index.css
│       ├── main.jsx
│       ├── charts/
│       ├── components/
│       ├── pages/
│       └── services/
├── sbi/
│   ├── __init__.py
│   ├── baseline.py
│   ├── cci.py
│   ├── config.py
│   ├── drift.py
│   ├── evaluation.py
│   ├── explain.py
│   ├── features.py
│   ├── text.py
│   └── data/
│       └── lexicon.py
└── README.md
```

## Example Input/Output (CLI)
```bash
python examples/run_demo.py
```
Sample output:
```
CCI: 42.7
Explanation: Recent language samples show a sustained shift toward simpler structure relative to prior writing. Key change: lexical diversity (word variety has narrowed).
```

## API Endpoints
- `POST /baseline/create` → create a per-user baseline.
- `POST /analyze/text` → analyze new text against baseline.
- `GET /metrics/cci` → latest CCI score + history.
- `GET /metrics/drift` → smoothed drift history.
- `GET /explain` → latest explainability narrative.

Example request/response payloads are available in `docs/api_example.json`.

## Running the Backend API
```bash
python -m venv .venv
source .venv/bin/activate
pip install fastapi uvicorn spacy
python -m spacy download en_core_web_sm
uvicorn api.main:app --reload --port 8000
```

## Running the Frontend
```bash
cd frontend
npm install
npm run dev
```

## Running the Full System
1. Start the backend API on `http://localhost:8000`.
2. Start the frontend on `http://localhost:5173`.
3. Create a baseline, then analyze text to populate the dashboard.

## Notes on Scalability & Optimization
- **Batching**: Feature extraction supports batch processing for throughput.
- **Model Sharing**: Reuse a single spaCy pipeline to amortize parsing cost.
- **Embedding Caching**: Cache sentence embeddings for repeated analysis.
- **Streaming**: Drift detection only stores recent windows for memory efficiency.
- **Parallelism**: Feature extraction can be parallelized across users or time slices.

## Setup Notes
- Requires a spaCy English model (e.g., `en_core_web_sm`).
- Optional: provide a sentence embedding encoder for higher-quality semantic richness.

## Key Constraints Enforced
- Text-only analysis.
- No sentiment or emotion keyword usage.
- No cross-user comparisons.
- Only language drift vs. user baseline.
