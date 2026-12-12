# for i in range(1,11):
#   input_num = int(input("Number for multi table"))
#   for j in range(1,11):
#    multi = input_num * j
#    print("Multi of num is : ",multi)
  
# for  i in range (1,21):
#   if i % 2 == 0:
#     print(i)

# n = int(input("Enter range of number sum :"))
# sum_of_n = (n(n + 1 ))/2 
# print (sum_of_n)
      
# count = 0        
# for i in range(1,101):
#   if i % 5 == 0:
#    count = count + 1
# print(count)

# num_list = [0] * 6 
# for i in range(6):
#   input_num = int(input("Enter  value  for list : "))
#   num_list[i] = input_num
# print(num_list) 

# remove_list = [0] * (len(num_list)- 1 )
# index = int(input("Enter position to remove"))
# for i  in range(len(num_list)):
#   if i != (len(num_list)-1) and i != num_list[index]:
#        remove_list[i] = num_list[i]
# print(remove_list)
                 

guess_list = [12 , 34 , 54, 25 , 40 ,60 ]
for i in guess_list:
  for j in guess_list:
    print(i,j)

