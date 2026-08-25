import numpy as np

a = np.arange(12)
print(a)

# left_fingers_pose = np.zeros((3, 4))
# print(left_fingers_pose)
left_fingers_pose = np.split(a, 3)
print(left_fingers_pose)
