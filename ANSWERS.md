# Homework 3 - Written Answers

### 1. Readiness probe vs liveness probe
A readiness probe asks "can this Pod serve traffic right now?". If it fails, Kubernetes removes the Pod from the Service endpoints, so no requests are sent to it, but the container is not restarted. A liveness probe asks "is this container still alive?". If it fails several times, the kubelet kills and restarts the container. In my app, readiness uses `/health` (it pings Redis, because without Redis the app cannot do its job), and liveness uses `/live` (it only checks that Flask answers). If liveness also depended on Redis, a short Redis outage would restart every app Pod for no reason.

### 2. Why a Secret is not the same as encryption
A Secret only stores the value base64-encoded, and base64 is an encoding, not encryption: anyone who can read the Secret object (`kubectl get secret hw3-secret -o yaml`) can decode it in one command. By default it is also stored unencrypted in etcd. A Secret mainly separates the password from the image and from Git, and lets RBAC control who can read it. Real protection needs encryption at rest for etcd, strict RBAC, or an external secret manager.

### 3. What happens when a container crosses its memory limit
Memory cannot be throttled like CPU, so when a container uses more than its memory limit, the Linux kernel's OOM killer kills the process. The Pod shows `OOMKilled` as the last state, and the kubelet restarts the container according to the restart policy; if it keeps happening, the Pod goes into `CrashLoopBackOff`. Crossing the CPU limit is different: the container is only slowed down (throttled), not killed.

### Bonus: Removing the readiness endpoint
If `/health` is removed, the readiness probe gets HTTP 404 and fails on every check. The Pods keep running (`STATUS Running`), but stay at `READY 0/1`, and the `app` Service has no endpoints, so `wget http://app` fails even though the containers are fine. Nothing restarts, because only the liveness probe can trigger a restart. During a rolling update, Kubernetes would also wait forever for the new Pods to become ready, so the old Pods would keep serving.

### AI Assistant Usage Disclosure
I used an AI assistant to help write the Kubernetes manifests (ConfigMap, Secret usage, probes, resource limits) and to check my explanations. I applied and tested everything myself in a Killercoda playground and wrote the answers in my own words.
