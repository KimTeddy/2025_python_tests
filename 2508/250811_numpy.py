import numpy as np

array = np.random.rand(10)
print("배열:", array)

# 배열의 최댓값, 최솟값, 평균값, 합계
print("최댓값:", np.max(array))
print("최솟값:", np.min(array))
print("평균값:", np.mean(array))
print("합계:", np.sum(array))

zeros_array = np.zeros((3, 3))
print("0으로 채워진 배열:\n", zeros_array)

ones_array = np.ones((2, 4))
print("1로 채워진 배열:\n", ones_array)

array_2d = np.array([[1, 2, 3], [4, 5, 9]])
print("2차원 배열:\n", array_2d)
dot_product = np.dot(array_2d, array_2d.T)  # 전치 행렬과의 곱셈
print("행렬 곱 결과:\n", dot_product)
# array_sum = array_2d + 5
# print("배열에 5 더하기:\n", array_sum)
print("array_2d[0, :] =", array_2d[0, :])  # 첫 번째 행의 모든 원소
print("array_2d[:, 1] =", array_2d[:, 1])  # 모든 행의 두 번째 열

print(array_2d.shape)
print(array_2d.dtype)

for item in array_2d.flat:
    print(item, end=" ")

print(array_2d.base)

c = array_2d.view()
#print(c.base is array_2d)
print()
print()
print()
print()
print()
print(array_2d.flags)
print()
print(c.flags)

arr_01 = np.arange(0, 11)  # 0부터 10까지 1씩 증가
print(arr_01) 
arr_02 = np.arange(0, 10, 2)  # 0부터 9까지 2씩 증가
print(arr_02)