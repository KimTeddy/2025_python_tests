a=3
print(id(3))
print(id(a))

print(id(4))
a=4
print(id(a))

print(int(3.5))
print(int('1111',2))

print(id(-5))
print(id(-6))
print(id(1000))

print(list('asdf'))
print(list("asdf"))


a=[1,2,3]
b=a
print(b)
b=list(a)
print(b)

c="acdb"
print(sorted(c))
print(list(sorted(c)))
print(c)

import datetime
day1=datetime.date(2021,12,14)
day2=datetime.date(2023,4,5)
print((day2-day1).days)

import time
print(time.localtime())

import random
print(random.randint(1,30))
print(random.randint(1,1))
print()
def ran_pop(d):
    num=random.randint(0,len(d)-1)
    return d.pop(num)

data=[1,3,5,7,9]
while data:
    print(ran_pop(data), end=' ')
print()
import os
#print(os.environ)
print(os.getcwd)
os.system("tree")

