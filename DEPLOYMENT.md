# Nexus Deployment Guide

Complete guide to deploying the Nexus Multi-LLM Router Platform.

## Prerequisites

### System Requirements
- **OS**: Linux (Ubuntu 20.04+), macOS, or Windows with WSL2
- **Python**: 3.11 or higher
- **Node.js**: 18.0 or higher
- **PostgreSQL**: 13 or higher
- **Memory**: Minimum 8GB RAM (16GB+ recommended for local models)
- **Storage**: 50GB+ for local models

### Required Services
1. **PostgreSQL Database**
2. **vLLM Server** (for local models)
3. **API Keys** (optional but recommended):
   - Anthropic Claude API key
   - OpenAI API key

## Step 1: Database Setup

### Install PostgreSQL

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

**macOS (using Homebrew):**
```bash
brew install postgresql
brew services start postgresql
```

### Create Database

```bash
sudo -u postgres psql

# In PostgreSQL prompt:
CREATE DATABASE nexus;
CREATE USER nexus_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE nexus TO nexus_user;
\q
```

## Step 2: vLLM Server Setup

### Install vLLM

```bash
pip install vllm
```

### Download Models

Download the GGUF models to a models directory:

```bash
mkdir -p ~/models

# Example: Download from Hugging Face
# DeepSeek-R1-0528-Qwen3-8B-GGUF
# Qwen2.5-VL-7B-Instruct-GGUF
# Qwen3-14B-GGUF
# gemma-3-12b-it-GGUF
```

### Start vLLM Server

```bash
vllm serve \
  --model ~/models/Qwen3-14B-GGUF \
  --host 0.0.0.0 \
  --port 8000 \
  --dtype auto
```

For production, run vLLM as a service or use Docker:

```bash
docker run --runtime nvidia --gpus all \
  -v ~/models:/models \
  -p 8000:8000 \
  vllm/vllm-openai:latest \
  --model /models/Qwen3-14B-GGUF
```

**Note**: You can run multiple vLLM instances for different models or use a model that supports multiple concurrent requests.

## Step 3: Backend Setup

### Clone and Navigate

```bash
cd nexus-llm/backend
```

### Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment

Create `.env` file:

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```env
# Database
POSTGRES_URL=postgresql://nexus_user:your_secure_password@localhost:5432/nexus

# LLM Endpoints
VLLM_ENDPOINT=http://localhost:8000
CLAUDE_API_KEY=sk-ant-api03-...  # Optional
OPENAI_API_KEY=sk-...            # Optional

# Routing
COORDINATOR_MODEL=Qwen3-14B-GGUF

# Server
HOST=0.0.0.0
PORT=8001
ENVIRONMENT=production

# CORS
CORS_ORIGINS=http://localhost:5173,https://yourdomain.com
```

### Initialize Database

```bash
python -m app.db.init_db
```

### Seed Initial Models

```bash
python -m app.db.seed
```

### Test the Backend

```bash
# Development mode
uvicorn app.main:app --reload --host 0.0.0.0 --port 8001

# Production mode (with Gunicorn)
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8001
```

### Create systemd Service (Linux)

Create `/etc/systemd/system/nexus-backend.service`:

```ini
[Unit]
Description=Nexus LLM Router Backend
After=network.target postgresql.service

[Service]
Type=notify
User=your_user
WorkingDirectory=/path/to/nexus-llm/backend
Environment="PATH=/path/to/nexus-llm/backend/venv/bin"
ExecStart=/path/to/nexus-llm/backend/venv/bin/gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8001
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl daemon-reload
sudo systemctl enable nexus-backend
sudo systemctl start nexus-backend
```

## Step 4: Frontend Setup

### Navigate to Frontend

```bash
cd ../frontend
```

### Install Dependencies

```bash
npm install
```

### Configure API Endpoint

Edit `vite.config.js` if needed to point to your backend:

```javascript
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://localhost:8001',  // Change for production
        changeOrigin: true
      }
    }
  }
})
```

### Development Mode

```bash
npm run dev
```

Access at: http://localhost:5173

### Production Build

```bash
npm run build
```

This creates optimized files in `dist/` directory.

### Serve Production Build

**Using serve:**
```bash
npm install -g serve
serve -s dist -p 5173
```

**Using nginx:**

Create `/etc/nginx/sites-available/nexus`:

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    # Frontend
    location / {
        root /path/to/nexus-llm/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    # Backend API
    location /api {
        proxy_pass http://localhost:8001;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

Enable and restart nginx:

```bash
sudo ln -s /etc/nginx/sites-available/nexus /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## Step 5: SSL/HTTPS Setup (Production)

### Using Certbot (Let's Encrypt)

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com
```

This automatically configures HTTPS.

## Step 6: Monitoring & Maintenance

### Check Backend Logs

```bash
# systemd service
sudo journalctl -u nexus-backend -f

# Direct uvicorn
tail -f /path/to/logs/nexus.log
```

### Database Backups

```bash
# Backup
pg_dump nexus > nexus_backup_$(date +%Y%m%d).sql

# Restore
psql nexus < nexus_backup_20250115.sql
```

### Update Models

To update model metadata or add new models, use the API or directly via database:

```bash
psql nexus -U nexus_user

INSERT INTO models (name, provider, endpoint, cost_per_1k_tokens, capabilities, context_window)
VALUES ('new-model', 'local_vllm', 'http://localhost:8000', 0.0, '{"reasoning": true}', 8192);
```

## Docker Deployment (Alternative)

### Create Dockerfile for Backend

`backend/Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["gunicorn", "app.main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8001"]
```

### Create docker-compose.yml

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: nexus
      POSTGRES_USER: nexus_user
      POSTGRES_PASSWORD: your_secure_password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  backend:
    build: ./backend
    ports:
      - "8001:8001"
    environment:
      POSTGRES_URL: postgresql://nexus_user:your_secure_password@postgres:5432/nexus
      VLLM_ENDPOINT: http://vllm:8000
      CLAUDE_API_KEY: ${CLAUDE_API_KEY}
      OPENAI_API_KEY: ${OPENAI_API_KEY}
    depends_on:
      - postgres
      - vllm

  vllm:
    image: vllm/vllm-openai:latest
    runtime: nvidia
    ports:
      - "8000:8000"
    volumes:
      - ./models:/models
    command: ["--model", "/models/Qwen3-14B-GGUF"]

  frontend:
    build: ./frontend
    ports:
      - "80:80"
    depends_on:
      - backend

volumes:
  postgres_data:
```

### Deploy with Docker Compose

```bash
docker-compose up -d
```

## Troubleshooting

### Backend won't start
- Check database connection: `psql $POSTGRES_URL`
- Verify vLLM is running: `curl http://localhost:8000/health`
- Check environment variables: `env | grep POSTGRES`

### Frontend can't connect to backend
- Verify CORS settings in backend `.env`
- Check proxy configuration in `vite.config.js`
- Ensure backend is accessible: `curl http://localhost:8001/api/health`

### Models not responding
- Verify vLLM server: `curl http://localhost:8000/v1/models`
- Check model names match in database
- Review backend logs for API errors

### High latency
- Check if GPU is being used: `nvidia-smi`
- Monitor vLLM logs
- Consider using smaller models or quantized versions
- Scale horizontally with load balancer

## Performance Tuning

### Database
```sql
-- Add indexes for common queries
CREATE INDEX idx_telemetry_timestamp ON telemetry_logs(timestamp DESC);
CREATE INDEX idx_telemetry_model ON telemetry_logs(selected_model);
CREATE INDEX idx_models_active ON models(is_active);
```

### Backend
- Increase Gunicorn workers: `-w 8` for 8 CPU cores
- Enable connection pooling in SQLAlchemy
- Use Redis for caching coordinator decisions

### vLLM
- Use tensor parallelism for larger models: `--tensor-parallel-size 2`
- Optimize batch size: `--max-num-seqs 32`
- Enable KV cache: `--enable-prefix-caching`

## Security Checklist

- [ ] Change default PostgreSQL password
- [ ] Use HTTPS in production
- [ ] Set strong secret keys
- [ ] Enable firewall (ufw/firewalld)
- [ ] Regularly update dependencies
- [ ] Implement rate limiting
- [ ] Use environment variables for secrets
- [ ] Regular database backups
- [ ] Monitor access logs
- [ ] Restrict database access to backend only

## Support

For issues and questions:
- GitHub Issues: https://github.com/yourusername/nexus-llm/issues
- Documentation: See README.md

## License

MIT License - See LICENSE file
