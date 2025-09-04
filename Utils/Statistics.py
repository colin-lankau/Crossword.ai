import pandas as pd
import sqlite3
import os

dbPath = f"{os.path.dirname(os.path.realpath(__file__)).replace("Utils", "Database")}/crossword.db"

class Statistics:

    def __init__(self) -> None:
        con = sqlite3.connect(dbPath)
        self.df = pd.read_sql_query("SELECT * FROM AnswerClueDB", con)

    def singleWord(self, word: str):
        print(word)
        print(self.df.head(20))