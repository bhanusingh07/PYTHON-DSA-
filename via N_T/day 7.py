# linear search
''''num_list = [1,2,3,4,5,8,9,24,34]
ser_num = int(input("Enter element for search "))
for i in range(0 , len(num_list)):
  if num_list[i] == ser_num:
   break
print("Number is present in list ") 
'''
# function of  linear search
'''
def l_serch(list , target):
  for i in range (0 , len(list)):
    if list [i] == target:
      return i
  return -1 

list1 = [10 , 20 , 30 , 40 , 60 , 455]
element = int(input("Enter element to search "))
result = (list1 , element)

if result == -1 :
  print("Element is not found")
else:
  print("element is present ")
'''
#BINARY SEARCH 
'''
def b_search(list,target):
  low = 0
  high = len (list)
  #mid = int((low + high)/ 2)
  while low <= high:
   mid = int((low + high )/2)
   if list[mid] == target :
     return mid 
   elif list[mid] < target:
     low = mid +1
   else:
     high = mid - 1
  return -1 

list1 = [1,12,33,44,55,66,77,88,99,]
elemnt = int(input("Enter valaue to search "))

result = b_search(list1,elemnt)
if result == -1:
  print("Element is not found")
else:
  print("Element found in list " ,result)

     '''

# Recursion function 
'''
def fact_num(num):
  if num == 0 or num == 1 :
    return 1 
  else:
    return num*fact_num(num -1)
number = int(input("Enter number for factorial "))
result = fact_num(number)
print("Your factorial is : ",result)'''

#Binary Search by recursion 

# BUBBLE SORT 

'''def b_sort(list):
  for i in range(len(list)-1):
    for j in range(len(list) - 1-i):
      if list[j] > list[j+1]:
         list[j],list[j+1] = list[j+1],list[j]
  print(list)

list1 = [23,3,4,5,1,63,2]
result = b_sort(list1)
'''

#SELECTION SHORT 

def Selsort(list):
    for i in range(len(list)-1):
        smallest=list[i]
        for j in range(i+1,len(list)):
            if smallest>list[j]:
                smallest=list[j]
                pos=j
        list[i],list[pos]=list[pos],list[i]
    return list
a = [12,43,54,6,9]
print(Selsort(a))
