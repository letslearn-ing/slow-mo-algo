"""Every general statement of the script, checked on small inputs by brute force."""
import json


def all_ways(n):
    out = []

    def walk(left, path):
        if left == 0:
            out.append(path)
            return
        for step in (1, 2):
            if step <= left:
                walk(left - step, path + [step])

    walk(n, [])
    return out


out = {}
# ways ending with a 1-step are exactly the ways for n-1; ending with a 2-step, the ways for n-2
cases, bad = 0, 0
for n in range(3, 21):
    ws = all_ways(n)
    cases += len(ws)
    end1 = sorted(w[:-1] for w in ws if w[-1] == 1)
    end2 = sorted(w[:-1] for w in ws if w[-1] == 2)
    bad += end1 != sorted(all_ways(n - 1)) or end2 != sorted(all_ways(n - 2))
out["last_step_split"] = {"ok": bad == 0, "cases": cases,
                          "says": "最后一步爬 1 级的爬法，去掉最后一步正好是爬完 n-1 级的全部爬法；最后一步爬 2 级的，正好是爬完 n-2 级的"}
# the count for 45 steps: the recurrence agrees with brute force where brute force is possible
f = [0, 1, 2] + [0] * 43
for i in range(3, 46):
    f[i] = f[i - 1] + f[i - 2]
agree = all(f[n] == len(all_ways(n)) for n in range(1, 23))
out["ways_45"] = {"ok": agree and f[45] == 1836311903, "cases": 22,
                  "says": "45 级楼梯有 1836311903 种爬法，约 18 亿（递推和穷举在 1 到 22 级上一致）", "values": [f[45], 18]}
print(json.dumps(out, ensure_ascii=False))
