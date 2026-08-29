# 部署指南

## Docker

```bash
docker build -t huzjie/astraloom:latest .
docker run -p 8000:8000 huzjie/astraloom:latest
```

## docker-compose

```bash
docker-compose up -d
```

## Kubernetes

```bash
kubectl apply -f deploy/k8s/
```

## Helm

```bash
helm install astraloom deploy/helm/astraloom
```
