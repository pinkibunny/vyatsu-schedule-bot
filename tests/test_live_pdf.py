from datetime import date
import json
from pathlib import Path
from unittest.mock import MagicMock, patch

from vyatsu_schedule import PeriodLink, parse_pdf


def test_current_pdf_layout() -> None:
    period = PeriodLink(
        "https://old.vyatsu.ru/reports/schedule/Group/26729_1_01092026_13092026.pdf",
        "26729",
        1,
        date(2026, 9, 1),
        date(2026, 9, 13),
    )
    tables = json.loads(Path(__file__).with_name("september_tables.json").read_text(encoding="utf-8"))
    assert tables[0][0][0] == "День"
    tables[0].insert(0, ["УТВЕРЖДАЮ\nРАСПИСАНИЕ", None, None])
    pages = []
    for table in tables:
        page = MagicMock()
        page.extract_table.return_value = table
        pages.append(page)
    with patch("vyatsu_schedule.parser.pdfplumber.open") as opened:
        opened.return_value.__enter__.return_value.pages = pages
        days = parse_pdf(b"fixture", period=period)
    assert len(days) == 14
    assert days[1]["date"] == "2026-09-01"
    assert [lesson["subject"] for lesson in days[1]["lessons"]] == [
        "Специальные главы биохимии",
        "Специальные главы биохимии",
    ]
    thursday = days[3]["lessons"]
    assert any(lesson["subgroup"] == 1 for lesson in thursday)
    assert any(lesson["subgroup"] == 2 for lesson in thursday)
