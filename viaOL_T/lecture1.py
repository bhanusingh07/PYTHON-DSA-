def contains_duplicate(nums):
  seen = set()
  for num in nums:
   if num in seen:
     return True
     seen.add(num)
     return False

# TEST CLASS

test_class = [
  [101,205,309,101,450],
  [10,20,30,40],
  [5,5],
  [1]
]

for nums in test_class:
 result = contains_duplicate(nums)
print("Input",nums)
print("Contains duplicate:",nums)
print()


