# SafeStay Deployment Guide

This guide covers deploying SafeStay to production.

## Deploy the frontend on Vercel and the API on Railway

SafeStay has a Next.js frontend and a FastAPI backend that depends on PostgreSQL with
pgvector and Redis. Deploying only the frontend to Vercel will not make the API work;
host the backend and its data services separately.

### 1. Create Railway services

1. In Railway, create a project and add PostgreSQL and Redis services.
2. Use a PostgreSQL 16 service that supports pgvector. The API creates the `vector`
   extension on startup; confirm that `CREATE EXTENSION vector` is supported.
3. Add a service from the `riyaraj-web/SafeStay` GitHub repository for the API.
   Set its **Root Directory** to `/backend`; Railway will build the included Dockerfile.
4. Add these variables to the API service. Update `Postgres` and `Redis` in the
   references if your Railway services have different names:

   ```text
   DATABASE_URL=${{Postgres.DATABASE_URL}}
   REDIS_URL=${{Redis.REDIS_URL}}
   SECRET_KEY=<a unique, randomly generated secret>
   ENVIRONMENT=production
   AI_PROVIDER=mock
   ```

   Railway supplies `PORT` automatically. The Dockerfile uses it. Do not commit
   production secrets or paste them into GitHub.
5. Generate a public domain for the API service and check `https://<api-domain>/health`.

### 2. Import the frontend into Vercel

1. From the Vercel dashboard, choose **Add New → Project** and import
   `riyaraj-web/SafeStay`.
2. Set **Root Directory** to `frontend` and keep the detected Next.js framework and
   default build settings.
3. Add this environment variable for Production:

   ```text
   NEXT_PUBLIC_API_URL=https://<api-domain>
   ```

   Use the Railway API domain with no trailing slash. Redeploy after saving
   environment variables.
4. Copy the deployed Vercel site's exact origin (scheme and hostname, no path).
   Set the Railway API variable `CORS_ORIGINS` to that origin, then redeploy the API:

   ```text
   CORS_ORIGINS=https://<your-vercel-domain>
   ```

   For multiple allowed sites, separate origins with commas. Only add origins you
   control.

### 3. Optional demo listings

All built-in listings and safety information are synthetic and for demonstration
only. If you want sample listings in the deployed app, run this once from the Railway
API service shell:

```text
python -m app.scripts.seed_data
```

In production the seed command skips the built-in demo accounts, but still adds
synthetic listings and area data. Do not use them to make real rental decisions.

If agent answers should use a live LLM instead of the default mock provider, set
`AI_PROVIDER` and the corresponding provider API key as Railway service variables.

## Production Checklist

### 1. Environment Variables

Update `.env` for production:

```bash
# Generate secure keys
JWT_SECRET_KEY=$(openssl rand -base64 32)

# Set production database URL
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/dbname

# Set Redis URL
REDIS_URL=redis://redis-host:6379/0

# Add your API keys
GROQ_API_KEY=your_actual_groq_key
GEMINI_API_KEY=your_actual_gemini_key
AI_PROVIDER=groq

# Set environment
ENVIRONMENT=production

# Update frontend URL
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
```

### 2. Database Setup

```bash
# Run migrations
alembic upgrade head

# For a real production service, use verified data sources.
# Synthetic data is for demo deployments only; see "Optional demo listings" above.
```

### 3. Security Hardening

**Backend:**
- [ ] Change JWT secret to strong random value
- [ ] Enable HTTPS only
- [ ] Set up proper CORS origins
- [ ] Configure rate limiting appropriately
- [ ] Enable database SSL
- [ ] Set up Redis password
- [ ] Review and harden all endpoints
- [ ] Enable logging and monitoring

**Frontend:**
- [ ] Build for production: `npm run build`
- [ ] Enable CSP headers
- [ ] Configure proper error boundaries
- [ ] Set up analytics (optional)

### 4. Docker Production Build

Update `docker-compose.yml` or create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  api:
    build:
      context: ./backend
      dockerfile: Dockerfile
    environment:
      - ENVIRONMENT=production
    command: gunicorn app.main:app -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000 --workers 4
    restart: unless-stopped

  web:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    command: npm start
    restart: unless-stopped

  postgres:
    image: pgvector/pgvector:pg16
    volumes:
      - postgres_data:/var/lib/postgresql/data
    environment:
      - POSTGRES_PASSWORD=${POSTGRES_PASSWORD}
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    command: redis-server --requirepass ${REDIS_PASSWORD}
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.prod.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    restart: unless-stopped
```

### 5. SSL Certificate

```bash
# Using Let's Encrypt
certbot certonly --standalone -d yourdomain.com -d api.yourdomain.com
```

### 6. Nginx Configuration

Create `nginx.prod.conf`:

```nginx
events {
    worker_connections 1024;
}

http {
    upstream api {
        server api:8000;
    }

    upstream web {
        server web:3000;
    }

    # Redirect HTTP to HTTPS
    server {
        listen 80;
        server_name yourdomain.com api.yourdomain.com;
        return 301 https://$server_name$request_uri;
    }

    # API
    server {
        listen 443 ssl http2;
        server_name api.yourdomain.com;

        ssl_certificate /etc/nginx/ssl/fullchain.pem;
        ssl_certificate_key /etc/nginx/ssl/privkey.pem;

        location / {
            proxy_pass http://api;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            
            # SSE support
            proxy_buffering off;
            proxy_cache off;
            proxy_set_header Connection '';
            proxy_http_version 1.1;
            chunked_transfer_encoding off;
        }
    }

    # Frontend
    server {
        listen 443 ssl http2;
        server_name yourdomain.com;

        ssl_certificate /etc/nginx/ssl/fullchain.pem;
        ssl_certificate_key /etc/nginx/ssl/privkey.pem;

        location / {
            proxy_pass http://web;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
}
```

### 7. Monitoring & Logging

**Application Logs:**
```bash
# View logs
docker-compose logs -f api
docker-compose logs -f web

# Export logs
docker-compose logs api > api.log
```

**Metrics:**
- Set up Prometheus + Grafana for metrics
- Monitor API response times
- Track agent execution metrics
- Monitor database performance
- Track error rates

**Alerts:**
- Set up alerts for API errors
- Monitor database connection pool
- Track Redis memory usage
- Alert on high latency

### 8. Backup Strategy

**Database:**
```bash
# Backup
docker-compose exec postgres pg_dump -U safestay safestay > backup.sql

# Restore
docker-compose exec -T postgres psql -U safestay safestay < backup.sql

# Automated backups
# Add to crontab:
0 2 * * * docker-compose exec postgres pg_dump -U safestay safestay | gzip > /backups/safestay-$(date +\%Y\%m\%d).sql.gz
```

**Redis:**
```bash
# Redis automatically creates dump.rdb
# Copy it for backups
docker-compose exec redis redis-cli SAVE
docker cp safestay_redis_1:/data/dump.rdb ./backup/
```

### 9. Scaling

**Horizontal Scaling:**
```yaml
# docker-compose.prod.yml
services:
  api:
    deploy:
      replicas: 4
    # ... rest of config
```

**Load Balancing:**
- Use nginx upstream with multiple API instances
- Configure health checks
- Set up session affinity if needed

### 10. Performance Optimization

**Backend:**
- Enable Redis caching for tool results
- Use connection pooling (already configured)
- Enable database query logging to identify slow queries
- Consider read replicas for database

**Frontend:**
- Build with `npm run build`
- Enable Next.js static optimization
- Use CDN for static assets
- Enable compression in nginx

### 11. Production Data

**Important:** Replace synthetic data with real data:

1. Remove seed_data.py execution
2. Integrate with real listing sources
3. Implement proper data validation
4. Set up data refresh pipelines
5. Add data quality checks

### 12. Health Checks

Add health check endpoint monitoring:

```bash
# Check API health
curl https://api.yourdomain.com/health

# Monitor with uptime service
# Options: UptimeRobot, Pingdom, StatusCake
```

### 13. Cost Optimization

- Monitor LLM API usage and costs
- Implement caching for repeated queries
- Set up budget alerts
- Consider batch processing for non-urgent tasks

## Deployment Platforms

### AWS

1. Use ECS or EKS for containers
2. RDS for PostgreSQL
3. ElastiCache for Redis
4. ALB for load balancing
5. CloudWatch for monitoring

### Google Cloud

1. Cloud Run for containers
2. Cloud SQL for PostgreSQL
3. Memorystore for Redis
4. Cloud Load Balancing
5. Cloud Monitoring

### Azure

1. Container Instances or AKS
2. Azure Database for PostgreSQL
3. Azure Cache for Redis
4. Application Gateway
5. Azure Monitor

### DigitalOcean

1. App Platform or Kubernetes
2. Managed PostgreSQL
3. Managed Redis
4. Load Balancers
5. Built-in monitoring

## Post-Deployment

1. **Monitor for 24 hours** - Watch logs and metrics
2. **Test all critical paths** - Agent runs, auth, listings
3. **Verify SSL certificates** - Check expiry dates
4. **Test disaster recovery** - Ensure backups work
5. **Document runbooks** - Create operations guides
6. **Set up alerts** - Configure notification channels
7. **Performance baseline** - Record normal metrics
8. **Security scan** - Run vulnerability scans

## Rollback Plan

If issues occur:

```bash
# Stop services
docker-compose down

# Restore database backup
docker-compose exec -T postgres psql -U safestay safestay < backup.sql

# Deploy previous version
git checkout <previous-tag>
docker-compose up --build -d

# Verify health
curl http://localhost:8000/health
```

## Maintenance

**Weekly:**
- Review error logs
- Check disk space
- Monitor API costs

**Monthly:**
- Update dependencies
- Review security advisories
- Optimize database
- Review and clean old data

**Quarterly:**
- Security audit
- Performance review
- Backup restoration test
- Update documentation

---

For questions or issues, refer to README.md or create an issue.
