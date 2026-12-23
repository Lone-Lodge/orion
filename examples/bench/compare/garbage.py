def main():
    total = 0
    for i in range(10000000):
        xs = [i, i + 1, i + 2, i + 3]
        name = f"item {i}"
        total += xs[i % 4] + len(name)
    print(total)


main()
