def two_sum(numbers, target):
    # Bug: crashes when no pair adds up to the target.
    pairs = [[i, j] for i in range(len(numbers)) for j in range(i + 1, len(numbers))
             if numbers[i] + numbers[j] == target]
    return pairs[0]
