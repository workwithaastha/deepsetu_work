"""Build the quotation template: an Excel sheet where the team fills the yellow cells.

Usage: uv run --with openpyxl --with pillow python tools/build_quotation.py
Writes DeepSetu_Quotation_Template.xlsx in the project root (not committed).
Fill it, then in Excel: File, Save As, PDF. Nothing is sent.
"""
import pathlib
import tempfile

from openpyxl import Workbook
from openpyxl.drawing.image import Image as SheetImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "DeepSetu_Quotation_Template.xlsx"

NAVY, GOLD, BLUE_SOFT, YELLOW = "081A45", "F4A800", "EEF4FF", "FFF5CC"
LINE = Side(style="thin", color="CFDAF0")
MONEY = '"₹"#,##0;-"₹"#,##0;"₹"0'


def main():
    wb = Workbook()
    ws = wb.active
    ws.title = "Quotation"
    ws.sheet_view.showGridLines = False
    for letter, width in zip("ABCDE", (40, 12, 10, 14, 18)):
        ws.column_dimensions[letter].width = width

    def put(cell, value, bold=False, size=10, color="17213B", fill=None, fmt=None, align="left", wrap=False):
        c = ws[cell]
        c.value = value
        c.font = Font(name="Calibri", bold=bold, size=size, color=color)
        c.alignment = Alignment(horizontal=align, vertical="center", wrap_text=wrap)
        if fill:
            c.fill = PatternFill("solid", fgColor=fill)
        if fmt:
            c.number_format = fmt
        return c

    def entry(cell, value=None, fmt=None, align="left", merge=None):
        if merge:
            ws.merge_cells(merge)
        put(cell, value, fill=YELLOW, fmt=fmt, align=align, wrap=True)

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        logo = Image.open(ROOT / "logo_light.png").convert("RGBA")
        logo = logo.crop(logo.getchannel("A").point(lambda a: 255 if a > 20 else 0).getbbox())
        logo.thumbnail((600, 600))
        path = pathlib.Path(tmp) / "logo.png"
        logo.save(path)
        image = SheetImage(str(path))
        image.width, image.height = 190, round(190 * logo.height / logo.width)
        ws.add_image(image, "A1")

        for r in range(1, 6):
            ws.row_dimensions[r].height = 19
        ws.merge_cells("C1:E2")
        put("C1", "QUOTATION", bold=True, size=24, color=NAVY, align="right")
        for r, text in ((3, "deepsetuai.in"), (4, "hr@deepsetuai.in  |  info@deepsetuai.in"),
                        (5, "+91 91319 72687  |  +91 92143 87581")):
            ws.merge_cells(f"C{r}:E{r}")
            put(f"C{r}", text, color="51607F", align="right")
        for col in "ABCDE":
            ws[f"{col}6"].border = Border(bottom=Side(style="thick", color=GOLD))

        put("A8", "Quotation for", bold=True, color=NAVY)
        entry("A9", "College name", merge="A9:B9")
        entry("A10", "Address, city", merge="A10:B10")
        entry("A11", "Kind attention: Principal / Training and Placement Officer", merge="A11:B11")
        for r, label in ((8, "Quotation no."), (9, "Date"), (10, "Valid for (days)"), (11, "Valid until")):
            put(f"D{r}", label, bold=True, color=NAVY)
        entry("E8", "DSAT/2026/001")
        entry("E9", None, fmt="dd-mmm-yyyy")
        entry("E10", 30)
        put("E11", '=IF(E9="","",E9+E10)', fmt="dd-mmm-yyyy")
        ws.row_dimensions[11].height = 30

        put("A13", "Programme: Industry-oriented technical training and placement, on campus", bold=True, color=NAVY)
        put("A14", "For 2nd, 3rd and 4th year students", color="51607F")

        for col, text in zip("ABCDE", ("Description", "Students", "Months", "Rate", "Amount")):
            put(f"{col}16", text, bold=True, color="FFFFFF", fill=NAVY, align="left" if col == "A" else "right")
        ws.row_dimensions[16].height = 22

        put("A17", "Technical training (per student per month)", wrap=True)
        entry("B17", 0, fmt="#,##0", align="right")
        entry("C17", 3, align="right")
        entry("D17", 1500, fmt=MONEY, align="right")
        put("E17", "=B17*C17*D17", fmt=MONEY, align="right")
        put("A18", "Placement training (per student, once)", wrap=True)
        entry("B18", 0, fmt="#,##0", align="right")
        put("C18", "-", align="right")
        entry("D18", 2000, fmt=MONEY, align="right")
        put("E18", "=B18*D18", fmt=MONEY, align="right")
        put("A19", "Additional online soft skills training")
        put("B19", "=MAX(B17,B18)", fmt="#,##0", align="right")
        put("C19", "-", align="right")
        put("D19", "Free", align="right")
        put("E19", 0, fmt=MONEY, align="right")
        for r in (17, 18, 19):
            ws.row_dimensions[r].height = 24
            for col in "ABCDE":
                ws[f"{col}{r}"].border = Border(bottom=LINE)

        for r, label in ((21, "Subtotal"), (22, "Discount"), (23, "Amount after discount"), (24, "GST %"),
                         (25, "GST amount"), (26, "Total payable")):
            put(f"C{r}", label, bold=r == 26, color=NAVY, size=12 if r == 26 else 10)
        put("E21", "=SUM(E17:E19)", fmt=MONEY, align="right")
        entry("E22", 0, fmt=MONEY, align="right")
        put("E23", "=MAX(E21-E22,0)", fmt=MONEY, align="right")
        entry("E24", 0, fmt="0", align="right")
        put("E25", "=ROUND(E23*E24/100,0)", fmt=MONEY, align="right")
        put("E26", "=E23+E25", bold=True, size=13, fill=GOLD, color=NAVY, fmt=MONEY, align="right")
        put("D26", None, fill=GOLD)
        put("C26", "Total payable", bold=True, size=12, color=NAVY, fill=GOLD)
        ws.row_dimensions[26].height = 26

        put("A28", "Terms", bold=True, color=NAVY)
        put("A29", "Payment terms")
        entry("B29", "To be agreed", merge="B29:E29")
        put("A30", "GSTIN (if registered)")
        entry("B30", None, merge="B30:E30")
        terms = [
            "Training duration: 3 months, on campus. Dates and batch size are agreed before training starts.",
            "Students receive a training completion certificate and a soft skills training certificate.",
            "Includes practical assignments, pre and post training assessment, placement assistance and interview preparation. Placement is not guaranteed.",
            "The college provides classrooms or labs, internet, power and a coordinator.",
            "Fees are negotiable before acceptance. This quotation is valid until the date shown above.",
        ]
        for i, text in enumerate(terms):
            r = 31 + i
            ws.merge_cells(f"A{r}:E{r}")
            put(f"A{r}", f"{i + 1}. {text}", wrap=True)
            ws.row_dimensions[r].height = 28

        for r, left, right in ((37, "For DeepSetu AI Technologies", "Accepted for the college"),
                               (41, "Authorised signature and date", "Signature, seal and date")):
            put(f"A{r}", left, bold=r == 37, color=NAVY)
            ws.merge_cells(f"C{r}:E{r}")
            put(f"C{r}", right, bold=r == 37, color=NAVY)
        for col in "ACDE":
            ws[f"{col}40"].border = Border(bottom=Side(style="thin", color="51607F"))

        numbers = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", allow_blank=True,
                                 showErrorMessage=True, error="Enter a number, 0 or more.")
        ws.add_data_validation(numbers)
        for cell in ("B17", "C17", "D17", "B18", "D18", "E10", "E22", "E24"):
            numbers.add(cell)

        ws.print_area = "A1:E41"
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.page_setup.fitToWidth = ws.page_setup.fitToHeight = 1
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.print_options.horizontalCentered = True
        ws.page_margins.left = ws.page_margins.right = 0.5
        ws.page_margins.top = ws.page_margins.bottom = 0.6
        wb.save(OUT)
    print(OUT.name, "written")


if __name__ == "__main__":
    main()
