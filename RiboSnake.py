#!/usr/bin/env python3

import time
import pynput
import random
import sys
import curses

#Help message
if '-h' in sys.argv or '--help' in sys.argv:
    print("""
    
RiboSnake

Nucleotide translation game based on Taneli Armanto's 1998 game, Snake. Input a nucleotide sequence and collect sequentially spawning nucleotides to grow in length, recreate your input sequence, and translate codons into amino acids.

Usage:
./RiboSnake.py [-h | --help] <Area width> <Area height> <Speed> <Nucleotide sequence>

    Area width
        Number of characters from the left side of playing area to right side. If left empty, defaults to 32. If too high, will use the width of the terminal window.

    Area height
        Number of characters from the bottom of the playing area to the top. If left empty, defaults to 16. If too high, will use the height of the terminal window - 3.

    Speed
        Time between frames / screen updates. Becomes halved if the player moves in the same direction twice. If left empty, defaults to 0.5.

    Nucleotide sequence
        Input DNA sequence to be translated. While playing, nucleotides from this input will spawn from left to right. If left empty, random mode is activated which will indefinitely spawn random nucleotides.
""")
    sys.exit(0)

#Import sys.argv arguments
if len(sys.argv) >= 2:
    try:
        area_width = int(sys.argv[1])
    except ValueError as _:
        raise ValueError
else:
    area_width = 32 #Default value

if len(sys.argv) >= 3:
    try:
        area_height = int(sys.argv[2])
    except ValueError as _:
        print('Height of playing area must be an integer')
        raise ValueError
else:
    area_height = 16 #Default value

if len(sys.argv) >= 4:
    try:
        speed = float(sys.argv[3])
    except ValueError as _:
        print('The time between frames must be a float or integer')
        raise ValueError
else:
    speed = 0.5 #Default value

if len(sys.argv) >= 5:
    if {'a','A','c','C','t','T','g','G'}.issuperset(sys.argv[4]):
        nuc_seq = list(sys.argv[4].lower())
    else:
        print('Input DNA sequence must be a string composed entirely of the letters Aa, Cc, Tt, and Gg')
else:
    nuc_seq = 'random' #Default value

keys_pressed = []

#Collect keystrokes
def on_press(key):
    """When a key is pressed add it to keys_pressed"""
    keys_pressed.append(key)

#Set up listener to record keystrokes
listener = pynput.keyboard.Listener(on_press=on_press)
listener.start()

def main(stdscr): # main -----------------------------------------
    """
    Takes as an argument areax (integer) being the length of the x-axis of the playing area, areay (integer), being the y-axis of the playing area, speed (float) being the tick speed of the game, and sequence (string), being the sequence to be translated and from where nucleotides are selected for collection.
    """
    #Start Curses Display
    curses.start_color()
    curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)
    WhiteOnBlack = curses.color_pair(1)

    global area_width
    global area_height

    if area_width > stdscr.getmaxyx()[1]:
        area_width = stdscr.getmaxyx()[1] - 3
    if area_height > stdscr.getmaxyx()[0]:
        area_height = stdscr.getmaxyx()[0] - 3 

    # Define area based on sys.argv
    blank_area = []
    for n in range(0,int(area_height)):
        blank_area.append([])

    for row in range(0,len(blank_area)):
        if row == 0 or row == len(blank_area)-1:
            blank_area[row].append('|')
            for n in range(0,int(area_width)):
                blank_area[row].append('-')
            blank_area[row].append('|')
        else:
            blank_area[row].append('|')
            for n in range(0,int(area_width)):
                blank_area[row].append('.')
            blank_area[row].append('|')

    movement = 0
    player_presence = 0
    area = blank_area.copy()
    areaF = []
    global keys_pressed
    playerx = []
    playery = []
    global speed
    sprint = 0
    rand_nuc = 0
    win = 0

    applepresence = 0
    apple_x = 0
    apple_y = 0
    apple_nuc = 0
    nuc_pop = 0
    codon = ''
    snake_body = ['@']
    amino_acid_dict = {"ttt": "F", "ttc": "F", "tta": "L", "ttg": "L", "tct": "S", "tcc": "S", "tca": "S", "tcg": "S", "tat": "Y", "tac": "Y", "taa":"X", "tag": "X", "tgt": "C", "tgc": "C", "tga": "X", "tgg": "W", "ctt": "L", "ctc": "L", "cta": "L", "ctg": "L", "cct": "P", "ccc": "P", "cca": "P","ccg": "P", "cat": "H", "cac": "H", "caa": "Q", "cag": "Q", "cgt": "R", "cgc": "R", "cga": "R", "cgg": "R", "att": "I", "atc": "I", "ata": "I", "atg":"M", "act": "T", "acc": "T", "aca": "T", "acg": "T", "aat": "N", "aac": "N", "aaa": "K", "aag": "K", "agt": "S", "agc": "S", "aga": "R", "agg": "R","gtt": "V", "gtc": "V", "gta": "V", "gtg": "V", "gct": "A", "gcc": "A", "gca": "A", "gcg": "A", "gat": "D", "gac": "D", "gaa": "E", "gag": "E", "ggt":"G", "ggc": "G", "gga": "G", "ggg": "G"}


    apple_y = random.randint(1, len(area) - 1) #Needs a starting position
    apple_x = random.randint(1, len(area) - 2)


    while True:
        
        if sprint == 0:
            time.sleep(speed) # frame delay
        else:
            time.sleep(speed / 2)

        #If player not found, add them
        if player_presence == 0:
            area[int(len(area)/2)] = list(area[int(len(area)/2)])
            area[int(len(area)/2)][int(len(area[int(len(area)/2)])/2)] = '@' #midpoint of the x axis for the row that is the midpoint in the y axis
            playery.append(int(len(area)/2))
            playerx.append(int(len(area[int(len(area)/2)])/2))
       
        #Spawn apples/nucleotides randomly. If map too big might have to change from a while statement to 2 or 3 ifs to prevent slowing down game.
        
        #If an apple was found above, keep apple presence at 1, else if no apple found bring apple presence down to 0.
        if applepresence == -1:
            apple_y = random.randint(1, len(area) - 1)
            apple_x = random.randint(1, len(area[0]) - 2)
            if area[apple_y][apple_x] == '.':
                applepresence = 0
                nuc_pop = 1
            if nuc_seq == 'random':
                if rand_nuc == 1:
                    snake_body.append('a')
                elif rand_nuc == 2:
                    snake_body.append('c')
                elif rand_nuc == 3:
                    snake_body.append('t')
                elif rand_nuc == 4:
                    snake_body.append('g')
                rand_nuc = 0
        
        if applepresence >= 0 and area[apple_y][apple_x] == '.':
            if nuc_seq != 'random':
                if len(nuc_seq) > 0:
                    area[apple_y] = list(area[apple_y])
                    area[apple_y][apple_x] = nuc_seq[0]
                    applepresence = 1
                    if nuc_pop == 1:
                        snake_body.append(nuc_seq.pop(0))
                        nuc_pop = 0
                else:
                    print('CONGRATULATIONS')
                    time.sleep(3)
                    win = 1
                    return snake_body, win
            else: #if nuc_seq == random
                if rand_nuc == 0:
                    rand_nuc = random.randint(1,4)
                area[apple_y] = list(area[apple_y])
                applepresence = 1
                if rand_nuc == 1:
                    area[apple_y][apple_x] = 'a'
                elif rand_nuc == 2:
                    area[apple_y][apple_x] = 'c'
                elif rand_nuc == 3:
                    area[apple_y][apple_x] = 't'
                elif rand_nuc == 4:
                    area[apple_y][apple_x] = 'g'

        #Movement and prevent opposite direction movement
        if len(keys_pressed) > 0:
            if keys_pressed[-1] == pynput.keyboard.Key.up and movement != 'down':
                movement = 'up'
                snake_body[0] = '^'
            elif keys_pressed[-1] == pynput.keyboard.Key.right and movement != 'left':
                movement = 'right'
                snake_body[0] = '>'
            elif keys_pressed[-1] == pynput.keyboard.Key.down and movement != 'up':
                movement = 'down'
                snake_body[0] = 'v'
            elif keys_pressed[-1] == pynput.keyboard.Key.left and movement != 'right':
                movement = 'left'
                snake_body[0] = '<'
            if len(keys_pressed) >= 2:
                if str(keys_pressed[-1])[:7] == str(keys_pressed[-2])[:7]:
                    sprint = 1
                else:
                    sprint = 0
        
        #Change position with movement
        if playery[-1] not in (0, len(area) - 1) and playerx not in (len(area[0]) -1, 0):
            if movement == 'up':
                playery.append(playery[-1] - 1)
                playerx.append(playerx[-1])
            elif movement == 'down':
                playery.append(playery[-1] + 1)
                playerx.append(playerx[-1])
            elif movement == 'right':
                playerx.append(playerx[-1] + 1)
                playery.append(playery[-1])
            elif movement == 'left':
                playerx.append(playerx[-1] - 1)
                playery.append(playery[-1])

        #Change player position and manage eating nucs
        if player_presence == 1:
            for n in range(0, len(area)):
                area[n] = list(area[n])
            if area[playery[-1]][playerx[-1]] == '.':
                for n in range(1, len(snake_body) + 1):
                    area[playery[-1 * n]][playerx[-1 * n]] = snake_body[n - 1]
            elif area[playery[-1]][playerx[-1]] in ('a','c','t','g'):
                for n in range(1, len(snake_body) + 1):
                    area[playery[-1 * n]][playerx[-1 * n]] = snake_body[n - 1]
                    applepresence = -1
            if area[playery[-1]][playerx[-1]] in ('-','|','A','C','D','E','F','G','H','I','K','L','M','N','O','P','R','S','T','V','W','Y'):
                print('Game Over')
                time.sleep(3)
                return snake_body, win
                break
        
        #Translation on Snake Body
        if len(snake_body) >=3:
            if {'a','c','t','g'}.issuperset(snake_body[len(snake_body)-3:]):
                codon = ''.join(snake_body[len(snake_body)-3:])
                snake_body.append(amino_acid_dict[codon])
                _ = snake_body.pop(-2)
                _ = snake_body.pop(-2)
                _ = snake_body.pop(-2)

        #print(f'x pos - {playerx}, y pos - {playery}')

        #Check if player exists
        for row in area:
            if '@' in row:
                player_presence = 1

        #Printing
        #subprocess.run('clear')
        for row in area:
            if type(row) is type(list()):
                row = ''.join(row)
            areaF.append(row)
            areaF.append('\n')
        areaF = ''.join(areaF)
        stdscr.addstr(0,0,areaF, WhiteOnBlack)
        stdscr.refresh() 
        areaF = []

        # Reset - - - -

        area = blank_area.copy()
        #print(f'{stdscr.getmaxyx()[0]}')

if __name__ == '__main__': # -----------------------------------------------
    #print(pyfiglet.Figlet(font = 'train').renderText('RiboSnake'))
    print(r'''
   ___      _     _                ___                     _             
  | _ \    (_)   | |__     ___    / __|   _ _     __ _    | |__    ___   
  |   /    | |   | '_ \   / _ \   \__ \  | ' \   / _` |   | / /   / -_)  
  |_|_\   _|_|_  |_.__/   \___/   |___/  |_||_|  \__,_|   |_\_\   \___|  
_|"""""|_|"""""|_|"""""|_|"""""|_|"""""|_|"""""|_|"""""|_|"""""|_|"""""| 
"`-0-0-'"`-0-0-'"`-0-0-'"`-0-0-'"`-0-0-'"`-0-0-'"`-0-0-'"`-0-0-'"`-0-0-' 
    ''')
    time.sleep(3)
    snake_body, win = curses.wrapper(main)
    if win == 1:
        print(f'Translated Sequence -> {''.join(snake_body[1:])}\n')
    if win == 0:
        print(f'Partially Translated Sequence -> {''.join(snake_body[1:])}\n')
