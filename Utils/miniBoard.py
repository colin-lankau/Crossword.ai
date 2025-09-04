'''
This module is for creating a working concept for a mini grid generation algorithm
'''
# git add -- . :!backupCSVs/*  :!backupDBs/* :!LearningConcurrency/* :!LearningSQLite3/* :!10-06-23.txt :!Board.py :!crossword.db :!curBackup.sql :!main.py :!test.py :!__pycache__/*

import random
import sqlite3
from collections import deque
from copy import deepcopy
import os
import time
import re

''' 
TODO:
- Fix various helper methods and get rid of unused ones
    - jsonify
    - generate_clues
- Randomize word order so puzzles are different each time
- Don't allow the same word more than once in the grid
- Switch from OOP to functional programming
- Implement algorithm for larger grid sizes
- Convert to Rust
'''

dbPath = f"{os.path.dirname(os.path.realpath(__file__)).replace("Utils", "Database")}/crossword.db"

POSSIBLE_GRIDS = (
    (), # no black squares
    ( (4,3), (4,4) ), # black squares at location 4,3 and 4,4
    ( (0,4), (4,4) ),
    ( (0,0), (4,4) ),
    ( (0,4), (4,0) ),
    ( (0,4), (1,4) ),
    ( (0,0), (1,0), (3,4), (4,4) ),
    ( (0,0), (0,1), (3,4), (4,4) ),
    ( (0,0), (1,0), (0,4), (1,4) ),
    ( (0,0), (0,1), (4,3), (4,4) ),
    ( (0,3), (0,4), (4,0), (4,1) ),
    ( (0,0), (0,4), (4,0), (4,4) ),
    ( (0,4), (1,4), (3,0), (4,0) ),
    ( (0,3), (0,4), (1,4), (3,0), (4,0), (4,1) )
)

class Mini:


    def __init__(self) -> None:
        self._shape = random.choices(POSSIBLE_GRIDS)[0]
        self._database = sqlite3.connect(dbPath)
        self._length = 5 # set it to mini size
        self._board = [ [ "_" if (j,i) not in self._shape else "-" for i in range(self._length) ] for j in range(self._length) ]
        self._clues = {} # maps an answer to another map, this map has days of week linked to clues for that day of week
        self._answers = {} # maps an answer to start pos and end pos
        self._previous_states = deque()
        self._slot_data = {} # store word list at each slot, a slot is a position where a word starts
        self._word_storage = {}
        self._done = False
        self._puzzle_info = []

        self.initialize_slot_data()
        self.set_word_storage()
    

    def __repr__(self) -> None:
        return_text = "\n  "
        for row in self._board:
            for char in row:
                return_text += f"{char}  "
            return_text += "\n  "
        return return_text
    

    def initialize_slots(self) -> list:
        slots = []
        height, width = len(self._board), len(self._board[0])
        for row in range(height):
            for col in range(width):
                # start of an down word
                if (row == 0 or self._board[row-1][col] == '-') and self._board[row][col] == '_':
                    length = 0
                    curRow = row
                    while curRow < height and self._board[curRow][col] != '-':
                        length += 1
                        curRow += 1
                    slots.append( (row, col, False, length) )
                # start of an across word
                if (col == 0 or self._board[row][col-1] == '-') and self._board[row][col] == '_':
                    length = 0
                    curCol = col
                    while curCol < width and self._board[row][curCol] != '-':
                        length += 1
                        curCol += 1
                    slots.append( (row, col, True, length) )
        return slots
    

    def initialize_slot_data(self) -> None:
        '''
        slot = (row | int, col | int, is_horizontal | bool, length | int)
        '''
        slots = self.initialize_slots()
        for slot in slots:
            with self._database:
                cur = self._database.cursor()
                cur.execute(f"SELECT DISTINCT Answer FROM AnswerClueDB WHERE Answer_Len == {slot[3]};")
                self._slot_data[slot] = list({row[0] for row in cur.fetchall()})

    
    def get_most_constrained_slot(self) -> tuple:
        min_slot, min_length = None, float("inf")
        for slot, valid_fills in self._slot_data.items():
            # if slot is filled, don't consider it
            if '.' not in self.get_pattern(slot):
                continue
            if (w := len(valid_fills)) < min_length:
                min_slot = slot
                min_length = w
        return min_slot


    def get_intersecting_slots(self, target_slot: tuple) -> list:
        """
        Find all slots that intersect with the target slot
        Returns list of tuples: (intersecting_slot, target_position, intersecting_position)
        """
        intersecting_slots = []
        target_row, target_col, target_horizontal, target_length = target_slot
        
        # Get all positions occupied by target slot
        target_positions = []
        if target_horizontal:
            target_positions = {(target_row, target_col + i) for i in range(target_length)}
        else:
            target_positions = {(target_row + i, target_col) for i in range(target_length)}

        # Check each slot for intersections
        for slot, _ in self._slot_data.items():
            if slot == target_slot:
                continue
                
            slot_row, slot_col, slot_horizontal, slot_length = slot
            
            # Get positions occupied by this slot
            slot_positions = []
            if slot_horizontal:
                slot_positions = {(slot_row, slot_col + i) for i in range(slot_length)}
            else:
                slot_positions = {(slot_row + i, slot_col) for i in range(slot_length)}
            
            # Find intersection points
            if target_positions & slot_positions:
                intersecting_slots.append(slot)
        
        return intersecting_slots


    def update_slots(self, intersecting_slots: list) -> None:
        """
        Update the word lists for intersecting slots based on current board state
        """
        for slot in intersecting_slots:
            pattern = self.get_pattern(slot)
            regex = re.compile(pattern)
            valid_words = [word for word in self._word_storage[slot[-1]] if regex.match(word)]
            self._slot_data[slot] = valid_words


    def update_all_slots(self) -> None:
        """
        Update all slots based on the current board state
        """
        for slot in self._slot_data.keys():
            pattern = self.get_pattern(slot)
            regex = re.compile(pattern)
            valid_words = [word for word in self._word_storage[slot[-1]] if regex.match(word)]
            self._slot_data[slot] = valid_words


    def set_word_storage(self) -> None:
        for slot in self._slot_data.keys():
            self._word_storage[slot[-1]] = []
        for length in self._word_storage:
            with self._database:
                cur = self._database.cursor()
                cur.execute(f"SELECT DISTINCT Answer FROM AnswerClueDB WHERE Answer_Len == {length};")
                self._word_storage[length] = { row[0] for row in cur.fetchall() }


    def get_possible_words(self, pat) -> None:
        regex = pat.replace('_', '.')
        options = [ word for word in self._word_storage[str(len(pat))] if re.match(regex, word) ]
        return options

    
    def get_pattern(self, slot: tuple) -> str:
        row, col, is_horizontal, length = slot
        if is_horizontal:
            return ''.join(self._board[row][col:col + length]).replace('_', '.')
        else:
            return ''.join(self._board[row + i][col] for i in range(length)).replace('_', '.')


    def fill_board(self, word: str, slot: tuple) -> None:
        '''
        Fill word into slot on board
        '''
        counter = 0
        row, col, is_horizontal, length = slot
        if is_horizontal:
            for i in range(col, col + length):
                self._board[row][i] = word[counter]
                counter += 1
        else:
            for i in range(row, row + length):
                self._board[i][col] = word[counter]
                counter += 1


    def generate_clues(self) -> None:
        '''
        Utility function to pull all of the clues from the db
            - idea is for users to be able to select varying difficulty clues
        '''
        answers = self.get_patterns(True)
        days = "Monday,Tuesday,Wednesday,Thursday,Friday,Saturday,Sunday"
        clues = {
            answer: {
                day: [] for day in days.split(",")
            } for answer in answers
        }
        with self._database:
            for answer in answers:
                cur = self._database.cursor()
                cur.execute(f"SELECT DISTINCT Clue, Day_of_Week FROM AnswerClueDB WHERE Answer = '{answer}';")
                clue_day_map = [ (row[0], row[1]) for row in cur.fetchall() ]
                for clue, day in clue_day_map:
                    clues[answer][day].append(clue)
            self._clues = clues


    def check_validity(self) -> bool:
        '''
        If any slot has 0 possible values, the board is invalid
        '''
        return all(len(possible_words) > 0 for possible_words in self._slot_data.values())


    def check_full(self) -> bool:
        for row in self._board:
            for char in row:
                if char == '_':
                    return False
        return True
    

    def board_to_bitmask(self) -> int:
        """
        Converts a 5x5 crossword board into a bitmask.
        board: 2D list (5x5) with '-', '_', or letters.
        Returns: integer bitmask (1 = black square, 0 = not black).
        """
        bitmask = 0
        bit_index = 0

        for row in self._board:
            for cell in row:
                if cell != '_':  # black square or filled square
                    bitmask |= (1 << bit_index)
                bit_index += 1

        return bitmask
    

    def rollback_board(self, bitmask: int) -> list[list[str]]:
        """
        Reverts board to the state described by bitmask.
        - If bitmask bit = 0 -> set cell to '_'
        - If bitmask bit = 1 -> leave cell unchanged
        """
        new_board = [row[:] for row in self._board]  # make a copy
        bit_index = 0

        for r in range(5):
            for c in range(5):
                if not (bitmask & (1 << bit_index)):
                    new_board[r][c] = '_'  # reset to empty
                # else: leave as is
                bit_index += 1

        return new_board


    def print_slots(self) -> None:
        '''
        for debugging
        '''
        for slot, words in self._slot_data.items():
            print(f"Slot {slot}: {len(words)} words")


    def generate_grid(self) -> None:
        '''
        Most Constrained Variable (MCV) Algorithm, aka Minimum Remaining Values (MRV)
        Crossword generation is essentially a constraint satisfaction problem (CSP)
        We prioritize variables that are most likely to lead to a dead-end
        Solving highly constrained variables and prune early
        '''
        # step 0 - initialize base state
        curIndex = 0
        self._previous_states.append((self.board_to_bitmask(), curIndex))
        while True:

            print(self)

            # step 1 - find most constrained slot
            most_constrained_slot = self.get_most_constrained_slot()
            
            # step 2 - find intersecting slots
            intersecting_slots = self.get_intersecting_slots(most_constrained_slot)
            
            # loop until word fill does not conflict
            possible_words = len(self._slot_data[most_constrained_slot])
            while curIndex < possible_words:
                
                # step 3 - fill board with word at curIndex
                chosen_word = self._slot_data[most_constrained_slot][curIndex]
                self.fill_board(chosen_word, most_constrained_slot)

                # step 4 - update slot data for intersecting slots
                self.update_slots(intersecting_slots)
                
                # step 5 - check if valid board
                if not self.check_validity():
                    self._board = self.rollback_board(self._previous_states[-1][0])
                    curIndex += 1
                    self.update_slots(intersecting_slots) # revert slot data
                    continue
                else:
                    # step 6 - word fill doesn't lead to a dead-end
                    # check if board is full, then it is valid
                    if self.check_full():
                        return
                        
                self._previous_states.append((self.board_to_bitmask(), curIndex))
                curIndex = 0
                break
            
            # step 7 - if tried all words at slot, backtrack to previous state
            if curIndex >= possible_words:
                bitmask, prevIndex = self._previous_states.pop()
                self._board = self.rollback_board(bitmask)
                self.update_all_slots() # revert all slot data
                curIndex = prevIndex + 1
                continue
        
            # step 8 -

    
    def jsonify(self) -> None:
        data = {
            'board': self._board,
            'slots': self._slot_data,
            'clues': 'clue'
        }
        print(data)
        return data
    
if __name__ == '__main__':
    start = time.time()
    mini = Mini()
    mini.generate_grid()
    runtime = start - time.time()
    print(mini)
    mini.jsonify()
    print(f"{runtime}s")