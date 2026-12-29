"""
Đọc file báo cáo ICE "COFFEE "C" CERTIFIED WAREHOUSE STOCK REPORT" (.xls / .xlsx)
và trích xuất các giá trị tổng cho model IceKCStockData.

Kết quả trả về dạng:
    {
        'date': datetime.date,
        'bags': float,        # TOTAL BAGS CERTIFIED       -> Total in Bags
        'transition': float,  # TRANSITION BAGS CERTIFIED  -> Total in Bags
        'passed': float,      # BAGS PASSED GRADING        -> Total in Bags
        'failed': float,      # BAGS FAILED GRADING        -> Total in Bags
        'pending': float,     # Pending Grading Report     -> Total in Bags
    }
"""
import os
import re
from datetime import datetime

# Tiêu đề section (viết hoa) -> tên field trong model
SECTION_FIELDS = {
    'TOTAL BAGS CERTIFIED': 'bags',
    'TRANSITION BAGS CERTIFIED': 'transition',
    'BAGS PASSED GRADING': 'passed',
    'BAGS FAILED GRADING': 'failed',
    'PENDING GRADING REPORT': 'pending',
}

TOTAL_ROW_LABEL = 'TOTAL IN BAGS'
DATE_PATTERN = re.compile(r'As\s+of:?\s*([A-Za-z]{3,9})\.?\s+(\d{1,2}),?\s+(\d{4})', re.IGNORECASE)


def _read_rows(file_path):
    """Trả về danh sách các dòng (list các giá trị cell) của sheet đầu tiên."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext == '.xls':
        import xlrd
        book = xlrd.open_workbook(file_path)
        sheet = book.sheet_by_index(0)
        return [sheet.row_values(r) for r in range(sheet.nrows)]
    if ext == '.xlsx':
        import openpyxl
        wb = openpyxl.load_workbook(file_path, read_only=True, data_only=True)
        try:
            ws = wb.worksheets[0]
            return [['' if v is None else v for v in row] for row in ws.iter_rows(values_only=True)]
        finally:
            wb.close()
    raise ValueError(f"Định dạng file không hỗ trợ: {ext}")


def _cell_text(value):
    return str(value).strip() if value is not None else ''


def _to_number(value):
    if value is None or value == '':
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(str(value).replace(',', '').strip())
    except ValueError:
        return None


def _parse_date(text):
    match = DATE_PATTERN.search(text)
    if not match:
        return None
    month, day, year = match.groups()
    try:
        # month[:3] để hỗ trợ cả "Dec" và "December"
        return datetime.strptime(f"{month[:3].title()} {day} {year}", '%b %d %Y').date()
    except ValueError:
        return None


def parse_kc_stock_file(file_path):
    rows = _read_rows(file_path)

    result = {'date': None}
    found_sections = set()
    current_field = None

    for row in rows:
        if not row:
            continue
        first = _cell_text(row[0])
        if not first:
            continue
        upper = first.upper()

        # Ngày báo cáo: "As of: Dec 9, 2026  1:22:28PM" -> chỉ lấy ngày
        if result['date'] is None and upper.startswith('AS OF'):
            result['date'] = _parse_date(first)
            continue

        # Bắt đầu section mới cần lấy dữ liệu
        if upper in SECTION_FIELDS:
            current_field = SECTION_FIELDS[upper]
            found_sections.add(current_field)
            continue

        # Dòng tổng của section hiện tại -> lấy giá trị số cuối cùng (cột Total)
        if upper == TOTAL_ROW_LABEL:
            if current_field and current_field not in result:
                numbers = [n for n in (_to_number(v) for v in row[1:]) if n is not None]
                if numbers:
                    result[current_field] = numbers[-1]
            current_field = None
            continue

        # Một tiêu đề khác (vd: "Flagged for Rebagging") -> kết thúc section hiện tại
        other_cells = [v for v in row[1:] if _cell_text(v)]
        if not other_cells and current_field and _to_number(first) is None:
            current_field = None

    if result['date'] is None:
        raise ValueError("Không tìm thấy ngày (As of: ...) trong file")
    if 'bags' not in result:
        raise ValueError("Không tìm thấy Total in Bags của TOTAL BAGS CERTIFIED")

    # Section có tiêu đề nhưng không có dòng tổng (không có dữ liệu trong ngày) -> 0
    for field in SECTION_FIELDS.values():
        if field not in result:
            result[field] = 0.0 if field in found_sections else None

    return result
