def two_sum(numbers, target):
    # Bug: sorting changes the positions, so the returned indexes can be wrong.
    numbers = sorted(numbers)
    left, right = 0, len(numbers) - 1
    while left < right:
        total = numbers[left] + numbers[right]
        if total == target:
            return [left, right]
        if total < target:
            left += 1
        else:
            right -= 1
    return []
