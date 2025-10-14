# Movie Admin Backend (FastAPI + PostgreSQL + pgAdmin on Kubernetes)

## Overview
A FastAPI backend, PostgreSQL database, and pgAdmin UI deployed to a local Kubernetes (kind) cluster. Also includes a docker‑compose setup for local development.

## Architecture
Components (namespace: `movie-admin`):
- PostgreSQL (Service: `postgres`, Port: 5432, PVC for data)
- pgAdmin (Service: `pgadmin`, NodePort 30500)
- Backend API (Service: `movie-backend`, NodePort 30080)  
Adjust ports in manifests if you changed the container port (Dockerfile default should match).

## Prerequisites
- Docker
- kind (https://kind.sigs.k8s.io/)
- kubectl
- (Optional) Docker Hub account (if pushing images instead of loading into kind)

## 1. Build Backend Image
Use a versioned tag (avoid `latest` to reduce pull issues).

```bash
docker login
docker build -t <your-dockerhub-username>/movie-admin-be:1.0.0 .
docker push <your-dockerhub-username>/movie-admin-be:1.0.0
```


## 2. Create / Verify Cluster
```bash
kind create cluster --name movie-admin
kubectl cluster-info
```

## 3. Deploy Database + pgAdmin
```bash
kubectl apply -f k8s/k8s-postgres-pgadmin.yaml
kubectl get pods -n movie-admin
```

## 4. Deploy Backend
Update `k8s/k8s-backend.yaml`:
- image: (your image tag)
- containerPort / Service ports consistent with Dockerfile (80 or 8000)

Apply:
```bash
kubectl apply -f k8s/k8s-backend.yaml
kubectl get pods -n movie-admin
```
Restart after image updates:
```bash
kubectl rollout restart deployment/movie-backend -n movie-admin
```
## 4.1 Redeploy after code changes (Docker Hub)
Build, tag, and push a new image version:
```bash
docker build -t <your-dockerhub-username>/movie-admin-be:1.0.1 .
docker push <your-dockerhub-username>/movie-admin-be:1.0.1
```

Update the running Deployment to the new image and watch rollout:
```bash
kubectl set image -n movie-admin deployment/movie-backend \
  movie-admin-backend=<your-dockerhub-username>/movie-admin-be:1.0.1
kubectl rollout status -n movie-admin deployment/movie-backend
kubectl get pods -n movie-admin -w
```

Verify logs:
```bash
kubectl logs -n movie-admin deploy/movie-backend
```

Rollback (if needed):
```bash
kubectl rollout undo -n movie-admin deployment/movie-backend
```


## 5. Access Services
- Backend (NodePort): http://localhost:30080  
  (kind NodePorts are reachable on host)
- pgAdmin (NodePort): http://localhost:30500  
  Login: `admin@admin.com` / `admin123`
- Optional port-forward (alternative):
```bash
kubectl port-forward -n movie-admin svc/movie-backend 8000:80
kubectl port-forward -n movie-admin svc/pgadmin 8080:80
```

## 6. Database Connection
Inside cluster (backend → Postgres):
```
postgresql://admin:admin123@postgres:5432/movies_db
```
Fully qualified:
```
postgresql://admin:admin123@postgres.movie-admin.svc.cluster.local:5432/movies_db
```

## 7. Seeding / Creating Table (Raw SQL)
If no migrations system yet:
```sql
CREATE TABLE IF NOT EXISTS movie (
  id BIGSERIAL PRIMARY KEY,
  title VARCHAR(255) NOT NULL,
  description TEXT,
  year INT
);

INSERT INTO movie (title, description, year) VALUES
 ('The Matrix','Simulated reality.',1999),
 ('Inception','Dream heist.',2010)
ON CONFLICT DO NOTHING;
```
Run via:
```bash
kubectl exec -it -n movie-admin deploy/postgres -- psql -U admin -d movies_db -c "SELECT 1;"
```
Or use pgAdmin UI → Query Tool.

(If you use SQLModel `metadata.create_all`, ensure the table does not already exist with missing columns; drop first in dev.)

## 8. Local Development (docker-compose)
Quick start without Kubernetes:
```bash
docker compose -f database/postgresql.docker-compose.yml up -d
# Backend (if you run locally)
fastapi dev movie-management/main.py
```
Connection string (compose):
```
postgresql://admin:admin123@localhost:5432/movies_db
```


## 9. Logs and Debug
```bash
kubectl logs -n movie-admin deploy/movie-backend
kubectl logs -n movie-admin deploy/postgres
kubectl describe pod -n movie-admin -l app=movie-backend
```

## 10. Troubleshooting
ErrImagePull / ImagePullBackOff:
- Use version tag
- Ensure image exists (push or `kind load docker-image`)
- Set `imagePullPolicy: IfNotPresent`

Port mismatch:
- Dockerfile port must match `containerPort` and Service `targetPort`.

Database connection errors:
- Confirm Postgres pod Ready
- Check `DATABASE_URL`
- Test with `kubectl exec` and psql.

Table missing column (e.g. “id”):
- Table created manually without column; drop and recreate in dev or migrate.

## 11. Cleanup
```bash
kubectl delete namespace movie-admin
kind delete cluster --name movie-admin
```

## 12. Suggested Improvements
- Use Secrets for credentials
- Add liveness/readiness probes
- Introduce Alembic migrations
- Add ConfigMap for app settings
- Implement proper logging & health endpoint

---
Replace placeholders (`<your-dockerhub-username>`) before running commands.
