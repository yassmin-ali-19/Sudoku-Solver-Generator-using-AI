import tkinter as tk
from tkinter import messagebox, scrolledtext
from game import fill_board, remove_numbers, ac3_then_backtracking, is_valid

BLOCK_COLORS = ["#FFDEE9", "#B5FFFC", "#FEEAFA", "#E0BBE4", "#C1FFD7", "#FFD6A5", "#A0E7E5", "#FFB5E8", "#FFF5BA"]
BUTTON_COLORS = ["#FF6B6B", "#FFBE0B", "#3A86FF", "#8338EC", "#FB5607"]

# ========================= Logger =========================
class Logger:
    def __init__(self, parent_frame):
        self.text_area = scrolledtext.ScrolledText(
            parent_frame, width=55, height=22,
            font=("Consolas", 10, "bold"),
            bg="#1a1a2e", fg="#00F5D4",
            insertbackground="white",
            borderwidth=3, relief="ridge"
        )
        self.text_area.pack(fill="both", expand=True, pady=10)

    def log(self, message):
        self.text_area.insert(tk.END, message + "\n")
        self.text_area.see(tk.END)

    def clear(self):
        self.text_area.delete(1.0, tk.END)

# ========================= Sudoku Board =========================
class SudokuBoard:
    def __init__(self, parent_frame):
        self.cells = []
        frame = tk.Frame(parent_frame, bg="#222")
        frame.pack()
        for r in range(9):
            row = []
            for c in range(9):
                block_id = (r // 3) * 3 + (c // 3)
                bg_color = BLOCK_COLORS[block_id]
                entry = tk.Entry(
                    frame, width=3, font=("Arial", 20, "bold"), justify="center",
                    bg=bg_color, fg="#2D2A32", highlightthickness=2,
                    highlightbackground="#6c757d", highlightcolor="#FF006E"
                )
                entry.grid(row=r, column=c, padx=3, pady=3)
                row.append(entry)
            self.cells.append(row)

    def get_board(self):
        board = []
        for r in range(9):
            row = []
            for c in range(9):
                val = self.cells[r][c].get().strip()
                if val == "":
                    row.append(0)
                else:
                    try:
                        num = int(val)
                        row.append(num if 1 <= num <= 9 else 0)
                    except:
                        row.append(0)
            board.append(row)
        return board

    def set_board(self, board, disable_filled=False):
        for r in range(9):
            for c in range(9):
                self.cells[r][c].delete(0, tk.END)
                if board[r][c] != 0:
                    self.cells[r][c].insert(0, str(board[r][c]))
                    if disable_filled:
                        self.cells[r][c].config(state="disabled")
                else:
                    block_id = (r // 3) * 3 + (c // 3)
                    self.cells[r][c].config(bg=BLOCK_COLORS[block_id], state="normal")

    def clear(self):
        for r in range(9):
            for c in range(9):
                self.cells[r][c].delete(0, tk.END)
                block_id = (r // 3) * 3 + (c // 3)
                self.cells[r][c].config(bg=BLOCK_COLORS[block_id], state="normal")

# ========================= Controller =========================
class SudokuController:
    def __init__(self, board_gui, logger, difficulty_var, mode, root):
        self.board_gui = board_gui
        self.logger = logger
        self.difficulty_var = difficulty_var
        self.mode = mode
        self.root = root

    def get_attempts_by_difficulty(self):
        diff = self.difficulty_var.get()
        return {"Easy": 30, "Medium": 50, "Hard": 70}.get(diff, 50)

    def check_validity(self):
        board = self.board_gui.get_board()
        for r in range(9):
            for c in range(9):
                val = board[r][c]
                if val != 0:
                    board[r][c] = 0
                    if not is_valid(board, r, c, val):
                        messagebox.showerror("Invalid", f"{val} at ({r+1},{c+1}) violates rules")
                        self.logger.log(f"❗ Invalid value {val} at ({r+1},{c+1})")
                        return
                    board[r][c] = val
        self.logger.log("✅ Board is valid so far.")
        messagebox.showinfo("Validity", "Board is valid.")

    def solve_puzzle(self):
        board = self.board_gui.get_board()
        self.logger.clear()
        self.logger.log("🧠 Solving puzzle using AC-3 + Backtracking...")
        puzzle = [row[:] for row in board]
        if ac3_then_backtracking(puzzle, self.logger):
            self.board_gui.set_board(puzzle)
            self.logger.log("🏁 Puzzle solved!")
            messagebox.showinfo("Solved", "Puzzle solved!")
        else:
            self.logger.log("❌ Could not solve puzzle.")
            messagebox.showerror("Unsolvable", "Puzzle cannot be solved.")

    def generate_random(self):
        self.logger.clear()
        self.logger.log("🎲 Generating random puzzle...")
        board = [[0]*9 for _ in range(9)]
        if fill_board(board):
            remove_numbers(board, self.get_attempts_by_difficulty())
            self.board_gui.set_board(board)
            self.logger.log("📦 Puzzle generated.")
        else:
            messagebox.showerror("Error", "Failed to generate puzzle.")

# ========================= User Input Validation =========================
def attach_interactive_validation(controller):
    if controller.mode != "User Input":
        return

    board_gui = controller.board_gui
    logger = controller.logger

    for r in range(9):
        for c in range(9):
            entry = board_gui.cells[r][c]
            entry._orig_bg = entry.cget("bg")

            def make_handler(rr, cc, ent):
                def handler(event=None):
                    text = ent.get().strip()
                    if text == "":
                        ent.config(bg=ent._orig_bg)
                        return
                    try:
                        v = int(text)
                        if not 1 <= v <= 9:
                            raise ValueError
                    except:
                        ent.config(bg="#ffcccc")
                        logger.log(f"❗ Input '{text}' at ({rr+1},{cc+1}) invalid")
                        return

                    current = board_gui.get_board()
                    current[rr][cc] = 0
                    if is_valid(current, rr, cc, v):
                        ent.config(bg="#ccffcc")
                        logger.log(f"✅ Input {v} at ({rr+1},{cc+1}) valid")
                    else:
                        ent.config(bg="#ffcccc")
                        logger.log(f"❌ Input {v} at ({rr+1},{cc+1}) invalid")
                return handler

            handler = make_handler(r, c, entry)
            entry.bind("<KeyRelease>", handler)
            entry.bind("<FocusOut>", handler)

# ========================= Agent Demo Solver =========================
def agent_demo_solve(board, controller):
    for r in range(9):
        for c in range(9):
            controller.board_gui.cells[r][c].config(state="disabled")

    controller.logger.log("🤖 Agent Demo solving...")
    puzzle = [row[:] for row in board]

    if ac3_then_backtracking(puzzle, controller.logger):
        controller.board_gui.set_board(puzzle, disable_filled=True)
        controller.logger.log("🏁 Agent Demo finished solving!")
    else:
        controller.logger.log("❌ Agent Demo could not solve puzzle.")

# ========================= Mode Selection Window =========================
class ModeSelectionWindow:
    def __init__(self, root):
        root.title("Sudoku Mode Selection")
        root.geometry("400x300")
        root.configure(bg="#ffefff")

        tk.Label(root, text="Select Sudoku Mode", font=("Comic Sans MS", 24, "bold"),
                 bg="#ffefff", fg="#ff006e").pack(pady=30)

        tk.Button(root, text="Agent Demo 🤖", font=("Arial", 16, "bold"), bg="#3A86FF", fg="white",
                  command=lambda: self.open_game(root, "Agent Demo")).pack(pady=15)

        tk.Button(root, text="User Input 👤", font=("Arial", 16, "bold"), bg="#FF6B6B", fg="white",
                  command=lambda: self.open_game(root, "User Input")).pack(pady=15)

    def open_game(self, root, mode):
        root.destroy()
        game_root = tk.Tk()
        SudokuGameWindow(game_root, mode)
        game_root.mainloop()

# ========================= Sudoku Game Window =========================
class SudokuGameWindow:
    def __init__(self, root, mode):
        root.title(f"Sudoku - {mode}")
        root.geometry("1180x720")
        root.configure(bg="#ffefff")

        self.mode = mode

        tk.Label(root, text=f"Sudoku - {mode}", font=("Comic Sans MS", 28, "bold"),
                 bg="#ffefff", fg="#ff006e").pack(pady=10)

        board_frame = tk.Frame(root, bg="#ffefff")
        board_frame.pack(side="left", padx=20, pady=20)

        self.board_gui = SudokuBoard(board_frame)

        right_frame = tk.Frame(root, bg="#ffefff")
        right_frame.pack(side="right", padx=20, pady=20, fill="y")

        tk.Label(right_frame, text="Select Difficulty:", font=("Arial", 14, "bold"),
                 bg="#ffefff", fg="#d000ff").pack(pady=(5, 2))

        self.difficulty_var = tk.StringVar(value="Easy")
        tk.OptionMenu(right_frame, self.difficulty_var, "Easy", "Medium", "Hard").pack(pady=(0, 10))

        self.logger = Logger(right_frame)
        self.controller = SudokuController(self.board_gui, self.logger, self.difficulty_var, mode, root)
        attach_interactive_validation(self.controller)

        btn_frame = tk.Frame(right_frame, bg="#ffefff")
        btn_frame.pack(pady=10)

        def make_btn(text, cmd, color):
            btn = tk.Button(btn_frame, text=text, width=24, font=("Arial", 12, "bold"), fg="white",
                            bg=color, activebackground="#222", activeforeground="white",
                            relief="raised", borderwidth=4, command=cmd)
            btn.pack(pady=5)
            return btn

        # Load Demo Board (Enabled again)
        def load_demo():
            controller = self.controller
            controller.logger.clear()
            controller.logger.log("🎲 Generating demo puzzle...")

            board = [[0]*9 for _ in range(9)]
            if fill_board(board):
                remove_numbers(board, controller.get_attempts_by_difficulty())
                controller.board_gui.set_board(board)
                controller.logger.log(f"📦 Demo puzzle generated ({controller.difficulty_var.get()})")

                if mode == "Agent Demo":
                    agent_demo_solve(board, controller)

            else:
                
                messagebox.showerror("Error", "Failed to generate demo puzzle.")

        # make_btn("Load Demo Board", load_demo, BUTTON_COLORS[0])
        make_btn("Check Validity", self.controller.check_validity, BUTTON_COLORS[1])
        make_btn("Solve Puzzle", self.controller.solve_puzzle, BUTTON_COLORS[2])
        make_btn("Generate Random Puzzle", self.controller.generate_random, BUTTON_COLORS[4])
        make_btn("Clear Board", self.board_gui.clear, BUTTON_COLORS[0])

# ========================= Run =========================
if __name__ == "__main__":
    root = tk.Tk()
    ModeSelectionWindow(root)
    root.mainloop()
