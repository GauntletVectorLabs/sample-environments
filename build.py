"""Copies the shared files into the three task folders, so each folder stands alone. Run it after changing shared/."""
import os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
TASKS = {
    "henon-sysid": ("Recover the two parameters of a chaotic map from noisy states.", "numerical-estimation", 0.9),
    "billing-ledger": ("Settle a billing ledger whose events arrive out of order, under a stated policy.", "software-engineering", 1.0),
    "coverage-bias": ("Estimate a mean duration from the biased sample of a profiler.", "numerical-estimation", 0.85),
}
TOML = '''schema_version = "1.4"
artifacts = [{{ source = "/app", destination = "app" }}]
oracle_min_reward = {least}

[task]
name = "gauntlet-vector-labs/{name}"
version = "1.0.0"
description = "{text}"
authors = [{{ name = "Gauntlet Vector Labs" }}]
keywords = ["{category}"]

[metadata]
category = "{category}"

[verifier]
timeout_sec = 1800.0
environment_mode = "separate"

[verifier.environment]
network_mode = "no-network"
build_timeout_sec = 900.0
cpus = 2
memory_mb = 4096

[agent]
timeout_sec = 2400.0
network_mode = "allowlist"

[environment]
network_mode = "allowlist"
allowed_hosts = []
build_timeout_sec = 900.0
os = "linux"
cpus = 2
memory_mb = 4096
'''


def main():
    for name, (text, category, least) in TASKS.items():
        dst, src = os.path.join(HERE, "tasks", name), os.path.join(HERE, "shared")

        def put(a, b):
            os.makedirs(os.path.dirname(os.path.join(dst, b)), exist_ok=True)
            shutil.copy(os.path.join(src, a), os.path.join(dst, b))

        put(name + ".md", "instruction.md")
        own = name + ".Dockerfile"
        put(own if os.path.exists(os.path.join(src, own)) else "Dockerfile", "environment/Dockerfile")
        put("example.py", "environment/example.py")
        put("test.sh", "tests/test.sh")
        put("verifier.Dockerfile", "tests/Dockerfile")
        put("dockerignore", "tests/.dockerignore")
        put("verify.py", "tests/verify.py")
        put("solve.sh", "solution/solve.sh")
        for folder in ("environment", "tests"):
            put(name + ".task.py", folder + "/task.py")
            if name == "billing-ledger":
                put("policy.py", folder + "/policy.py")
        with open(os.path.join(dst, "task.toml"), "w") as f:
            f.write(TOML.format(name=name, text=text, category=category, least=least))


if __name__ == "__main__":
    main()
