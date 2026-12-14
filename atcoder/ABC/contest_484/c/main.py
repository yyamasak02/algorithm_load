def main():
    N = int(input())
    A = list(map(int, input().split()))
    B = list(map(int, input().split()))
    is_same = []
    differs = []
    for i in range(N):
        tmp = [False, False, False]
        if i != 0 and A[i] == B[i - 1]:
            tmp[0] = True
        if A[i] == B[i]:
            tmp[1] = True
        else:
            differs.append(i)
        if i != N - 1 and A[i] == B[i + 1]:
            tmp[2] = True
        is_same.append(tmp)
    print(is_same)
    return


if __name__ == "__main__":
    main()
