def main():
    seen = {}
    for i in range(3000000):
        k = f"word{i * 7919 % 50000}"
        seen[k] = seen.get(k, 0) + 1
    print(len(seen), sum(n * len(k) for k, n in seen.items()))


main()
