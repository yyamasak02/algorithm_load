def main():
    # K = int(input())
    A = list(map(int, input().split()))
    result = min(A) if 9 in A else -1
    print(result)
    return


if __name__ == "__main__":
    main()
