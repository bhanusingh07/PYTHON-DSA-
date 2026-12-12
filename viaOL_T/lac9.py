num = [2,1,5,1,3,2]
k = 3 
sum_num = sum(num[:3])
max_num = sum_num
for i in range(k,len(num)):
  sum_num = sum_num + num[i] - num[i - k]
  if sum_num > max_num:
       max_num = sum_num
       start = i - k + 1 
  max_num = max(sum_num , max_num)
print("Max value on adding 3 conjucate value : ",max_num)  
print("Element : ", num[start:start+k])
print("position of numbers : ",list(range(start,start + k)))

# FACTORIAL USING RECURSION
 
# number = int(input("Enter value for factorial : "))
# def factorial(number):
  
#   if number == 1 :
#     return 1
#   return number * factorial(number-1)
# print("Factorial is ",factorial(number))

# COD FOR MULTI MATRIX

rows = int(input("enter number of rows : "))
colm = int(input("enter number of columns : "))

matrix = []
for i in range(rows):
  row = []
  for j in range(colm):
    element = int(input("enter element [{i}] [{j}]: "))
    row.append(element)
  matrix.append(rows)
 
print("The matrix is :")
for row in matrix :
  print(rows)