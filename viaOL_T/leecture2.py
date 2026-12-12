# LIST 
# A  list is a odered data structure in which we cann store data..
# data manuplation ke liye use kar sakte hai....
# it is mutable ....
# synthx number = [20,30,40,]
# Ordered ,mutablr,hpmogenous,hertogenus, Duplication,// ARRAY ARE HOMOGENUS
# called MIXED  DATA TYPE  
# Main use  = orderd collection of DATA 

#==================================================================================
# SHOPING Cart ....
# ==================================================================================


# cart = []

# def add_product(cart):
#   product = input("ENTER Product name : ")
#   cart.append(product)
#   print(product, "added to cart")

# def view_product(cart):
#   print("\n === SHOPING CART ====")

#   if len(cart) == 0:
#     print("Cart is empty")
#   else:
#      for i in range(len(cart)):
#        print(i + 1 ,".",cart[i])
      
# def search_product(cart):
#   product = input("Enter product to search")
#   if product in cart:
#     print(product,"It is avaliable")
#   else:
#     print(product,"It is not  avalible")
  
# def remove_product(cart): 
#   product = input("Enter product to remove ")
#   if product in cart:
#     cart.remove(product)
#     print(product,"Product has been removed")
#   else:
#     print("product is  not found")



# while True:
#   print(" \n ==== Shoping cart ======")
#   print("1.Add product")
#   print("2.View cart")
#   print("3.Search propduct")
#   print("4.Remove product")
#   print("5.Exit")

#   choice = int(input("Enter your choice : "))

#   if choice == 1 :
#     add_product(cart)

#   elif choice == 2 :
#     view_product(cart)

#   elif choice == 3 :
#     search_product(cart)

#   elif choice == 4 :
#     remove_product(cart)

#   elif choice == 5 :
#     print("Thank you")



# student_id = input("Enter student ID : ")
# student_name = input("Enter student name : ")
# student_branch = input("Enter student branch : ")
# student_year = input("Enter student year : ")

# student = (student_id,student_name,student_branch,student_year)   
# print("\n ==== STUDENT PROFILE ====")
# print(student_id,"ID")


students = {}
for i in range(3):

  name = input("Enter student name : ")
  marks = int(input("Enter marks :"))

  students[name] = marks

print("\n ===== STUDENT====")

for name, marks in students.items():
 print(name, ":",marks)

name = input("\n Enter student name to search :")
if name in students:
  print(name, "scored",students[name])
else:
  print("Student  are not found ")

name = input("\nEnter student name for grt():")
if name in students:
  new_marks = int(input("Enter new marks "))
  students[name ] = new_marks
  print("Marks update")
else:
  print("Student not found")
  
              