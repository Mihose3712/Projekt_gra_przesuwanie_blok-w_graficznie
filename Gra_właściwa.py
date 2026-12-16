#Projekt klocki 
import pygame as py
import random
import time
import string 
py.init()
py.display.init()
py.font.init()


class Block: #klocki na planszy
    def __init__(self,val,pos_x,pos_y,color):
        self.val = val
        self.pos_x = pos_x
        self.pos_y = pos_y
        self.color = color 

def find_block(blocks, x, y): #funkcja znajdująca blok 
    for block in blocks:
        if block.pos_x == x and block.pos_y == y:
            return block
    return None #wyjątek dla niestniejącego bloku 

def change_pos(blocks, x1, y1, x2, y2):
    a = find_block(blocks, x1, y1)
    b = find_block(blocks, x2, y2)

    if a is None or b is None: #wujątek dla niestniejącyh 
        return -1
    if a is b: #wyjątek dla tych samych bloków 
        return -1
    if abs(x1 - x2) + abs(y1 - y2) != 1: #warunek sprawdzający czy bloki są obok siebie
        return -1
    if a.val != 0 and b.val != 0: #warunek gdy oba są zerem
        return -1

    a.pos_x, b.pos_x = b.pos_x, a.pos_x
    a.pos_y, b.pos_y = b.pos_y, a.pos_y
    

    return 1

def draw_blocks(blocks): #funkcja rysująca planszę 
    for i in range(len(blocks)):
        temp_text = str(blocks[i].val) #tekst na klocku 
        rect = py.Rect(blocks[i].pos_x*101,blocks[i].pos_y*101,100,100) #definiowanie klocka 
        if blocks[i].val != 0:
            py.draw.rect(screen,RED,rect) #rysowanie czerwoenego klocka 
            text_surf = font.render(temp_text, True, (255, 255, 255)) #robienie napisu 
            text_rect = text_surf.get_rect(center=rect.center) #centrowanie napisu na srodku klocka
            screen.blit(text_surf, text_rect) #rysowanie napisu 
        

def find_zero(blocks):#funkcja szukająca klocka wartosci 0 
    for blok in blocks:
        if blok.val==0:
            return blok.pos_x,blok.pos_y
    return 0,0
def is_sorted(blocks):#warunek wygranej 
    for block in blocks:
        if block.val != 0 and block.pos_y * 4 + block.pos_x != block.val - 1:
            return False
    return True
values = [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15]
random.shuffle(values)
blocks = [] #lista klocków
i = 0 #itertaor 
HEIGHT = 404
WIDTH = 404
RED = (150,0,0)
font = py.font.SysFont(None, 36)
screen = py.display.set_mode((HEIGHT, WIDTH))
running = True
clock = py.time.Clock()
clock.tick(60)# 60 FPS
for x in range(4):
    for y in range(4):
        blocks.append(Block(values[i],x,y,RED))
        i = i+1

while running == True:
    screen.fill("grey")#Tło 
    
    for event in py.event.get():
        if event.type == py.QUIT:
            running = False
        if event.type == py.MOUSEBUTTONDOWN:
            temp_x,temp_y=event.pos
            x_zero,y_zero=find_zero(blocks)#pozycja klocka zero 
            change_pos(blocks,temp_x//101,temp_y//101,x_zero,y_zero) #dzielenie przez 101 popnieważ bloki mają taką szerokosć
            print("test")
    if is_sorted(blocks) == True:
        running = False
    draw_blocks(blocks)
    py.display.flip()   
py.quit()