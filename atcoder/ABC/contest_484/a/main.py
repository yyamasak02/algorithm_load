def main():
    B, R = map(int, input().split())
    result = 30 * 30 - (30 * B + (30 - B) * R)
    print(result)
    return


if __name__ == "__main__":
    main()
