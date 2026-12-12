#  searching a element in shorted list 

list_search  = [1,3,4,5,6,7,8,9]
target = int(input("Enter value to search : ",))
low = 0 
high = len(list_search) - 1 
mid = (low + high)/2

while low <= high:
  mid = (low + high)//2
  if list_search[mid] == target :
    print(" target is present in position = ",mid)
    break
  elif list_search[mid] < target:
    low = mid + 1  
  elif list_search > target:
    high = mid - 1


