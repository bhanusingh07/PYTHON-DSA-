'''num1 = int(input("Enter 1st value "))
num2 = int(input("Enter 2nd value "))
num3= int(input("Enter 3rd value "))
if num1 > num2  > num3  and num2 > num3 :
  print("1st value is greatest ",num1)
else:
  print("3rd value is greatest " , num3)

'''
'''
marks = int(input("Check student Grade input marks : "))
if marks >= 90:
  print("Student have A+ grade")
elif 70 < marks >= 89:
  print("Student have A grade")
elif 65 < marks >= 69:
  print("Student have B+ grade")
elif 55 =< marks >= 64:
  print("Student have B grade")
else:
  print("Better luck next time ")
'''
'''
in_temp = int(input("chose to covert temprature \n 1 for celsius  \n 2 for ferhanite: \n "))
if in_temp == 1 :
    in_fer = int(input("  Enter temprature in ferhanite to convert  into celsius : "))
    in_cel = ( in_fer - 32 ) * (5/9)
    print("Temprature in celsius is : ",in_cel)

elif in_temp == 2 :
   in_cel = int(input("Enter temprature in celsius to convert into ferhanite : "))
   in_fer = ( in_cel * (9/5) ) + 32
   print("TMPRATURE IN Fahrenheit : ",in_fer)   
else:
    print("WRONG CHOICE")
'''
'''
in_temp = int(input("chose to covert temprature \n 1 for celsius   \n 2 for ferhanite:\n "))
match in_temp:
    case 1 :
     in_fer = int(input("  Enter temprature in ferhanite for convert  into celsius : "))
     in_cel = ( in_fer - 32 )*(5/9)
     print("Temprature in celsius is : ",in_cel)
    case 2 :
         in_cel = int(input("Enter temprature in celsius for convert into ferhanite : "))
         in_fer = ( in_cel*(9/5)) + 32
         print("TMPRATURE IN Fahrenheit : ",in_fer) 
    case _ :
        print("Wrong choice ")
'''

i = 1
while i <= 10:
  print(i)
  i = i+1
