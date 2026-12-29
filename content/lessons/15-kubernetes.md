title: Kubernetes, GPUs and delivery
group: Serving
summary: GPU Operator, scheduling, Helm, Terraform, CI/CD, model releases, canaries and rollback.

## How a pod gets a GPU

1. The **NVIDIA GPU Operator** installs and manages the driver, container toolkit, device plugin, feature discovery and DCGM exporter.
2. The **device plugin** tells the kubelet about GPUs, which appear as `nvidia.com/gpu`.
3. A pod requests them, and the scheduler finds a node with enough free.
4. The container runtime exposes those devices inside the container.

**Dynamic Resource Allocation** (DRA) became generally available in Kubernetes 1.34. A pod uses a `ResourceClaim` to ask for a device by its attributes, such as memory or topology, rather than only by count. Check that your driver and platform support it.

### Sharing a GPU

| Method | Memory isolation | Suits |
|---|---|---|
| MIG | Yes, in hardware | Several small models or tenants on supported GPUs |
| Time-slicing | No | Development and bursty light work |
| MPS | Limited | Cooperating processes from one trusted team |

### When a GPU pod stays Pending

Work outwards in this order: pod events, node allocatable resources, taints and tolerations, device plugin logs, driver status with `nvidia-smi` on the node, and finally kernel logs for XID errors.

```bash
kubectl describe pod "$POD"
kubectl get node "$NODE" -o jsonpath='{.status.allocatable}'
kubectl logs -n gpu-operator -l app=nvidia-device-plugin-daemonset
```

Use taints to keep ordinary pods off GPU nodes. Prefer bin-packing so that whole nodes stay free for large models. Multi-node jobs need **gang scheduling**, which starts all pods or none.

## Running a model server

```yaml
apiVersion: apps/v1
kind: Deployment
metadata: { name: assistant-v3 }
spec:
  replicas: 3
  strategy: { rollingUpdate: { maxUnavailable: 0, maxSurge: 1 } }
  selector: { matchLabels: { app: assistant, release: v3 } }
  template:
    metadata: { labels: { app: assistant, release: v3 } }
    spec:
      terminationGracePeriodSeconds: 180
      tolerations: [{ key: nvidia.com/gpu, operator: Exists, effect: NoSchedule }]
      containers:
        - name: engine
          image: registry.example.com/engine@sha256:<digest>
          args: ["--model", "/models/assistant-v3"]
          ports: [{ containerPort: 8000 }]
          resources: { limits: { nvidia.com/gpu: 1 } }
          startupProbe:                       # loading weights can take minutes
            httpGet: { path: /health, port: 8000 }
            periodSeconds: 10
            failureThreshold: 90
          readinessProbe:
            httpGet: { path: /health, port: 8000 }
          volumeMounts: [{ name: models, mountPath: /models, readOnly: true }]
      volumes:
        - name: models
          persistentVolumeClaim: { claimName: model-store }
```

- The startup probe stops Kubernetes from killing a pod that is still loading.
- `maxSurge: 1` needs a spare GPU. Without one, the rollout waits forever.
- On shutdown, stop accepting requests and finish active streams within the grace period.
- Scale on queue depth, running requests or KV-cache use. CPU and GPU utilisation are poor signals. KEDA can scale on Prometheus metrics.
- Cold starts are mostly image pulls and weight loading. Cache weights on local disk and pre-pull images.

## Infrastructure as code

**Terraform** manages clusters, node pools, networks and storage. Keep state remote, locked and encrypted, because it can contain secrets. Review the plan before applying, and split state so one mistake cannot reach everything. **Helm** packages Kubernetes manifests with values per environment. **Argo CD** keeps the cluster matching Git, so a rollback is a revert and drift is visible.

## The release path

```text
candidate weights
  → verify source, hash and licence → scan (safetensors only)
  → package: weights + tokenizer + template + engine image + flags
  → register an immutable version with its evaluation results
  → quality gate → safety gate → performance gate against the current release
  → staging → shadow → canary 5% → 25% → 100%
  → watch → retire the old version
```

| Strategy | Strength | Cost |
|---|---|---|
| Rolling | Simple | Two versions mix, rollback is slower |
| Canary | Limits impact, real evidence | Needs good metrics and routing |
| Blue/green | Instant switch back | Twice the GPUs during the change |

Pin a conversation to one version, so its behaviour does not change halfway. Automate rollback on error rate, latency and safety signals. Rehearse it: a rollback that has never been tested is only a hope.

Performance regression tests belong in the pipeline. Replay a fixed workload on the same hardware type, and compare p95 TTFT, time between tokens and goodput with the current release, allowing for measured noise.

Q: A rollout of a new model is stuck. What do you check?
A: Whether the new pod is pending or failing to become ready. Pending usually means no spare GPU for the surge pod. Not ready may mean slow loading against a short startup probe, a failed download or out-of-memory at start. Events and container logs separate these quickly.

Q: How do you make model releases reproducible?
A: Reference everything by digest: weights, tokenizer, chat template, image and configuration. Store them as one registered version together with its evaluation report. Deployment then changes a single reference in Git, and rollback restores the previous one.

## Practice

Write the release path above as a CI workflow using a very small model. Make the performance gate fail on purpose, and confirm that nothing deploys.
