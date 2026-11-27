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
- `redis` and both `app` Pods reached `1/1 Running`. The app Pods became Ready only after Redis was Ready.
- `wget http://app` returned the JSON message, and `visit_count` went up by 1 on every call.
- `/health` returned `{"redis": "connected", "status": "healthy"}`.
- `kubectl describe pod` showed the image tag `1.0`, both probes, the CPU/memory requests and limits, and the env vars from `hw3-config` and `hw3-secret`.
- Screenshots: `screenshot-get-pods.png`, `screenshot-describe.png`.

## Clean up
```bash
kubectl delete -f k8s/ && kubectl delete secret hw3-secret
```
