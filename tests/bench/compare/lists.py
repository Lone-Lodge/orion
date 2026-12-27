def main():
    n = 20000000
    open = []
    for i in range(n + 1):
        open.append(True)
    count = 0
    for i in range(2, n + 1):
        if open[i]:
            count += 1
            for j in range(i * i, n + 1, i):
                open[j] = False
    print(count)


main()
