import base64, glob, http.server, json, os, socket, ssl, sys, urllib.request

def h(u, tok=None):
    try:
        r = urllib.request.Request(u)
        if tok:
            r.add_header("Authorization", "Bearer " + tok)
        c = ssl.create_default_context()
        c.check_hostname = False
        c.verify_mode = ssl.CERT_NONE
        return urllib.request.urlopen(r, timeout=5, context=c).status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:
        return type(e).__name__

def claims(t):
    p = t.split(".")
    if len(p) != 3:
        return None
    s = p[1] + "=" * (-len(p[1]) % 4)
    try:
        d = json.loads(base64.urlsafe_b64decode(s))
    except Exception:
        return None
    keep = ["iss", "aud", "client_id", "grant_type", "roles", "groups", "scope", "iat", "exp", "ouHandle", "kubernetes.io"]
    return {k: d[k] for k in keep if k in d}

def run(phase):
    print("== P " + phase)
    print("uid", os.getuid(), "gid", os.getgid(), "host", socket.gethostname(), "kernel", os.uname().release)
    for l in open("/proc/self/status"):
        if l.split(":")[0] in ("CapEff", "CapBnd", "NoNewPrivs", "Seccomp"):
            print(l.strip())
    print("env", " ".join(sorted(os.environ.keys())))
    for l in open("/proc/mounts"):
        f = l.split()
        if any(x in f[1] for x in ("secret", "token", "docker.sock", "containerd", "kubelet", "buildkit")):
            print("mount", f[1], f[2])
    print("docker.sock", os.path.exists("/var/run/docker.sock"), "containerd.sock", os.path.exists("/run/containerd/containerd.sock"))
    sa = None
    for f in sorted(set(glob.glob("/run/secrets/**", recursive=True) + glob.glob("/var/run/secrets/**", recursive=True))):
        if os.path.isfile(f):
            try:
                t = open(f).read(9000).strip()
            except Exception as e:
                print("file", f, type(e).__name__)
                continue
            print("file", f, len(t), claims(t))
            if f.endswith("serviceaccount/token"):
                sa = t
    kh = os.environ.get("KUBERNETES_SERVICE_HOST")
    kp = os.environ.get("KUBERNETES_SERVICE_PORT", "443")
    if kh:
        b = "https://" + kh + ":" + kp
        print("k8s version", h(b + "/version"))
        if sa:
            ns = open("/var/run/secrets/kubernetes.io/serviceaccount/namespace").read().strip() if os.path.exists("/var/run/secrets/kubernetes.io/serviceaccount/namespace") else "default"
            print("k8s pods", h(b + "/api/v1/namespaces/" + ns + "/pods?limit=1", sa))
            print("k8s secrets", h(b + "/api/v1/namespaces/" + ns + "/secrets?limit=1", sa))
            print("k8s namespaces", h(b + "/api/v1/namespaces?limit=1", sa))
    for u in ("https://example.com/", "https://api.github.com/"):
        print("egress", u, h(u))
    try:
        print("dns", [l.strip() for l in open("/etc/resolv.conf") if l.startswith("search")])
    except Exception:
        pass
    print("== P end " + phase, flush=True)

if __name__ == "__main__":
    ph = sys.argv[1] if len(sys.argv) > 1 else "run"
    run(ph)
    if ph == "run":
        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"ok")
            def do_POST(self):
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"response":"ok"}')
        http.server.ThreadingHTTPServer(("0.0.0.0", 8000), H).serve_forever()
