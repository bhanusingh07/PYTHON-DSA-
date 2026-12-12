'''
day = int(input("Enter a day number "))

match day:
  case 1:
    print("Monday")
  case 2 :
    print("tuesday")
  case 3:
    print("wednessday")
  case 4:
    print("Thrusday")
  case 5 :
    print("Fiday")
  case 6:
    print("Saturday")
  case 7 :
    print("Sunday")
  case 8:
    print("you live on mars...")
'''
'''
match oper:
  case 1:
    print ("Add of thr value is : ", fst_num + sec_num)
  case 2:
    print ("Subtract of thr value is : ", fst_num - sec_num)
  case 3:
    print ("Multiplication of thr value is : ", fst_num * sec_num)
  case 4:
    print ("Divide of thr value is : ", fst_num // sec_num)'''

''''
fst_num = int(input("Enter first value : "))
sec_num = int(input("Enter second value : "))

oper = str(input("Enter operator to perform : "))

match oper:
  case  '+' :
    print ("Add of thr value is : ", fst_num + sec_num)
  case  '-':
    print ("Subtract of thr value is : ", fst_num - sec_num)
  case " * ":
    print ("Multiplication of thr value is : ", fst_num * sec_num)
  case " / ":
    print ("Divide of thr value is : ", fst_num // sec_num)'''
'''
from collections import dequeue
class graph():
  def __init__(self,start):
    visited = {start}
    queue = {start}
    while queue is not None:
      queue = queue.popleft() 
      print(queue)
    for neighabpor in graph[visited]:
      if neighabpor not in visited:
        visited.append(neighabpor)
        queue.append(neighabpor)
'''

def fact(num):
  if num == 1 or num ==0
  return 1
  else:
    return num * fact(num -1 )

print(fact(7))