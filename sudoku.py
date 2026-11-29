"""Игровое поле и правила судоку."""

SIZE = 9
BOX = 3

# 0 обозначает пустую клетку. Каждое поле имеет единственное решение.
PUZZLES = (
    (
        "530070000", "600195000", "098000060",
        "800060003", "400803001", "700020006",
        "060000280", "000419005", "000080079",
    ),
    (
        "003020600", "900305001", "001806400",
        "008102900", "700000008", "006708200",
        "002609500", "800203009", "005010300",
    ),
    (
        "200080300", "060070084", "030500209",
        "000105408", "000000000", "402706000",
        "301007040", "720040060", "004010003",
    ),
)


class SudokuBoard:
    """Хранит исходные цифры и текущее состояние поля."""

    def __init__(self, puzzle):
        self.givens = tuple(tuple(map(int, row)) for row in puzzle)
        self.reset()

    def reset(self):
        self.values = [list(row) for row in self.givens]

    def is_given(self, row, column):
        return self.givens[row][column] != 0

    def set_value(self, row, column, value):
        if self.is_given(row, column):
            raise ValueError("Исходную цифру нельзя изменить.")
        if not 0 <= value <= SIZE:
            raise ValueError("Введите цифру от 1 до 9 или очистите клетку.")
        self.values[row][column] = value

    def conflicts(self):
        """Возвращает координаты повторяющихся цифр во всех группах."""
        conflicts = set()
        groups = [[(r, c) for c in range(SIZE)] for r in range(SIZE)]
        groups += [[(r, c) for r in range(SIZE)] for c in range(SIZE)]

        # Всего девять блоков 3 × 3. Каждый проверяется как одна группа.
        for top in range(0, SIZE, BOX):
            for left in range(0, SIZE, BOX):
                groups.append([
                    (r, c)
                    for r in range(top, top + BOX)
                    for c in range(left, left + BOX)
                ])

        for group in groups:
            cells_by_digit = {}
            for row, column in group:
                digit = self.values[row][column]
                if digit:
                    cells_by_digit.setdefault(digit, []).append((row, column))
            for cells in cells_by_digit.values():
                if len(cells) > 1:
                    conflicts.update(cells)
        return conflicts

    def is_full(self):
        return all(all(row) for row in self.values)
