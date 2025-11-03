import tkinter as tk
from tkinter import messagebox
import random
from qiskit import QuantumCircuit, transpile
from qiskit_aer import Aer


class QuantumGame:
    def __init__(self, master):
        self.master = master
        self.master.title("🧠 Quantum Bit Guessing Game")
        self.master.geometry("600x480")
        self.master.config(bg="#101820")  # Dark background

        self.score = 0
        self.round = 1
        self.max_rounds = 10

        # Title label
        self.title_label = tk.Label(
            master, text="Quantum Bit Guessing Game",
            font=("Helvetica", 20, "bold"), bg="#101820", fg="#FEE715"
        )
        self.title_label.pack(pady=15)

        # Instructions
        self.instruction_label = tk.Label(
            master,
            text="Guess the hidden quantum state before measurement!\nPossible states: |0⟩, |1⟩, or superposition",
            font=("Helvetica", 12),
            bg="#101820", fg="white"
        )
        self.instruction_label.pack(pady=5)

        # Round and score labels
        self.round_label = tk.Label(master, text=f"Round: {self.round}/{self.max_rounds}",
                                    font=("Helvetica", 12, "bold"), bg="#101820", fg="#FEE715")
        self.round_label.pack(pady=3)

        self.score_label = tk.Label(master, text=f"Score: {self.score}",
                                    font=("Helvetica", 12, "bold"), bg="#101820", fg="#00FFAB")
        self.score_label.pack(pady=3)

        # Radio buttons for guesses
        self.guess_var = tk.StringVar(value="|0⟩")
        self.radio_frame = tk.Frame(master, bg="#101820")
        self.radio_frame.pack(pady=10)

        for state in ["|0⟩", "|1⟩", "superposition"]:
            tk.Radiobutton(
                self.radio_frame, text=state, variable=self.guess_var, value=state,
                font=("Helvetica", 13), bg="#101820", fg="white", selectcolor="#282828"
            ).pack(side="left", padx=10)

        # Buttons
        self.play_button = tk.Button(
            master, text="Measure Qubit", command=self.play_round,
            bg="#FEE715", fg="#101820", font=("Helvetica", 13, "bold"),
            width=18, relief="ridge", bd=3
        )
        self.play_button.pack(pady=15)

        self.reset_button = tk.Button(
            master, text="Reset Game", command=self.reset_game,
            bg="#00FFAB", fg="#101820", font=("Helvetica", 12, "bold"),
            width=15, relief="ridge", bd=3
        )
        self.reset_button.pack(pady=5)

        # Info frame
        self.info_frame = tk.Frame(master, bg="#101820")
        self.info_frame.pack(pady=20)

        self.hidden_state_label = tk.Label(self.info_frame, text="", font=("Helvetica", 12),
                                           bg="#101820", fg="#FFD580")
        self.hidden_state_label.pack(pady=3)

        self.guess_label = tk.Label(self.info_frame, text="", font=("Helvetica", 12),
                                    bg="#101820", fg="#ADD8E6")
        self.guess_label.pack(pady=3)

        self.measure_label = tk.Label(self.info_frame, text="", font=("Helvetica", 12),
                                      bg="#101820", fg="#FFB6C1")
        self.measure_label.pack(pady=3)

        self.result_label = tk.Label(master, text="", font=("Helvetica", 14, "bold"),
                                     bg="#101820")
        self.result_label.pack(pady=10)

    def play_round(self):
        if self.round > self.max_rounds:
            messagebox.showinfo("Game Over", f"🎉 Final Score: {self.score}/{self.max_rounds}")
            return

        # Randomly pick the hidden qubit state
        hidden_state = random.choice(["|0⟩", "|1⟩", "superposition"])

        # Create a 1-qubit quantum circuit
        circuit = QuantumCircuit(1, 1)

        if hidden_state == "|1⟩":
            circuit.x(0)  # Flip to |1⟩
        elif hidden_state == "superposition":
            circuit.h(0)  # Apply Hadamard to make (|0⟩ + |1⟩)/√2

        circuit.measure(0, 0)

        backend = Aer.get_backend("aer_simulator")
        compiled = transpile(circuit, backend)
        result = backend.run(compiled, shots=1).result()
        counts = result.get_counts()
        measured = "|1⟩" if "1" in counts else "|0⟩"

        user_guess = self.guess_var.get()

        # Update info display
        self.hidden_state_label.config(text=f"🔒 Hidden State: {hidden_state}")
        self.guess_label.config(text=f"🧠 Your Guess: {user_guess}")
        self.measure_label.config(text=f"⚙️ Measurement Result: {measured}")

        # Determine correctness
        if user_guess == hidden_state:
            self.score += 1
            self.result_label.config(text="✅ Correct Guess!", fg="#00FFAB")
        else:
            self.result_label.config(text="❌ Incorrect Guess!", fg="#FF4C4C")

        # Update round and score labels
        self.round += 1
        self.round_label.config(text=f"Round: {self.round}/{self.max_rounds}")
        self.score_label.config(text=f"Score: {self.score}")

        if self.round > self.max_rounds:
            messagebox.showinfo("Game Over", f"🎯 Game Over!\nYour Final Score: {self.score}/{self.max_rounds}")

    def reset_game(self):
        self.score = 0
        self.round = 1
        self.round_label.config(text=f"Round: {self.round}/{self.max_rounds}")
        self.score_label.config(text=f"Score: {self.score}")
        self.hidden_state_label.config(text="")
        self.guess_label.config(text="")
        self.measure_label.config(text="")
        self.result_label.config(text="")
        messagebox.showinfo("Reset", "Game has been reset!")


# --- Run GUI ---
if __name__ == "__main__":
    root = tk.Tk()
    app = QuantumGame(root)
    root.mainloop()
