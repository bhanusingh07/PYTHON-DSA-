# hassing and collision cantroling ........
from collections import Counter
from collections import defaultdict
'''size = 5
table = [[]for _ in range(size)]

def has_insert(key):
   index = key % size
   table[index].append(key)
  
has_insert(6)
has_insert(5)
has_insert(4)
has_insert(3)
has_insert(2)
has_insert(1)

for i in range(size):
  print(i,":",table[i])


# searching with hasingh

input = int(input("Enter value for serarch in table : "))
value_index = input % size

for val in table[value_index]:
       if val == input:
         print("value is present",val)
       else:
          print("value is not here ")           

'''
'''size = 5
table =[None]*size

def insert_linerar(key):
  index = key%size
  while table[index] is not None:
    index = (index+1)%size
  table[index]=key

for  i in range(size):
  value= int(input("Enter value in tabel : "))
  insert_linerar(value)
print(table)
'''
def count_lst_aplnum(s):
  freq = Counter(s)
  for ch in s:
    if freq[ch] ==1:
      return ch

print(count_lst_aplnum("Rraah"))

  