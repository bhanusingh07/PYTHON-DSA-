# insertion sort 
'''def i_sort(list):
  for i in range(1,len(list)):
    key = list[i]
    j = i-1
    while j >= 0 and list[j] > key:
      list[j+1] = list[j]
      j = j -1
    list[j+1] = key
  return list

list1 = [20,230,40,50,60]
print(i_sort(list1))
'''
#MERG-SORT
'''
def merg(left,right):
  result = []
  i=j=0
  while i < len(left) and j<len(right):
    if left[i] <=right[j]:
     result.append(left[i])
     i+=1
    else:
      result.append(right[j])
      j+=1
  result.extend(left[i:])
  result.extend(right[j:])
  return result

def m_sort(list):
  if len(list)<=1:
    return list
  mid = len(list)//2
  left = m_sort(list[:mid])
  right = m_sort(list[mid:])
  return merg(left,right)

num = [20,10,30,21,24,43,394,4]
print(m_sort(num))'''

#Queue sort :

def quoue(list , low,high):
  pviot = list[low]
  left = low +1
  right = high

  while True:
    while left<=right and list[left]<=pviot:
      left= left+1
    while left<=right and list[right]>pviot:
      right = right -1
      if left>right:
        list[right],list[low] = list[low],list[right]
      else:
        list[right],list[left]=list[left],list[right]
      return list


def queue_sort(list,low,high):
  if low<high:
    p = quoue(list,low,high)
    queue_sort(list,low, p-1)
    queue_sort(list,p+1,high)

list2=[30,20,40,455,50,23,45,77,8,76,9]

print(queue_sort(list2))