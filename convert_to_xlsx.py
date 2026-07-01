import csv
from openpyxl import Workbook

csv_file = r"c:\Users\jagad\Downloads\[PUB] India_runs_data_and_ai_challenge (1)\submission.csv"
xlsx_file = r"c:\Users\jagad\Downloads\[PUB] India_runs_data_and_ai_challenge (1)\submission.xlsx"

wb = Workbook()
ws = wb.active
ws.title = "Submission"

# Read CSV and write to active sheet
with open(csv_file, 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    for row in reader:
        # Convert numeric fields where applicable
        formatted_row = []
        for val in row:
            try:
                # Try to convert to float or int
                if '.' in val:
                    formatted_row.append(float(val))
                else:
                    formatted_row.append(int(val))
            except ValueError:
                formatted_row.append(val)
        ws.append(formatted_row)

# Save Workbook
wb.save(xlsx_file)
print(f"Successfully converted {csv_file} to {xlsx_file}")
