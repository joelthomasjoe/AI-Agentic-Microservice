# Deployment Guide

## Production Deployment Options

### Option 1: Deploy to Railway

1. **Create Railway account** at https://railway.app
2. **Create new project** and connect your GitHub repo
3. **Add Ollama service:**
   - Add service → Docker Image → `ollama/ollama:latest`
   - Set environment variable: `OLLAMA_NUM_THREAD=4`
4. **Add FastAPI service:**
   - Add service → Deploy from GitHub
   - Set environment variables:
     - `OLLAMA_BASE_URL=http://ollama:11434` (internal service name)
     - `MODEL_NAME=llama3.2`
   - Railway will auto-detect and deploy

### Option 2: Deploy to Render

1. **Create Render account** at https://render.com
2. **Create Web Service** from GitHub repo
3. **Environment variables:**
   - `OLLAMA_BASE_URL` (point to your Ollama instance)
   - `MODEL_NAME=llama3.2`
4. **Build command:** `pip install -r requirements.txt`
5. **Start command:** `uvicorn app:app --host 0.0.0.0 --port $PORT`

### Option 3: Deploy to Fly.io

1. **Install Fly CLI:** `curl -L https://fly.io/install.sh | sh`
2. **Create fly.toml:**
```toml
app = "your-app-name"
primary_region = "iad"

[build]
  builder = "paketobuildpacks/builder:base"

[[services]]
  internal_port = 8000
  protocol = "tcp"
```

3. **Deploy:** `fly deploy`

### Option 4: Self-hosted VPS

1. **SSH into your server**
2. **Install dependencies:**
```bash
sudo apt update
sudo apt install python3-pip docker.io docker-compose
```

3. **Clone repo and deploy:**
```bash
git clone <your-repo>
cd ollama
docker-compose up -d
```

4. **Set up reverse proxy (Nginx):**
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## Environment Variables

Create a `.env` file for production:

```env
OLLAMA_BASE_URL=http://localhost:11434
MODEL_NAME=llama3.2
MAX_ITERATIONS=10
OLLAMA_NUM_THREAD=4
OLLAMA_NUM_KEEP=4
```

## Security Considerations

1. **Add API key authentication** (optional):
   - Add API key middleware to FastAPI
   - Use environment variables for keys

2. **Rate limiting:**
   - Add `slowapi` for rate limiting
   - Prevent abuse

3. **CORS configuration:**
   - Configure CORS for your domain only

4. **HTTPS:**
   - Use Let's Encrypt for free SSL certificates
   - Configure reverse proxy with SSL

## Monitoring

1. **Add logging:**
   - Use Python's `logging` module
   - Log to file or external service (e.g., Datadog)

2. **Health checks:**
   - Use `/health` endpoint
   - Set up uptime monitoring (UptimeRobot, etc.)

3. **Metrics:**
   - Add Prometheus metrics
   - Monitor response times, error rates

## Scaling

- **Horizontal scaling:** Run multiple FastAPI instances behind a load balancer
- **Ollama scaling:** Consider using Ollama's API with multiple instances
- **Caching:** Add Redis for caching frequent queries

