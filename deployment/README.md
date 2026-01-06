# Deployment Configuration

## Prerequisites
- GCP Project with Cloud Run and Container Registry/Artifact Registry API enabled.
- Service Account with permissions (`Cloud Run Admin`, `Storage Admin`, `Service Account User`).
- GitHub Secrets configured: `GCP_SA_KEY`, `OPENAI_API_KEY`, `TAVILY_API_KEY`, `PINECONE_API_KEY`.

## Infrastructure

### Backend
- **Container**: Python 3.11 Slim
- **Service**: Cloud Run (Autoscaling 0-N)
- **Env Vars**: API Keys injected via Secrets.

### Frontend
- **Container**: Node.js 18 Alpine (Next.js Standalone)
- **Service**: Cloud Run
- **Build Args**: `NEXT_PUBLIC_API_URL` should point to the Backend Service URL (update this in the Dockerfile or CI pipeline after first backend deploy).

## CI/CD Pipeline
- **Trigger**: Push to `main`.
- **Steps**:
    1. Authenticate to Google Cloud.
    2. Build Backend Image -> Push to GCR.
    3. Deploy Backend Service.
    4. Build Frontend Image -> Push to GCR.
    5. Deploy Frontend Service.
