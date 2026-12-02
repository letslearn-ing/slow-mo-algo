import sys

n = int(sys.stdin.read())


def count(left):
    if left == 0:
        return 1
    if left < 0:
        return 0
    return count(left - 1) + count(left - 2)


print(count(n))
