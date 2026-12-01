import subprocess
for c in ("pinarak-web-1", "pinarak-app-1"):
    r = subprocess.run(["docker", "inspect", c, "--format", "{{.Config.Image}} | {{.State.StartedAt}}"], capture_output=True, text=True)
    print(c, "->", r.stdout.strip(), r.stderr.strip()[:200])
