#Projekt klocki 
import pygame as py
import random
import time
class Block: #klocki na planszy
    def __init__(self,val,pos_x,pos_y):
        self.val = val
        self.pos_x = pos_x
        self.pos_y = pos_y
    
def find_block(blocks, x, y):
    for block in blocks:
        if block.pos_x == x and block.pos_y == y:
            return block
    return None

def change_pos(blocks, x1, y1, x2, y2):
    a = find_block(blocks, x1, y1)
    b = find_block(blocks, x2, y2)

    if a is None or b is None:
        return -1
    if a is b:
        return -1
    if abs(x1 - x2) + abs(y1 - y2) != 1:
        return -1
    if a.val != 0 and b.val != 0:
        return -1
    
    a.pos_x, b.pos_x = b.pos_x, a.pos_x
    a.pos_y, b.pos_y = b.pos_y, a.pos_y
    a, b = b, a
    
    return 1

def draw_blocks(blocks):
    print()
    for block in sorted(blocks, key=lambda b: (b.pos_x, b.pos_y)):
        print(f"{block.val:2}", end=" ")
        if block.pos_y == 3:   # koniec wiersza
            print()

def is_sorted(blocks):
    for i in range(len(blocks)):
        if(blocks[i+1].val >= blocks[i].val):
            return False
    return True 
values = [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15]
random.shuffle(values)
blocks = [] #lista klocków
i = 0 #itertaor 
for x in range(4):
    for y in range(4):
        blocks.append(Block(values[i],x,y))
        i = i+1
while(is_sorted(blocks)==False):
    draw_blocks(blocks)
    print("Wybierz klocki do zamiany, wpisz ich współrzędne(rząd,kolumna,rząd,kolumna) od 0 do 3")
    text = input()
    x1, y1, x2, y2 = [int(n) for n in text.split(" ")]
    change_pos(blocks,x1, y1, x2, y2)

