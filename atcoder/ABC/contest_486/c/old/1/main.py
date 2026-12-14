def main():
    N, K = map(int, input().split())
    S = input()
    # result = 0
    # # visited = [False] * N
    # for i in range(K):
    #     prev = None
    #     for j in range(i, min(N, (((N - i) // K) + 1) * K), K):
    #         # print(j)
    #         if S[j] != prev and S[j] == "o":
    #             result += 1
    #         prev = S[j]
    #     # print(": ", result)
    #     # print("----------------")
    # 位置 j から K 個前が同じグループの直前の位置になる。
    # S[j] が "o" で、直前が存在しないか "o" でなければ、
    # 新しい "o" の塊の先頭として数える。
    result = sum(bool(S[j] == "o" and (j < K or S[j - K] != "o")) for j in range(N))
    print(result)
    return


if __name__ == "__main__":
    main()
