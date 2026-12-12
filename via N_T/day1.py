print("Hellow world !! ")
print (type(True))

# value assign 
v1 = 2.4
v2 = -3 
v3 = 1/2
v4 = "bhanu"
print (type(v1))
print (type(v2))
print (type(v3))
print (type(v4))

a = 10
a = "10"
a = '30'

print(type(a)) #typecasting in python

# operators 
print(10 + 20) # adding 3 value
print(10 - 20)#subtracting 2 value
print(10 * 20)#multi 2 value
print(10 / 20)#divide 2 value 
print(130 % 20)
# print(10 = 20 ) here we trying to asign 2 const value  
print(10 == 20) 
print(10 < 20)
print(10 > 20)
print(10 <= 20)
print(10 >= 20)
print(10 & 20)

# Assign valuessss

a,b = 10,5

# Swaaping 

a = b*a 
b = a // b
a = a // b

print (a,b)

# python handel multi assign value
print (a,b,sep= '-')


x = int(input("Enter value for first integer : "))
y = int(input("Enter value for first integer : "))

if x > y :
  print("Fst integer is higher ",x)
else:
  print("scnd integer is higher ",y)