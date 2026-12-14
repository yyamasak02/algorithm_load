def main():
    # N = int(input())
    S = input()
    a = {"A": "Alpha", "B": "Bravo", "C": "Charlie"}
    print(" ".join(a[c] for c in S))
    return


if __name__ == "__main__":
    main()
