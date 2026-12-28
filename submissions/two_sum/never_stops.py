def two_sum(numbers, target):
    # Bug: j never moves on, so this only ends if the first pair is the answer.
    i, j = 0, 1
    while i < len(numbers):
        if numbers[i] + numbers[j] == target:
            return [i, j]
    return []
