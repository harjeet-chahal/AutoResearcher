# AutoResearcher

AutoResearcher is an autonomous, multi-agent AI system designed to conduct deep research, synthesize findings, analyze data, and generate professional reports on any given topic.

![AutoResearcher Architecture](https://mermaid.ink/img/pako:eNp1ksFu2zAMhl8F6NIB9rLd6mFADxt22K3AOhR70MWwE02NbcWSI8lO2qDvvZQcO0uBvVjiT_yT_BPrgLJaQ85g9h3sFgdYj-aXj9Ppy8Xl1e39w_3Dxw-3n95_fP_n848fP3-c_p6_na_P_86fz9-mv-er8-fpt-n6_HX6bf5-vj79O_01f5lfTv_M38zXp9-mX-Z_5mvIJaSC1kDBm2mD3c0e1gY-T1sH663Bbr2HjYF1g912D5u1wX6zwb6x2DXYbw32DXYb7DfYbzC0cPCw9bBv4LBtcGyw38Bxi-MT_A32Gxw2OG6wd7D3sNewa3DscNywa3Dw8G2w97BvsNew87BvsG-w87BrcNjgcYPHDbYedo2FvYeth12DfYPdBo8b7DfYe9g32DfYb7DfwH6D_QaPGzw2HDZcPG15_LTl8dOWx09bHj9tefy05fHTlsdPWx4_bXn8tOXx05bH_9vWc_C04fHTBseGx08bHj9tePy08fDThsdPh8dPh8dPGx4_bXj8tOHx04bHT_8PHj9tePy04fHThsdPGx4_bXj8tOHx04bHTxseP214_LTh8dOGx08vj59eHj-9PH56efz08vgp4FPAx4DLgMsAlwEuA1wGuAxwGeAywGWAywCXAS4DXAa4DHAZ4DLAZYDLAJeBy4DLwGXAMuAywDLAMsAywDLAMsAywDLAMsAywDLAMsAywDLAMsAywDLAMsAywGXgMuAywGX_a8Bl4DLwGHgMeAy4DHwGPoP_74DHgMeAx4CHgYcBjwEXAy4GXAy4GHAx4GLAxYCLARcDHgY8DH_gYcDFgIsBFwMuBlwMuBhwMeBiwMW_42LAxYCLARcDLgZcDLgYcDH_HxcDLgZcDLgYcDHAcYDjAMcBjgMcBzgOcBzgOMBxgOMAxwGOAxwHMA5gHMA4gHEw42DGAcYBjgMcBzgOcBzgOMBxgOMAxwGOAxwHOA5wHOA4wHGA4wDHAY4DHAc4DnAc4DjAcYDjAMcBjgMcBzgOcBzgOMBxgOMAxwGOAxwHOA5wHOA4wHGA4wDHAY4DHAc4DnAc4DjAcYDjAMcBjgOcBzgPcB7gPMB5gPMA5wHOA5wHOA9wHuA8wHmA8wDnAc4DnAc4D3Ae4Dz_A84DnAc4D3Ae4DzAuYFzA-cGzg2cGzg3cG7g3MC5gXMD_wOcGzg3cG7g3MC5gXMD5wbODZwbODdwbuDc_AO8m7d4?type=png)

## 🚀 Features

- **Automated Planning**: Decomposes complex queries into a structured research plan.
- **Deep Search**: Utilizes Tavily API to crawl the web for reputable sources.
- **Intelligent Extraction**: Scrapes, cleans, and chunks content from URLs using `BeautifulSoup` and stores vectors in **Pinecone**.
- **RAG-based Analysis**: Synthesizes information using OpenAI GPT-4 with retrieved context.
- **Visualizations**: Automatically identifies trends and generates charts (Bar, Line, Scatter) using `Matplotlib`.
- **Professional Reports**: Compiles all findings, insights, and visuals into a downloadable PDF report.

## 🏗 Architecture

The system follows a multi-agent architecture orchestrated by a FastAPI backend.

```mermaid
graph TD
    User((User)) <--> NextJS[Frontend Dashboard]
    NextJS <--> FastAPI[Backend API]
    
    subgraph "Agentic Core"
        FastAPI --> Master[Orchestrator]
        Master --> Planner
        Master --> Search[Search Agent]
        Master --> Extract[Extraction Agent]
        Master --> Analyze[Analysis Agent]
        Master --> Visualize[Visualization Agent]
        Master --> Report[Report Agent]
    end
    
    subgraph "External Services"
        Search --> Tavily[Tavily Search API]
        Analyze --> OpenAI[GPT-4]
        Extract --> Pinecone[(Vector DB)]
    end
```

## 🛠 Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.11)
- **Orchestration**: Custom Agentic Workflow (LangChain)
- **AI/LLM**: OpenAI GPT-4, OpenAI Embeddings
- **Database**: Pinecone (Vector Store), In-Memory (Job State)
- **Tools**: BeautifulSoup4, Matplotlib, FPDF2, HTTPX

### Frontend
- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Icons**: Lucide React

## 📦 Setup Instructions

### Prerequisites
- Python 3.9+
- Node.js 18+
- Docker (Optional)
- API Keys: `OPENAI_API_KEY`, `TAVILY_API_KEY`, `PINECONE_API_KEY`

### 1. Backend Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install .

# Environment Variables
export OPENAI_API_KEY="sk-..."
export TAVILY_API_KEY="tvly-..."
export PINECONE_API_KEY="pcl-..."
export PINECONE_ENV="gcp-starter"
export PINECONE_INDEX="autoresearcher"

# Run Server
uvicorn app.main:app --reload
```

### 2. Frontend Setup

```bash
cd frontend
npm install

# Run Client
npm run dev
```

Visit `http://localhost:3000` to start researching!

## 🐳 Running with Docker

```bash
# Build and Run both services
docker-compose up --build
```

- Backend: `http://localhost:8000`
- Frontend: `http://localhost:3000`

## ☁️ Deployment (GCP)

This project is configured for **Google Cloud Run**.

1. **Build Images**:
   - `docker build -t gcr.io/[PROJECT_ID]/backend ./backend`
   - `docker build -t gcr.io/[PROJECT_ID]/frontend ./frontend`

2. **Push to Registry**:
   - `docker push gcr.io/[PROJECT_ID]/backend`
   - `docker push gcr.io/[PROJECT_ID]/frontend`

3. **Deploy to Cloud Run**:
   - Deploy Backend (Port 8000), set env vars.
   - Deploy Frontend (Port 3000), set `NEXT_PUBLIC_API_URL` to backend URL.

*See `deployment/README.md` for full CI/CD details.*

## 🔮 Future Improvements

- [ ] **Multi-Format Support**: Export to Word/PPT.
- [ ] **Interactive Charts**: Switch from static PNGs to Recharts/Plotly on frontend.
- [ ] **Human-in-the-loop**: Allow users to edit the plan before execution.
- [ ] **Persistent Storage**: Move job state from Memory to Redis/Firestore.
