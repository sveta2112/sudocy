"""Графическое приложение «Судоку» на Tkinter."""

import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

from sudoku import BOX, PUZZLES, SIZE, SudokuBoard

MIN_WIDTH = 460
MIN_HEIGHT = 525
BACKGROUND = "#edf1f5"
LINE = "#384759"
GIVEN = "#e4ebf2"
ERROR = "#ffd9d7"


class WindowSizeDialog(simpledialog.Dialog):
    """Модальный диалог ввода ширины и высоты в пикселях."""

    def body(self, frame):
        ttk.Label(frame, text="Ширина, px").grid(row=0, column=0, sticky="w")
        ttk.Label(frame, text="Высота, px").grid(row=1, column=0, sticky="w")
        self.width_input = ttk.Entry(frame, width=10)
        self.height_input = ttk.Entry(frame, width=10)
        self.width_input.grid(row=0, column=1, padx=8, pady=4)
        self.height_input.grid(row=1, column=1, padx=8, pady=4)
        self.width_input.insert(0, str(self.parent.winfo_width()))
        self.height_input.insert(0, str(self.parent.winfo_height()))
        return self.width_input

    def buttonbox(self):
        buttons = ttk.Frame(self)
        ttk.Button(buttons, text="Применить", command=self.ok).pack(
            side="left", padx=4
        )
        ttk.Button(buttons, text="Отмена", command=self.cancel).pack(
            side="left", padx=4
        )
        self.bind("<Return>", self.ok)
        self.bind("<Escape>", self.cancel)
        buttons.pack(pady=(0, 10))

    def validate(self):
        max_width, max_height = self.max_size()
        try:
            width = int(self.width_input.get())
            height = int(self.height_input.get())
            if not (MIN_WIDTH <= width <= max_width
                    and MIN_HEIGHT <= height <= max_height):
                raise ValueError("Размер окна выходит за допустимые пределы.")
        except ValueError:
            messagebox.showerror(
                "Некорректный размер",
                "Введите целые числа.\n"
                f"Ширина: {MIN_WIDTH}–{max_width} px.\n"
                f"Высота: {MIN_HEIGHT}–{max_height} px.",
                parent=self,
            )
            return False
        self.result = (width, height)
        return True

    def max_size(self):
        return (
            max(MIN_WIDTH, self.parent.winfo_screenwidth() - 30),
            max(MIN_HEIGHT, self.parent.winfo_screenheight() - 90),
        )


class SudokuApp:
    """Создаёт окно и связывает действия пользователя с игровым полем."""

    def __init__(self, root):
        self.root = root
        self.puzzle_index = 0
        self.board = SudokuBoard(PUZZLES[self.puzzle_index])
        self.entries = []
        self.status = tk.StringVar(master=root)

        root.title("Судоку")
        root.minsize(MIN_WIDTH, MIN_HEIGHT)
        root.geometry("540x650")
        root.configure(background=BACKGROUND)
        self.build_menu()
        self.build_window()
        self.show_board()

    def build_menu(self):
        menu = tk.Menu(self.root, tearoff=False)
        game = tk.Menu(menu, tearoff=False)
        game.add_command(label="Новая игра", command=self.new_game)
        game.add_command(label="Начать заново", command=self.reset_game)
        game.add_command(label="Проверить", command=self.check_board)
        game.add_separator()
        game.add_command(label="Выход", command=self.root.destroy)
        menu.add_cascade(label="Игра", menu=game)

        view = tk.Menu(menu, tearoff=False)
        view.add_command(label="Размер окна…", command=self.resize_window)
        menu.add_cascade(label="Вид", menu=view)

        help_menu = tk.Menu(menu, tearoff=False)
        help_menu.add_command(label="Правила", command=self.show_rules)
        menu.add_cascade(label="Справка", menu=help_menu)
        self.root.configure(menu=menu)

    def build_window(self):
        tk.Label(
            self.root, text="Судоку", background=BACKGROUND,
            foreground="#203247", font=("Segoe UI", 20, "bold"),
        ).pack(pady=(9, 0))
        tk.Label(
            self.root, text="Заполните пустые клетки цифрами от 1 до 9",
            background=BACKGROUND, foreground="#384759",
            font=("Segoe UI", 10),
        ).pack(pady=(0, 8))

        field = tk.Frame(self.root, background=LINE, padx=2, pady=2)
        field.pack(fill="both", expand=True, padx=20)
        validator = (self.root.register(self.valid_digit), "%P")

        for row in range(SIZE):
            field.rowconfigure(row, weight=1, uniform="cell")
            field.columnconfigure(row, weight=1, uniform="cell")
            self.entries.append([])
            for column in range(SIZE):
                entry = tk.Entry(
                    field, width=1, justify="center", relief="flat",
                    highlightthickness=2, highlightbackground="white",
                    highlightcolor="#376d9d", background="white",
                    foreground="#184e80", readonlybackground=GIVEN,
                    font=("Segoe UI", 15), validate="key",
                    validatecommand=validator,
                )
                entry.grid(
                    row=row, column=column, sticky="nsew",
                    padx=(2 if column and column % BOX == 0 else 0, 1),
                    pady=(2 if row and row % BOX == 0 else 0, 1),
                )
                self.entries[row].append(entry)

        buttons = tk.Frame(self.root, background=BACKGROUND)
        buttons.pack(pady=(9, 4))
        ttk.Button(buttons, text="Новая игра", command=self.new_game).pack(
            side="left", padx=4, ipadx=5
        )
        ttk.Button(buttons, text="Проверить", command=self.check_board).pack(
            side="left", padx=4, ipadx=5
        )
        tk.Label(
            self.root, textvariable=self.status, background=BACKGROUND,
            foreground="#384759", font=("Segoe UI", 10),
        ).pack(pady=(0, 9))

    @staticmethod
    def valid_digit(proposed):
        return proposed == "" or (
            len(proposed) == 1 and proposed in "123456789"
        )

    def show_board(self):
        for row, line in enumerate(self.entries):
            for column, entry in enumerate(line):
                given = self.board.is_given(row, column)
                entry.configure(
                    state="normal", background="white",
                    readonlybackground=GIVEN,
                    highlightbackground=GIVEN if given else "white",
                    foreground="#203247" if given else "#184e80",
                    takefocus=not given,
                )
                entry.delete(0, tk.END)
                digit = self.board.values[row][column]
                if digit:
                    entry.insert(0, str(digit))
                if given:
                    entry.configure(state="readonly")
        self.status.set(f"Поле {self.puzzle_index + 1} из {len(PUZZLES)}.")

    def new_game(self):
        self.puzzle_index = (self.puzzle_index + 1) % len(PUZZLES)
        self.board = SudokuBoard(PUZZLES[self.puzzle_index])
        self.show_board()

    def reset_game(self):
        self.board.reset()
        self.show_board()

    def check_board(self):
        try:
            for row, line in enumerate(self.entries):
                for column, entry in enumerate(line):
                    if not self.board.is_given(row, column):
                        digit = int(entry.get() or "0")
                        self.board.set_value(row, column, digit)
        except (ValueError, tk.TclError):
            self.status.set("Не удалось прочитать поле. Проверьте ввод.")
            return

        conflicts = self.board.conflicts()
        for row, line in enumerate(self.entries):
            for column, entry in enumerate(line):
                given = self.board.is_given(row, column)
                fill = ERROR if (row, column) in conflicts else (
                    GIVEN if given else "white"
                )
                entry.configure(
                    background=fill, readonlybackground=fill,
                    highlightbackground=fill,
                )

        if conflicts:
            self.status.set("Есть повторяющиеся цифры. Проверьте подсветку.")
        elif not self.board.is_full():
            self.status.set("Повторов нет. Остались пустые клетки.")
        else:
            self.status.set("Судоку решено!")
            messagebox.showinfo("Победа", "Судоку решено!", parent=self.root)

    def resize_window(self):
        try:
            dialog = WindowSizeDialog(self.root, title="Размер окна")
            if dialog.result is not None:
                width, height = dialog.result
                self.root.state("normal")
                self.root.geometry(f"{width}x{height}")
        except tk.TclError:
            self.status.set("Не удалось изменить размер окна.")

    def show_rules(self):
        messagebox.showinfo(
            "Правила судоку",
            "Заполните клетки цифрами от 1 до 9.\n"
            "Цифры не должны повторяться в строках, столбцах и блоках 3 × 3.\n"
            "Исходные цифры менять нельзя. Backspace очищает клетку.",
            parent=self.root,
        )


def main():
    root = tk.Tk()
    SudokuApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
