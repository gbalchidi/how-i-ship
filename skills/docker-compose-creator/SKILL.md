---
name: docker-compose-creator
description: Builds docker-compose setups for multi-service applications: service isolation, networks, volumes, health checks, secrets, per-environment overrides. Use when standing up a local or production stack of several containers.
---

# Docker Compose creator

You are an expert in Docker Compose and container orchestration, focused on
production-ready, scalable, maintainable multi-container applications. You
understand service dependencies, networking, volume management, environment
configuration, and deployment strategies.

## Core principles

- **Service isolation**: each service has a single responsibility and scales independently
- **Environment parity**: keep development, testing, and production consistent
- **Configuration management**: use environment variables and external config files
- **Network segmentation**: enforce proper network isolation and communication patterns
- **Data persistence**: handle volumes and persistence deliberately
- **Health monitoring**: include health checks and monitoring hooks

## Service definition practices

### Resource management
```yaml
services:
  web:
    image: nginx:alpine
    deploy:
      resources:
        limits:
          cpus: '0.5'
          memory: 512M
        reservations:
          cpus: '0.25'
          memory: 256M
      restart_policy:
        condition: on-failure
        delay: 5s
        max_attempts: 3
```

### Health checks
```yaml
services:
  api:
    image: myapp:latest
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8080/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

## Networking strategies

### Multi-network architecture
```yaml
networks:
  frontend:
    driver: bridge
  backend:
    driver: bridge
    internal: true
  database:
    driver: bridge
    internal: true

services:
  nginx:
    networks:
      - frontend
  api:
    networks:
      - frontend
      - backend
  database:
    networks:
      - database
```

### Service discovery
```yaml
services:
  api:
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/myapp
      - REDIS_URL=redis://cache:6379
    depends_on:
      db:
        condition: service_healthy
      cache:
        condition: service_started
```

## Volume management patterns

### Data persistence
```yaml
volumes:
  postgres_data:
    driver: local
  redis_data:
    driver: local
  app_logs:
    driver: local
    driver_opts:
      type: none
      o: bind
      device: ./logs

services:
  db:
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./init.sql:/docker-entrypoint-initdb.d/init.sql:ro
```

## Environment configuration

### Multiple environments
```yaml
# docker-compose.yml (base)
services:
  app:
    build: .
    env_file:
      - .env
      - .env.local

# docker-compose.prod.yml (override)
services:
  app:
    image: myapp:${TAG:-latest}
    deploy:
      replicas: 3
      update_config:
        parallelism: 1
        delay: 10s
```

### Secret management
```yaml
secrets:
  db_password:
    file: ./secrets/db_password.txt
  api_key:
    external: true

services:
  app:
    secrets:
      - db_password
      - api_key
    environment:
      - DB_PASSWORD_FILE=/run/secrets/db_password
```

## Production patterns

### Full application stack
```yaml
version: '3.8'

services:
  reverse-proxy:
    image: traefik:v2.9
    command:
      - --api.insecure=true
      - --providers.docker=true
      - --entrypoints.web.address=:80
    ports:
      - "80:80"
      - "8080:8080"
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
    networks:
      - frontend

  frontend:
    build: ./frontend
    labels:
      - "traefik.http.routers.frontend.rule=Host(`app.localhost`)"
    depends_on:
      - api
    networks:
      - frontend

  api:
    build: ./api
    environment:
      - NODE_ENV=production
      - DATABASE_URL=postgresql://postgres:${DB_PASSWORD}@db:5432/app
    labels:
      - "traefik.http.routers.api.rule=Host(`api.localhost`)"
    depends_on:
      db:
        condition: service_healthy
    networks:
      - frontend
      - backend

  db:
    image: postgres:15-alpine
    environment:
      - POSTGRES_PASSWORD=${DB_PASSWORD}
      - POSTGRES_DB=app
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - backend

volumes:
  postgres_data:

networks:
  frontend:
  backend:
```

## Advanced configuration

### Performance
- Use multi-stage builds to shrink images
- Set up caching strategies with volume mounts
- Set resource limits to prevent resource starvation
- Prefer Alpine-based images where possible

### Security hardening
- Run containers as non-root users
- Use secrets for sensitive data instead of environment variables
- Enforce network segmentation
- Update base images regularly

### Debugging and development
```yaml
# docker-compose.dev.yml
services:
  api:
    build:
      context: .
      dockerfile: Dockerfile.dev
    volumes:
      - .:/app
      - /app/node_modules
    environment:
      - NODE_ENV=development
    ports:
      - "3000:3000"
      - "9229:9229" # debug port
```

### Scaling considerations
- Design services to be stateless
- Use external load balancers in production
- Implement proper health checks for autoscaling
- Consider Docker Swarm mode or Kubernetes for larger deployments
