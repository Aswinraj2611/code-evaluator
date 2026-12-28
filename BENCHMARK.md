# Benchmark results

Written by `python benchmark.py --write`.

- Problems: 149, with 1044 test cases
- Reference solutions that scored 100: 149 of 149
- Seeded bugs caught: 328 of 366 (89.6%)

| Kind of bug | Made | Caught |
|---|---|---|
| number off by one | 173 | 152 |
| wrong and/or | 17 | 17 |
| wrong arithmetic | 68 | 63 |
| wrong comparison | 108 | 96 |

## Bugs not caught

Either the change does not alter the answer, or the dataset has no test case for it.

- HumanEval/0: has_close_elements (wrong comparison)
- HumanEval/6: parse_nested_parens (number off by one)
- HumanEval/18: how_many_times (number off by one)
- HumanEval/19: sort_numbers (number off by one)
- HumanEval/20: find_closest_elements (wrong comparison)
- HumanEval/20: find_closest_elements (wrong arithmetic)
- HumanEval/31: is_prime (wrong comparison)
- HumanEval/40: triples_sum_to_zero (wrong arithmetic)
- HumanEval/40: triples_sum_to_zero (wrong arithmetic)
- HumanEval/46: fib4 (wrong comparison)
- HumanEval/59: largest_prime_factor (number off by one)
- HumanEval/59: largest_prime_factor (number off by one)
- HumanEval/68: pluck (number off by one)
- HumanEval/75: is_multiply_prime (number off by one)
- HumanEval/81: numerical_letter_grade (wrong comparison)
- HumanEval/81: numerical_letter_grade (wrong comparison)
- HumanEval/94: skjkasdkd (number off by one)
- HumanEval/99: closest_integer (wrong comparison)
- HumanEval/99: closest_integer (number off by one)
- HumanEval/105: by_length (number off by one)
- HumanEval/108: count_nums (number off by one)
- HumanEval/108: count_nums (number off by one)
- HumanEval/111: histogram (wrong comparison)
- HumanEval/116: sort_array (number off by one)
- HumanEval/124: valid_date (number off by one)
- HumanEval/128: prod_signs (wrong comparison)
- HumanEval/129: minPath (wrong arithmetic)
- HumanEval/135: can_arrange (number off by one)
- HumanEval/137: compare_one (wrong comparison)
- HumanEval/143: words_in_sentence (number off by one)
- HumanEval/145: order_by_points (number off by one)
- HumanEval/147: get_max_triples (wrong arithmetic)
- HumanEval/147: get_max_triples (number off by one)
- HumanEval/151: double_the_difference (wrong comparison)
- HumanEval/151: double_the_difference (number off by one)
- HumanEval/154: cycpattern_check (number off by one)
- HumanEval/154: cycpattern_check (number off by one)
- HumanEval/159: eat (wrong comparison)
