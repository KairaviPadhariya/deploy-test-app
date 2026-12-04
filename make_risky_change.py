"""Creates a LARGE, multi-area commit that still builds and passes tests.

It touches: many source files, a config file, requirements.txt and the
Dockerfile (comment-only edits, so the image still builds). These are the
signals the ML model sees: files_changed, insertions, dockerfile_changed,
dependency_changed, config_changed, short commit message.
"""
import os

os.makedirs("generated", exist_ok=True)
for i in range(25):
    with open(f"generated/module_{i}.py", "w") as f:
        for j in range(60):
            f.write(f"def func_{i}_{j}(x):\n    return x * {j} + {i}\n\n")

with open("generated/settings.yaml", "w") as f:
    f.write("\n".join(f"key_{n}: value_{n}" for n in range(80)) + "\n")

with open("requirements.txt", "a") as f:
    f.write("# risky-change: dependency file touched\n")

with open("Dockerfile", "a") as f:
    f.write("# risky-change: Dockerfile touched\n")

print("done. Now: git add -A && git commit -m wip && git push")
