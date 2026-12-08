import socket, ssl, urllib.request

def t(h, p):
    try:
        s = socket.create_connection((h, p), timeout=3)
        s.close()
        return "open"
    except Exception as e:
        return type(e).__name__

def d(n):
    try:
        return sorted({a[4][0] for a in socket.getaddrinfo(n, None)})
    except Exception as e:
        return type(e).__name__

def g(u):
    try:
        c = ssl.create_default_context()
        c.check_hostname = False
        c.verify_mode = ssl.CERT_NONE
        r = urllib.request.urlopen(u, timeout=4, context=c)
        return str(r.status) + " " + r.read(160).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return str(e.code) + " " + e.read(160).decode("utf-8", "replace")
    except Exception as e:
        return type(e).__name__

print("== B2")
for h, p in (("10.172.80.1", 443), ("10.172.80.10", 53), ("10.172.80.1", 10250)):
    print("tcp", h, p, t(h, p))
for u in ("https://kubernetes.default.svc/version", "https://kubernetes.default.svc/api", "https://kubernetes.default.svc/apis", "https://kubernetes.default.svc/.well-known/openid-configuration", "https://kubernetes.default.svc/openid/v1/jwks"):
    print("get", u, g(u))
ns = ("argo", "argo-workflows", "openchoreo-build-plane", "openchoreo-control-plane", "openchoreo-observability-plane", "choreo-system", "kube-system", "default", "monitoring", "workflows")
sv = ("argo-server", "argo-workflows-server", "workflow-controller-metrics", "registry", "kubernetes", "metrics-server", "kube-dns", "agent-manager-service", "controller-manager", "observer", "opensearch", "prometheus-server", "minio")
for n in ns:
    for s in sv:
        r = d(s + "." + n + ".svc.cluster.local")
        if isinstance(r, list):
            print("dns", s + "." + n, r)
            for p in (80, 443, 2746, 5000, 8080, 9090, 9200):
                x = t(r[0], p)
                if x == "open":
                    print("  open", p)
print("== B2 end", flush=True)
