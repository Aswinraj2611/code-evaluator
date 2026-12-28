def two_sum(numbers, target):
    # Bug: returns the numbers instead of their positions.
    for i, a in enumerate(numbers):
        for b in numbers[i + 1:]:
            if a + b == target:
                return [a, b]
    return []
