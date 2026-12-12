# DATA STRUCTURE DAY 1 
#list : mutable 
''''''

square = [1,4,9,16,25]
'''
print(square)
print(square[0])
print(square[4])
#print(square[5]) gave a error of index is out of range 
print(square[-1]) # trevlsing to last 
print(square[-2]) # trevlsing to  last second value and print it 
print(square[-3]) # trevlsing to lase  third value  and print it 
print(square[-4]) # trevlsing to last fourth value  and print it 
print(square[1:3])#slicing 1 is start index 1 and stopped index with exclusion 
print(square[1:4])#slicing 1 is start index 1 and stopped index with exclusion 
print(square[2:5])#slicing 1 is start index 1 and stopped index with exclusion 
print(square[1:3])#slicing 1 is start index 1 and stopped index with exclusion 
'''
print(square + ["Rahul"])
print(square + [3.45])

# FUNCTIONS AND METHODS 

square.append(34)
square.append([3,5,6,7])
print(square)

#extend (iterable)
#it faltten the iterable like list , tuple , and add each individual elememt at last 

square.extend([23,4,5,56,])
print(square)

#insert (index , value )
square.insert(3,"a")
print(square)

# Remove (value)

square.remove("a")
print(square)

#pop (index)

square.pop(6)
print(square)

# clear ()
square.clear()
print(square)

#index
#print(square.index(23))

square = [1, 4, 34, 56, 67, 9,16,25 , 45 ,56]
print(square)
print(square.index(25))

#count
print(square.count(25))


#reverse : 

square.reverse()
print(square)

#sort - 
square.sort()
print(square)

#sort and reverse : 
square.sort(reverse=True)
print(square)

#copy ()

copyList = square.copy()
print(copyList)

print(type(square))