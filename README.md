# CENG413 HW-3: HW-2 App on Kubernetes
The Flask + Redis app from HW-2, described with Kubernetes YAML. Tested in a Killercoda Kubernetes playground.

| File | What it is |
|---|---|
| `k8s/configmap.yaml` | Settings (`APP_ENV`, `PORT`, `REDIS_HOST`, `REDIS_PORT`) |
| `k8s/redis.yaml` | Redis Deployment + Service, password from the Secret |
| `k8s/app.yaml` | Flask Deployment (2 replicas, image `ghcr.io/3emirhan/ceng413-hw3-app:1.0`) + Service |
| `.github/workflows/image.yml` | Builds the image from `Dockerfile` and pushes it to GHCR |

The Redis password is **not** in Git and **not** in the image. It is created as a Secret on the cluster.

## How to apply
```bash
git clone https://github.com/3emirhan/ceng413-hw3 && cd ceng413-hw3
kubectl create secret generic hw3-secret --from-literal=REDIS_PASSWORD=demo-password-123
kubectl apply --dry-run=client -f k8s/
kubectl apply -f k8s/
```

## How to check
```bash
kubectl get pods -o wide
kubectl describe pod -l app=hw3-app
kubectl run tmp --rm -it --image=busybox:1.37 --restart=Never -- wget -qO- http://app
kubectl run tmp --rm -it --image=busybox:1.37 --restart=Never -- wget -qO- http://app/health
```

## What I saw
- All Pods reached `1/1 Running` with 0 restarts: `redis` and both `app` replicas (one on `controlplane`, one on `node01`). See `screenshot-get-pods.png`.
- `wget -qO- http://app` from a temporary busybox Pod returned the app's JSON (`"environment": "production"`), so the Service name works inside the cluster.
- `kubectl describe pod` showed the pinned image `ghcr.io/3emirhan/ceng413-hw3-app:1.0`, the liveness probe on `/live` and the readiness probe on `/health`, requests `50m`/`64Mi` and limits `250m`/`128Mi`, the settings from ConfigMap `hw3-config`, and `REDIS_PASSWORD` taken from Secret `hw3-secret` (the value itself is not shown). See `screenshot-describe.png`.

## Clean up
```bash
kubectl delete -f k8s/ && kubectl delete secret hw3-secret
```
