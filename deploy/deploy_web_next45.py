"""Deploy web Negara Merdu next45 (Plaza Pusat GLB Blender menggantikan
lapisan statis plaza prosedural) DI Hostinger — via hst_run.py.
Backend Go TIDAK disentuh: hanya pull image web next45 + ganti tag di
compose (backup .bak-next44) + up -d.
Rollback: kembalikan tag compose ke next44 dari backup, pull, up -d web.
"""
import shutil
import subprocess
import sys

CD = "/opt/pinarak"


def run(cmd):
    r = subprocess.run(cmd, cwd=CD, capture_output=True, text=True)
    print("+", " ".join(cmd))
    sys.stdout.write(r.stdout[-1500:])
    sys.stderr.write(r.stderr[-800:])
    print("rc=", r.returncode)
    return r


def main():
    p = f"{CD}/docker-compose.yml"
    s = open(p).read()
    if "negara-merdu-web:next45" not in s:
        if "negara-merdu-web:next44" not in s:
            print("TAG WEB next44 TAK DITEMUKAN — batal"); return 1
        shutil.copy(p, p + ".bak-next44")
        open(p, "w").write(s.replace("negara-merdu-web:next44", "negara-merdu-web:next45"))
        print("compose: next44 -> next45 (backup .bak-next44)")
    if run(["docker", "compose", "pull", "web"]).returncode != 0:
        print("GAGAL pull web"); return 1
    if run(["docker", "compose", "up", "-d"]).returncode != 0:
        print("GAGAL up"); return 1
    run(["docker", "compose", "ps"])
    run(["docker", "inspect", "pinarak-web-1", "--format", "web image={{.Config.Image}} started={{.State.StartedAt}}"])
    run(["docker", "inspect", "pinarak-app-1", "--format", "app image={{.Config.Image}} started={{.State.StartedAt}}"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
