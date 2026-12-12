#BINARRY TREES 

class Node:
  def __init__(self,data):
    self.data = data
    self.left = None
    self.right = None

root = Node(10)
root.left = Node(20)
root.right = Node(30)

root.left.left = Node(15)
root.left.right = Node(25)

root.righ.left=Node(35)
root.righ.right=Node(45)

def insert_recursive(root,value):
  if not root:
    return Node(value)
  if value<=root.data:
    root.left =  insert_recursive(root.left,value)
  else:
    root.right = insert_recursive(root.right,value)
  return root 

#------DFS----------------#

def dfs_iterative(root):
  if root is None:
    return
  stack = [root]
  while stack:
    current = stack.pop()
    print(stack.data,end = " ")
    #PUSH RIGHT FIRST SO LEFT IS PROCESSED FIRST 
    if current.right:
      stack.append(current.right)
    elif current.left:
      stack.append(current.left)

from collections import deque
def bfs_ittation(root):
 if root is None:
  return
  queue = deque()
  queue.append(root)

  while queue :
    current = queue.popleft()
    print(current.data, end = " ")
    if current.left :
      queue.append(current.left)
      print(current.right,end=" ")
    if current.right :
      queue.append(current.right)
      print(current.right,end=" ")
