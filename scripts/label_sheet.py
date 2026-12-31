# /// script
# requires-python = ">=3.12"
# dependencies = ["openpyxl==3.1.5"]
# ///
"""Label the judge sample in Excel. Each student gets a separate file and cannot see the other's labels.

    uv run --script scripts/label_sheet.py make    create one Excel file per student
    uv run --script scripts/label_sheet.py save    copy the labels into data/judge_labels.csv
"""

import argparse
import csv
import math
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

DATA = Path(__file__).parent.parent / "data"
SHEET = DATA / "judge_labels.csv"
STUDENTS = (1, 2)

# Title and width of each column. The order must match the row that write_pairs adds.
COLUMNS = [
    ("Pair", 6),
    ("Slide", 15),
    ("Text on the slide", 84),
    ("Question", 28),
    ("Answer", 34),
    ("Answerable?\nThe slide has what you need to answer the question.", 17),
    ("Correct?\nThe answer is right and it answers this question.", 17),
    ("Notes (optional)", 20),
]
FIRST_ROW = 2
FONT = "Arial"
YELLOW = PatternFill("solid", bgColor="FFFF99")
DARK = PatternFill("solid", fgColor="143B52")
LINE = Border(bottom=Side(style="thin", color="BFBFBF"))

GUIDE = [
    ("How to label", True),
    ("1. Go to the sheet “Labels” at the bottom of the window.", False),
    ("2. Read the slide, the question and the answer. Use only the slide, not what you already know.", False),
    ("3. Choose y or n in the two yellow cells. A cell turns white when it is filled in.", False),
    ("4. Work alone. Do not discuss the pairs before both of you are done.", False),
    ("5. Save and close the file. Do not change the pair numbers.", False),
    ("Three examples (not from the sample)", True),
    ("Slide: “A token is a piece of text, often part of a word.”", False),
    ("Question “What is a token?”, answer “A piece of text, often part of a word.”  →  answerable y, correct y", False),
    ("Question “What is a token?”, answer “Tokens cost money.”  →  answerable y, correct n", False),
    ("Question “Who invented tokens?”, answer “A piece of text.”  →  answerable n, correct n", False),
]


def workbook_path(student: int) -> Path:
    return DATA / f"judge_labels_student{student}.xlsx"


def read_sheet() -> list[dict]:
    with SHEET.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file, delimiter=";"))


def row_height(text: str, width: int) -> float:
    """Estimate the height that wrapped text needs. Excel does not allow more than 409 points."""
    lines = sum(max(1, math.ceil(len(line) / width)) for line in text.splitlines())
    return min(409, 13 * lines + 10)


def write_guide(book: Workbook) -> None:
    sheet = book.worksheets[0]
    sheet.title = "Start here"
    sheet.sheet_view.showGridLines = False
    sheet.column_dimensions["A"].width = 130
    for number, (text, is_title) in enumerate(GUIDE, 1):
        cell = sheet.cell(number, 1, text)
        cell.font = Font(name=FONT, size=14 if is_title else 11, bold=is_title)
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        sheet.row_dimensions[number].height = 34 if is_title else 22


def write_pairs(book: Workbook, pairs: list[dict]) -> None:
    sheet = book.create_sheet("Labels")
    for number, (title, width) in enumerate(COLUMNS, 1):
        cell = sheet.cell(1, number, title)
        cell.font = Font(name=FONT, size=10, bold=True, color="FFFFFF")
        cell.fill = DARK
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        sheet.column_dimensions[cell.column_letter].width = width
    sheet.row_dimensions[1].height = 70

    for number, pair in enumerate(pairs, FIRST_ROW):
        values = [pair["id"], pair["slide_id"], pair["slide"], pair["question"], pair["answer"], None, None, None]
        for column, value in enumerate(values, 1):
            cell = sheet.cell(number, column, value)
            is_label = column in (6, 7)
            cell.font = Font(name=FONT, size=14 if is_label else 10, bold=is_label)
            cell.alignment = Alignment(wrap_text=True, vertical="top", horizontal="center" if is_label else "left")
            cell.border = LINE
        sheet.row_dimensions[number].height = max(row_height(pair["slide"], COLUMNS[2][1]),
                                                  row_height(pair["question"], COLUMNS[3][1]),
                                                  row_height(pair["answer"], COLUMNS[4][1]))

    labels = f"F{FIRST_ROW}:G{FIRST_ROW + len(pairs) - 1}"
    # A list with two choices prevents typing mistakes such as "yess".
    choice = DataValidation(type="list", formula1='"y,n"', allow_blank=True, showErrorMessage=True,
                            errorTitle="Label", error="Choose y or n.")
    sheet.add_data_validation(choice)
    choice.add(labels)
    # Empty label cells are yellow, so you can see what is still open.
    sheet.conditional_formatting.add(labels, FormulaRule(formula=[f"ISBLANK(F{FIRST_ROW})"], fill=YELLOW))
    # The titles stay visible while you scroll. The print settings keep all columns on one page.
    sheet.freeze_panes = f"A{FIRST_ROW}"
    sheet.page_setup.orientation = "landscape"
    sheet.page_setup.paperSize = sheet.PAPERSIZE_A4
    sheet.page_setup.fitToHeight = 0
    sheet.sheet_properties.pageSetUpPr.fitToPage = True
    sheet.print_title_rows = "1:1"


def make() -> None:
    """Create both files. An existing file may hold labels, so it is never replaced."""
    pairs = read_sheet()
    for student in STUDENTS:
        path = workbook_path(student)
        if path.exists():
            print(f"{path.name} already exists, so it stays as it is.")
            continue
        book = Workbook()
        write_guide(book)
        write_pairs(book, pairs)
        book.save(path)
        print(f"Created data/{path.name}")


def read_student(student: int) -> dict[str, tuple[str, str, str]]:
    """Read the two labels and the note for every pair in one student's file."""
    sheet = load_workbook(workbook_path(student))["Labels"]
    found = {}
    for row in sheet.iter_rows(min_row=FIRST_ROW, values_only=True):
        if not row[0]:
            continue
        answerable, correct, note = (str(value or "").strip() for value in row[5:8])
        answerable, correct = answerable.lower(), correct.lower()
        if answerable not in ("y", "n", "") or correct not in ("y", "n", ""):
            raise SystemExit(f"Student {student}, pair {row[0]}: use y or n.")
        found[row[0]] = answerable, correct, note
    return found


def save() -> None:
    """Copy the labels into the CSV that the score command reads. The slides and questions stay the same."""
    pairs = read_sheet()
    notes = {pair["id"]: [] for pair in pairs}
    for student in STUDENTS:
        if not workbook_path(student).exists():
            print(f"Student {student}: no file, so these columns stay as they are.")
            continue
        labels = read_student(student)
        if set(labels) != set(notes):
            raise SystemExit(f"Student {student}: the pair numbers do not match {SHEET.name}.")
        for pair in pairs:
            answerable, correct, note = labels[pair["id"]]
            pair[f"student{student}_answerable"] = answerable
            pair[f"student{student}_correct"] = correct
            if note:
                notes[pair["id"]].append(f"student {student}: {note}")
        done = sum(bool(answerable and correct) for answerable, correct, _ in labels.values())
        print(f"Student {student}: {done} of {len(pairs)} pairs labelled.")
    for pair in pairs:
        pair["notes"] = " | ".join(notes[pair["id"]]) or pair["notes"]

    with SHEET.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(pairs[0]), delimiter=";")
        writer.writeheader()
        writer.writerows(pairs)
    print(f"Saved in data/{SHEET.name}. Next: uv run --locked python -m companion.judge score")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["make", "save"])
    command = parser.parse_args().command
    try:
        make() if command == "make" else save()
    except PermissionError as err:
        # Windows locks a file while Excel has it open.
        raise SystemExit(f"Close {Path(err.filename).name} in Excel and try again.")


if __name__ == "__main__":
    main()
