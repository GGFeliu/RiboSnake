# RiboSnake

Nucleotide translation game based on Taneli Armanto's 1998 game, Snake. Input a nucleotide sequence and collect sequentially spawning nucleotides to grow in length, recreate your input sequence, and translate codons into amino acids.

Usage:  
./RiboSnake.py [-h | --help] \<Area width\> \<Area height\> \<Speed\> \<Nucleotide sequence\>

Area width
Number of characters from the left side of playing area to right side. If left empty, defaults to 32. If too high, will use the width of the terminal window.

Area height
Number of characters from the bottom of the playing area to the top. If left empty, defaults to 16. If too high, will use the heigh of the terminal window.

Speed
Time between frames / screen updates. Becomes halved if the player moves in the same direction twice. If left empty, defaults to 0.5.

Nucleotide sequence
Input DNA sequence to be translated. While playing, nucleotides from this input will spawn from left to right. If left empty, random mode is activated which will indefinitely spawn random nucleotides.
