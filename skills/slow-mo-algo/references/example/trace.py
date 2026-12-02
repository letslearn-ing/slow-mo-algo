# Prints the values the lesson draws, as JSON: {label: {component: value}}.
import json

N = 4
ways = []


def walk(left, path):
    if left == 0:
        ways.append(path)
        return
    for step in (1, 2):
        if step <= left:
            walk(left - step, path + [step])


walk(N, [])
out = {"all": {"ways": {str(k + 1): w for k, w in enumerate(ways)}, "tally": {"一共": len(ways)}}}
last1 = sum(1 for w in ways if w[-1] == 1)
last2 = sum(1 for w in ways if w[-1] == 2)
out["last1"] = {"tally": {"最后爬 1 级": last1}}
out["last2"] = {"tally": {"最后爬 2 级": last2}}
out["sum"] = {"tally": {"一共": last1 + last2}}
f = [None] * (N + 1)
f[1] = 1
out["f1"] = {"f": f[1:]}
f[2] = 2
out["f2"] = {"f": f[1:]}
for i in range(3, N + 1):
    f[i] = f[i - 1] + f[i - 2]
    out[f"f{i}"] = {"f": f[1:]}
big = [0, 1, 2] + [0] * 43
for i in range(3, 46):
    big[i] = big[i - 1] + big[i - 2]
out["big"] = {"big": {"n": 45, "爬法": big[45]}}
print(json.dumps(out, ensure_ascii=False))
