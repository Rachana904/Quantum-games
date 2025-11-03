import tkinter as tk
from tkinter import messagebox, scrolledtext
import random
import time

# === Exact logic GUI version of your console Quantum Tic Tac Toe ===

class QuantumTicTacToeGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Quantum Tic Tac Toe (A vs B)")
        self.root.resizable(False, False)

        # Game state exactly as in your console version
        self.board = [[" " for _ in range(3)] for _ in range(3)]
        self.move_history = []  # list of tuples (player, move_number, pos1, pos2)
        self.move_number = 1
        self.players = ["A", "B"]   # players (A -> X, B -> O)
        self.current_player = "A"
        self.selected_positions = []  # temporary selection of two positions (1..9)

        # --- Top: Title & Info ---
        title = tk.Label(root, text="Quantum Tic Tac Toe", font=("Helvetica", 18, "bold"))
        title.grid(row=0, column=0, columnspan=3, pady=(8,4))

        self.info_label = tk.Label(root, text=f"Player {self.current_player}'s turn (Select 2 cells)", font=("Helvetica", 12))
        self.info_label.grid(row=1, column=0, columnspan=3, pady=(0,8))

        # --- Board buttons (3x3) ---
        self.buttons = []
        for i in range(9):
            btn = tk.Button(root, text=" ", font=("Helvetica", 14), width=8, height=4,
                            command=lambda idx=i: self.cell_click(idx))
            btn.grid(row=(i//3)+2, column=i%3, padx=6, pady=6)
            self.buttons.append(btn)

        # --- Log area for showing moves & collapse steps ---
        log_label = tk.Label(root, text="Game Log / Collapse Steps:", font=("Helvetica", 10, "bold"))
        log_label.grid(row=5, column=0, columnspan=3, sticky="w", padx=6)

        self.log = scrolledtext.ScrolledText(root, width=38, height=8, state="disabled", wrap="word")
        self.log.grid(row=6, column=0, columnspan=3, padx=6, pady=(0,8))

        # --- Footer: Restart Button ---
        self.restart_btn = tk.Button(root, text="Restart Game", command=self.prompt_restart)
        self.restart_btn.grid(row=7, column=0, columnspan=3, pady=(0,8))

        # initial display
        self.display_board()
        self.append_log("Welcome! Player A uses X, Player B uses O.")
        self.append_log("Each move: select TWO distinct cells (1-9).")

    # -------------------------
    # Helpers: mapping & UI
    # -------------------------
    def position_to_coords(self, pos):
        row = (pos - 1) // 3
        col = (pos - 1) % 3
        return row, col

    def coords_to_pos(self, coords):
        r, c = coords
        return r * 3 + c + 1

    def display_board(self):
        """Update the 3x3 buttons to reflect current board (quantum labels or collapsed values)."""
        for r in range(3):
            for c in range(3):
                text = self.board[r][c]
                # show blank for single-space
                if text == " ":
                    text = " "
                self.buttons[r*3 + c].config(text=text, bg="SystemButtonFace", relief="raised")

    def append_log(self, msg):
        """Append a line to the log box and auto-scroll."""
        self.log.config(state="normal")
        self.log.insert("end", msg + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    # -------------------------
    # Click handling & moves
    # -------------------------
    def cell_click(self, index):
        pos = index + 1  # 1..9
        # If user selects same cell twice in same move, disallow (console logic required distinct)
        if pos in self.selected_positions:
            messagebox.showwarning("Invalid selection", "You already selected this cell for this move. Choose a different cell.")
            return

        # add selection
        self.selected_positions.append(pos)
        # highlight selection visually
        self.buttons[index].config(relief="sunken", bg="#cfe8ff")

        if len(self.selected_positions) == 2:
            # Apply the move exactly as console add_quantum_move
            pos1, pos2 = self.selected_positions
            player = self.current_player
            move_num = self.move_number

            for p in [pos1, pos2]:
                r, c = self.position_to_coords(p)
                if self.board[r][c] == " ":
                    self.board[r][c] = f"({move_num}{'X' if player=='A' else 'O'})"
                else:
                    self.board[r][c] += f",{move_num}{'X' if player=='A' else 'O'}"

            self.move_history.append((player, move_num, pos1, pos2))
            self.append_log(f"Move {move_num}{player}: positions {pos1} & {pos2} placed.")
            self.display_board()

            # Check collapse condition (exact check_cycle)
            if self.check_cycle():
                # reset selection visuals before collapse
                for b in self.buttons:
                    b.config(relief="raised", bg="SystemButtonFace")
                self.selected_positions = []
                self.root.after(200, self.collapse_board)  # small delay then collapse
                return

            # otherwise continue to next player and move
            self.move_number += 1
            if self.move_number > 9:
                # same behavior as console: if no collapse after 9 moves -> draw
                self.append_log("No collapse detected — ending game as draw.")
                messagebox.showinfo("Draw", "No collapse detected — ending game as draw.")
                self.reset_board()
                return

            # switch player
            self.current_player = "B" if player == "A" else "A"
            self.info_label.config(text=f"Player {self.current_player}'s turn (Select 2 cells)")
            # clear selections and visuals
            self.selected_positions = []
            for b in self.buttons:
                b.config(relief="raised", bg="SystemButtonFace")

    # -------------------------
    # Cycle detection (same as console)
    # -------------------------
    def check_cycle(self):
        for r in range(3):
            for c in range(3):
                cell = self.board[r][c]
                # count X and O appearances (labels like "(1X),(2O)")
                if cell.count("X") > 1 or cell.count("O") > 1:
                    self.append_log(f"Collapse trigger detected at cell {(r*3+c)+1} (contains {cell}).")
                    return True
        return False

    # -------------------------
    # Collapse logic (exact algorithm)
    # -------------------------
    def collapse_board(self):
        # announce collapse
        self.append_log("⚡ Quantum Collapse Detected! Starting collapse sequence...")
        messagebox.showinfo("Collapse!", "⚡ Quantum Collapse Detected!\nCollapsing the board...")

        # create empty classical grid
        collapsed = [[" " for _ in range(3)] for _ in range(3)]

        # We will iterate moves in the order they were played — same as your console
        for move in self.move_history:
            player, move_num, pos1, pos2 = move
            # choose randomly one of the two positions
            chosen_pos = random.choice([pos1, pos2])
            r, c = self.position_to_coords(chosen_pos)

            # Log which position was chosen for this move
            symbol = 'X' if player == 'A' else 'O'
            self.append_log(f"Move {move_num}{player} ({pos1},{pos2}): chosen -> {chosen_pos} ({symbol}).")

            # Visual highlight for chosen pos
            idx = (r * 3 + c)
            # briefly highlight chosen cell
            self.buttons[idx].config(bg="#b7ffb7")
            self.root.update()
            time.sleep(0.45)

            # assign collapsed symbol (earlier moves may be overwritten here by later ones - this matches your console's approach where final assignment is direct)
            collapsed[r][c] = symbol

            # un-highlight (keep final color after full collapse)
            self.buttons[idx].config(bg="SystemButtonFace")
            self.root.update()
            time.sleep(0.1)

        # After processing all moves, set board to collapsed results
        self.board = collapsed
        self.display_board()
        self.append_log("Collapse finished. Final classical board shown.")

        # Check winner using X/O mapping
        winner_sym = self.check_winner_symbol()
        if winner_sym:
            winner_player = "A" if winner_sym == 'X' else "B"
            self.append_log(f"Player {winner_player} ({winner_sym}) wins after collapse!")
            messagebox.showinfo("Winner", f"🏆 Player {winner_player} ({winner_sym}) wins after collapse!")
        else:
            self.append_log("It's a draw after collapse!")
            messagebox.showinfo("Draw", "🤝 It's a draw after collapse!")

        # After result, ask whether to restart
        self.ask_restart()

    # -------------------------
    # Winner check on collapsed board (X or O)
    # -------------------------
    def check_winner_symbol(self):
        b = self.board
        lines = [
            (0,1,2),(3,4,5),(6,7,8),
            (0,3,6),(1,4,7),(2,5,8),
            (0,4,8),(2,4,6)
        ]
        for (i,j,k) in lines:
            ri,ci = divmod(i, 3)
            rj,cj = divmod(j, 3)
            rk,ck = divmod(k, 3)
            if b[ri][ci] != " " and b[ri][ci] == b[rj][cj] == b[rk][ck]:
                return b[ri][ci]  # 'X' or 'O'
        return None

    # -------------------------
    # Restart handling
    # -------------------------
    def ask_restart(self):
        answer = messagebox.askyesno("Restart", "Do you want to restart the game?")
        if answer:
            self.reset_board()
        else:
            self.append_log("Game ended by user.")
            self.root.destroy()

    def prompt_restart(self):
        # Called by the Restart button during play (resets immediately)
        answer = messagebox.askyesno("Restart", "Do you want to restart the game now?")
        if answer:
            self.reset_board()

    def reset_board(self):
        self.board = [[" " for _ in range(3)] for _ in range(3)]
        self.move_history.clear()
        self.move_number = 1
        self.current_player = "A"
        self.selected_positions = []
        self.info_label.config(text=f"Player {self.current_player}'s turn (Select 2 cells)")
        self.display_board()
        self.log.config(state="normal")
        self.log.delete("1.0", "end")
        self.log.config(state="disabled")
        self.append_log("Game reset. Player A starts (X).")

# === Run ===
if __name__ == "__main__":
    root = tk.Tk()
    app = QuantumTicTacToeGUI(root)
    root.mainloop()
