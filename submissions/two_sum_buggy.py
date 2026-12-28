def two_sum(numbers, target):
    # Bug: index() finds the first match, so it can pick the same item twice.
    for i, number in enumerate(numbers):
        if target - number in numbers:
            return [i, numbers.index(target - number)]
    return []
