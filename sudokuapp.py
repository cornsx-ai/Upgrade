import random
from kivy.core.window import Window
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import NumericProperty, DictProperty
from kivy.factory import Factory
from kivy.uix.gridlayout import GridLayout
import json

DATA = "data1.json"

class HomeScreen(Screen):
    pass

class Board(Screen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.selected_cell = None
        Window.bind(on_key_down=self.on_key_down)

    def on_kv_post(self, base_widget):
        container = self.ids.board_container
        self.boxes = []
        for _ in range(9):
            box = GridLayout(rows=3, cols=3, spacing=1)
            container.add_widget(box)
            self.boxes.append(box)

        for r in range(9):
            for c in range(9):
                btn = Button(text="",
                            font_size=24,
                            background_color=(1, 1, 1, 1)
                            )
                

        self.cells = {}
        for r in range(9):
            for c in range(9):
                btn = Button(text="",
                         font_size=24,
                         background_color=(1, 1, 1, 1))
                self.cells[(r, c)] = btn       
                btn.bind(on_release=lambda btn, row=r, col=c: self.touch_cell(row, col))
                box_index = (r // 3) * 3 + (c // 3)
                self.boxes[box_index].add_widget(btn)
        

        
        

    def on_enter(self):
        self.generate_puzzle()
        self.load_puzzle()
       

    def generate_puzzle(self):
        base_grid = [[0]*9 for _ in range(9)]
        self.solve(base_grid)
        self.solution = [row[:] for row in base_grid]
        self.grid = [row[:] for row in self.solution]

        empties = random.sample(range(81), 40)
        for i in empties:
            self.grid[i // 9][i % 9] = 0


    def solve(self, grid):
        for r in range(9):
            for c in range(9):
                if grid[r][c] == 0:
                    numbers = list(range(1, 10))
                    random.shuffle(numbers)
                    for num in numbers:
                        if self.is_safe(grid, r, c, num):
                            grid[r][c] = num
                            if self.solve(grid):
                                return True
                            grid[r][c] = 0
                    return False
        return True   

    def is_safe(self, grid, row, col, num):
        if num in grid[row]:
            return False
        if num in [grid[r][col] for r in range(9)]:
            return False
        
        box_r = (row // 3) * 3
        box_c = (col // 3) * 3
        for r in range(3):
            for c in range(3):
                if grid[box_r + r][box_c + c] == num:
                    return False
        return True        

    def load_puzzle(self):
        for r in range(9):
            for c in range(9):
                value = self.grid[r][c]
                cell = self.cells[(r, c)]
                cell.text = str(value) if value != 0 else ""
                cell.background_color = (0.9, 0.9, 0.9, 1) if value != 0 else (1, 1, 1, 1)

    def touch_cell(self, row, col):
        if not (0 <= row < 9 and 0 <= col < 9):
            return False
        self.selected = (row, col)
        self.highlight(row, col)

    def highlight(self, row, col):
        for r in range(9):
            for c in range(9):
                self.cells[(r, c)].background_color = (1, 1, 1, 1)
        self.cells[(row, col)].background_color = (0.3, 0.7, 1, 1)
    
    def on_key_down(self, window, key, scancode, codepoint, modifier):
        if self.selected is None:
            return
        if self.selected and codepoint in ["0", "1", "2", "3", "4", "5", "6", "7", "8", "9"]:
            row, col = self.selected
            choice = int(codepoint)
            self.place_number(row, col, choice)

    def place_number(self, row, col, choice):

        if choice == 0:
            self.grid[row][col] = 0
            self.cells[(row,col)].text = ""
            return
    
        if self.grid[row][col] != 0:
            return

        if self.CheckTrue(row, col, choice):
            self.cells[(row,col)].text = str(choice)
            self.grid[row][col] = choice
            self.cells[(row,col)].background_color = (0, 0, 1, 1)
            self.updateprogress()
        else:
            self.cells[(row,col)].text = str(choice)
            self.cells[(row,col)].color = [1, 0, 0, 1]

            app = App.get_running_app()
            app.losses += 1
            app.shared_data["losses"] = app.losses
            app.save_data()
            popup = Factory.LossPopup()
            popup.bind(on_dismiss=self.return_home)
            popup.open()
            return

    def CheckTrue(self, row, col, choice):
        if choice == self.solution[row][col]:
            return True
        return False

    def updateprogress(self):
        correct_cells = 0
        for r in range(9):
            for c in range(9):
                if self.grid[r][c] == self.solution[r][c]:
                    correct_cells += 1
        self.ids.progress_bar.value = correct_cells/81 * 81
        self.check_win()

    def check_win(self):
        if self.ids.progress_bar.value >= 81: 
            app = App.get_running_app()
            app.wins += 1
            app.shared_data["wins"] = app.wins
            app.save_data()
            
            popup = Factory.VictoryPopup()
            popup.bind(on_dismiss=self.return_home)
            popup.open()

    def return_home(self, *args):
        self.manager.current = "home"

class SudokuApp(App):
    wins = NumericProperty(0)
    losses = NumericProperty(0)
    shared_data = DictProperty({wins: 0, losses: 0})

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.shared_data = self.load_data()
        self.wins = self.shared_data["wins"]
        self.losses = self.shared_data["losses"]
        self.selected = None
    
    def build(self):
        sm = ScreenManager()
        sm.add_widget(HomeScreen(name="home"))
        return sm

    def load_data(self):
        try:
            with open(DATA,"r") as f:
                pdata = json.load(f)
            return pdata
        except FileNotFoundError:
            return { "wins" : 0, "losses": 0}
        except json.JSONDecodeError:
            return {"wins": 0, "losses": 0}
        
    
    def save_data(self):  
        with open(DATA, "w") as f:
            json.dump(self.shared_data, f)

        
    def go_to_board(self):
        sm = self.root
        if not sm.has_screen("board"):
            sm.add_widget(Board(name="board"))
        sm.current = "board"

    






if __name__== "__main__":
    SudokuApp().run()