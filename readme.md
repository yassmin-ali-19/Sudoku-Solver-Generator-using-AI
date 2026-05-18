# **🔢 Sudoku Solver & Generator**
  An interactive Sudoku application with AI-powered solving capabilities using AC-3 algorithm and Backtracking search. The application features a colorful GUI built with Tkinter and supports both user input and AI demonstration modes.

**Features**
## 🎮 Two Game Modes
- Agent Demo – Watch the AI solve 
 puzzles automatically

- User Input – Play manually with real-time validation feedback

## 🧠 AI Solving Capabilities
- AC-3 (Arc Consistency) Algorithm – Prunes variable domains by enforcing arc consistency

- Backtracking Search – Solves remaining cells after constraint propagation

- Constraint Satisfaction Problem (CSP) formulation of Sudoku

## 🎲 Puzzle Generation
- Random puzzle generation with three difficulty levels:

  - Easy – 30 removed cells

  - Medium – 50 removed cells

  - Hard – 70 removed cells

- Guaranteed solvable puzzles using solution validation

## ✅ Validation Features
- Real-time validation in User Input mode – cells turn green/red based on validity

- One-click board validity check

- Automatic conflict detection

-------

## **How It Works**

### AC-3 Algorithm
The AC-3 algorithm maintains arc consistency between variables (cells). For each arc (Xi, Xj), it removes values from Xi's domain that have no supporting value in Xj's domain. This significantly reduces the search space before backtracking.

### Puzzle Generation Process

1. Fill Board – Generates a complete valid Sudoku board using randomized backtracking

2. Remove Numbers – Removes cells based on difficulty level while ensuring unique solution

### Solving Pipeline
1. Initialize domains (1-9 for empty cells, single value for clues)

2. Apply AC-3 constraint propagation

3. Assign singleton domains to the board

4. Solve remaining cells with backtracking

### Interface Features
- Color-coded 3x3 blocks – Each block has a distinct pastel color

- Live logging panel – Displays step-by-step AC-3 and backtracking details

- Difficulty selector – Dropdown menu for Easy/Medium/Hard

- Multiple control buttons:

   - Check Validity – Verify current board state

   - Solve Puzzle – Run AC-3 + Backtracking solver

   - Generate Random Puzzle – Create new puzzle with selected difficulty

   - Clear Board – Reset all cells

### Demo Notes
In *Agent Demo* mode:

   - When you generate or load a puzzle, the AI automatically solves it

   - Cells become disabled after solving

   - The logger shows detailed AC-3 propagation steps

In *User Input* mode:

   - Each keystroke triggers validation

   - Valid numbers turn the cell green

   - Invalid numbers turn the cell red

   - Logger displays validation messages

### Algorithm Statistics
When solving a puzzle, the logger displays:

    - Total arcs revised during AC-3

    - Total values pruned from domains

    - Number of singleton assignments

    - Solving time in seconds
