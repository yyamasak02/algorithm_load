def main():
    N, M = map(int, input().split())
    A = set(map(int, input().split()))
    for _ in range(M):
        xi, yi = map(int, input().split())
        A.remove(xi)
        A.add(yi)
    print(*sorted(list(A)))
    return


if __name__ == "__main__":
    main()
