nums = [10, 25, 32, 47, 58, 90]  # 리스트
target = 35                       # 내가 찾고 싶은 숫자

# 가장 가까운 값의 인덱스 찾기
closest_index = min(range(len(nums)), key=lambda i: abs(nums[i] - target))

print("가장 가까운 값:", nums[closest_index])
print("인덱스(칸 번호):", closest_index)

import numpy as np, timeit

arr = np.arange(10_000_000)
print(timeit.timeit(lambda: len(arr), number=1_000_000))
print(timeit.timeit(lambda: arr.shape[0], number=1_000_000))