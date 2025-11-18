#!/usr/bin/env python3
import random
import sys
import tty
import termios
import select
import os

class Game2048:
    def __init__(self):
        self.board = [[0] * 4 for _ in range(4)]
        self.score = 0
        self.add_new_tile()
        self.add_new_tile()
    
    def add_new_tile(self):
        empty = [(i, j) for i in range(4) for j in range(4) if self.board[i][j] == 0]
        if empty:
            i, j = random.choice(empty)
            self.board[i][j] = 2 if random.random() < 0.9 else 4
    
    def get_color(self, num):
        colors = {
            0: '\033[48;5;238m',
            2: '\033[48;5;255;38;5;0m',
            4: '\033[48;5;229;38;5;0m',
            8: '\033[48;5;223;38;5;0m',
            16: '\033[48;5;216;38;5;0m',
            32: '\033[48;5;209;38;5;255m',
            64: '\033[48;5;196;38;5;255m',
            128: '\033[48;5;226;38;5;0m',
            256: '\033[48;5;220;38;5;0m',
            512: '\033[48;5;214;38;5;0m',
            1024: '\033[48;5;208;38;5;255m',
            2048: '\033[48;5;202;38;5;255m',
        }
        return colors.get(num, '\033[48;5;201;38;5;255m')
    
    def display(self):
        # Get terminal height
        rows, cols = os.popen('stty size', 'r').read().split()
        term_height = int(rows)
        
        # Clear screen and move to top
        print('\033[2J\033[H')
        print('\033[?1000h')
        print('\033[?1002h')
        print('\033[?1015h')
        print('\033[?1006h')
        
        print(f"\n  🎮 2048 Game - Score: {self.score} 🎮\n")
        print("  ┌" + "─" * 31 + "┐")
        
        for i, row in enumerate(self.board):
            print(f"  │ ", end="")
            for j, num in enumerate(row):
                color = self.get_color(num)
                if num == 0:
                    print(f"{color}      \033[0m ", end="")
                else:
                    print(f"{color}{num:^6}\033[0m ", end="")
            print("│")
            if i < 3:
                print("  │" + " " * 31 + "│")
        
        print("  └" + "─" * 31 + "┘")
        
        print("\n  🎯 Controls:")
        print("  • Arrow Keys / WASD - Move tiles")
        print("  • Click on tiles - Highlight them")
        print("  • Q - Quit game")
        print("\n  💡 Tip: Click any tile to highlight it!")
        
        # Move cursor to bottom of terminal
        print(f"\033[{term_height};0H", end='')
        sys.stdout.flush()
    
    def compress(self, row):
        new_row = [num for num in row if num != 0]
        new_row += [0] * (4 - len(new_row))
        return new_row
    
    def merge(self, row):
        for i in range(3):
            if row[i] != 0 and row[i] == row[i + 1]:
                row[i] *= 2
                self.score += row[i]
                row[i + 1] = 0
        return row
    
    def move_left(self):
        new_board = []
        moved = False
        for row in self.board:
            compressed = self.compress(row)
            merged = self.merge(compressed)
            final = self.compress(merged)
            new_board.append(final)
            if final != row:
                moved = True
        self.board = new_board
        return moved
    
    def rotate_board(self):
        self.board = [list(row) for row in zip(*self.board[::-1])]
    
    def move(self, direction):
        rotations = {'up': 3, 'right': 2, 'down': 1, 'left': 0}
        for _ in range(rotations[direction]):
            self.rotate_board()
        
        moved = self.move_left()
        
        for _ in range(4 - rotations[direction]):
            self.rotate_board()
        
        if moved:
            self.add_new_tile()
        return moved
    
    def can_move(self):
        for row in self.board:
            if 0 in row:
                return True
        
        for i in range(4):
            for j in range(4):
                if j < 3 and self.board[i][j] == self.board[i][j + 1]:
                    return True
                if i < 3 and self.board[i][j] == self.board[i + 1][j]:
                    return True
        return False
    
    def has_won(self):
        for row in self.board:
            if 2048 in row:
                return True
        return False
    
    def get_tile_at_position(self, x, y):
        if y < 4 or y > 11:
            return None
        if x < 4 or x > 35:
            return None
        
        row = (y - 4) // 2
        col = (x - 4) // 8
        
        if row >= 4 or col >= 4:
            return None
            
        return (row, col)

def get_input():
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        
        if select.select([sys.stdin], [], [], 0.1)[0]:
            ch = sys.stdin.read(1)
            
            if ch == '\x1b':
                ch += sys.stdin.read(1)
                if ch[-1] == '[':
                    next_char = sys.stdin.read(1)
                    ch += next_char
                    
                    if next_char in ['M', '<']:
                        while True:
                            if select.select([sys.stdin], [], [], 0.01)[0]:
                                extra = sys.stdin.read(1)
                                ch += extra
                                if next_char == '<' and extra in ['m', 'M']:
                                    break
                                elif next_char == 'M' and len(ch) >= 6:
                                    break
                            else:
                                break
            return ch
        return None
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)

def parse_mouse_event(seq):
    if '<' in seq:
        try:
            parts = seq.split(';')
            if len(parts) >= 3:
                x = int(parts[1])
                y = int(parts[2].rstrip('mM'))
                return (x, y)
        except:
            pass
    return None

def main():
    game = Game2048()
    game.display()
    
    key_map = {
        'w': 'up', '\x1b[A': 'up',
        's': 'down', '\x1b[B': 'down',
        'a': 'left', '\x1b[D': 'left',
        'd': 'right', '\x1b[C': 'right',
    }
    
    selected_tile = None
    
    print("\033[?25l")
    
    try:
        while True:
            key = get_input()
            
            if key is None:
                continue
            
            if key and '\x1b[<' in key:
                pos = parse_mouse_event(key)
                if pos:
                    x, y = pos
                    tile = game.get_tile_at_position(x, y)
                    if tile:
                        row, col = tile
                        if game.board[row][col] != 0:
                            print(f"\033[{y};{x}H✨", end='', flush=True)
                            import time
                            time.sleep(0.1)
                            game.display()
                continue
            
            key_lower = key.lower() if key else ''
            
            if key_lower == 'q':
                break
            
            if key_lower in key_map or key in key_map:
                game.move(key_map.get(key_lower, key_map.get(key, '')))
                game.display()
                
                if game.has_won():
                    print("  🎉 Congratulations! You reached 2048! 🎉")
                    print("  Press Q to quit or continue playing...")
                
                if not game.can_move():
                    print("  💀 Game Over! No more moves available.")
                    print(f"  Final Score: {game.score}\n")
                    break
    
    finally:
        print('\033[?1000l')
        print('\033[?1002l')
        print('\033[?1015l')
        print('\033[?1006l')
        print("\033[?25h")
        print("\033[2J\033[H")
        print(f"\n  Game Over! Final Score: {game.score}\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print('\033[?1000l')
        print('\033[?1002l')
        print('\033[?1015l')
        print('\033[?1006l')
        print("\033[?25h")
        print("\033[2J\033[H\n  Game interrupted!\n")
        sys.exit(0)
