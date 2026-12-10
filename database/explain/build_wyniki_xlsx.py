"""Buduje skoroszyt z dotychczasowymi czasami R1-R6."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import FormulaRule
from pathlib import Path

OUT = Path(__file__).with_name("wyniki_pomiary.xlsx")

# Czas w milisekundach. None = brak pomiaru. status osobno.
# zrodlo: pliki database/explain/*

QUERIES = [
    ("R1", "Produkty bez stanu dla zamowienia (order_id=1; 100k: to samo)"),
    ("R2", "Aktywne produkty Samsung w magazynie Krakow"),
    ("R3", "Koszyk zamowienia 1"),
    ("R4", "Dostepnosc produktu (1 mln: product_id=1; 100k: product_id=5)"),
    ("R5", "Liczba unikalnych emaili klientow platnosci BLIK"),
    ("R6", "Historia zamowien klienta 1"),
]

# (silnik, zbior, indeksy, query, ms, status, wiersze, zrodlo)
# status: sukces | przerwane | timeout | brak
ROWS = [
    # Postgres 1M
    ("PostgreSQL", "1_000_000", "bez indeksow pomocniczych", "R1", 104.141, "sukces", 0, "postgres_no_indexes.txt"),
    ("PostgreSQL", "1_000_000", "bez indeksow pomocniczych", "R2", 384.799, "sukces", 8334, "postgres_no_indexes.txt"),
    ("PostgreSQL", "1_000_000", "bez indeksow pomocniczych", "R3", 0.073, "sukces", 2, "postgres_no_indexes.txt"),
    ("PostgreSQL", "1_000_000", "bez indeksow pomocniczych", "R4", 20.633, "sukces", 1, "postgres_no_indexes.txt"),
    ("PostgreSQL", "1_000_000", "bez indeksow pomocniczych", "R5", 4538.971, "sukces", None, "postgres_no_indexes.txt"),
    ("PostgreSQL", "1_000_000", "bez indeksow pomocniczych", "R6", 401.546, "sukces", 4, "postgres_no_indexes.txt"),
    ("PostgreSQL", "1_000_000", "z indeksami", "R1", 0.367, "sukces", 0, "postgres_with_indexes.txt"),
    ("PostgreSQL", "1_000_000", "z indeksami", "R2", 87.537, "sukces", 8334, "postgres_with_indexes.txt"),
    ("PostgreSQL", "1_000_000", "z indeksami", "R3", 0.073, "sukces", 2, "postgres_with_indexes.txt"),
    ("PostgreSQL", "1_000_000", "z indeksami", "R4", 0.085, "sukces", 1, "postgres_with_indexes.txt"),
    ("PostgreSQL", "1_000_000", "z indeksami", "R5", 1598.649, "sukces", None, "postgres_with_indexes.txt"),
    ("PostgreSQL", "1_000_000", "z indeksami", "R6", 0.437, "sukces", 4, "postgres_with_indexes.txt"),
    # Postgres 100k
    ("PostgreSQL", "100_000", "bez indeksow pomocniczych", "R1", 22.044, "sukces", 0, "postgres_100k_no_indexes.txt"),
    ("PostgreSQL", "100_000", "bez indeksow pomocniczych", "R2", 120.974, "sukces", 2997, "postgres_100k_no_indexes.txt"),
    ("PostgreSQL", "100_000", "bez indeksow pomocniczych", "R3", 0.106, "sukces", 2, "postgres_100k_no_indexes.txt"),
    ("PostgreSQL", "100_000", "bez indeksow pomocniczych", "R4", 106.447, "sukces", 1, "postgres_100k_no_indexes.txt"),
    ("PostgreSQL", "100_000", "bez indeksow pomocniczych", "R5", 1105.713, "sukces", 20000, "postgres_100k_no_indexes.txt"),
    ("PostgreSQL", "100_000", "bez indeksow pomocniczych", "R6", 54.318, "sukces", 4, "postgres_100k_no_indexes.txt"),
    ("PostgreSQL", "100_000", "z indeksami", "R1", 0.381, "sukces", 0, "postgres_100k_with_indexes.txt"),
    ("PostgreSQL", "100_000", "z indeksami", "R2", 56.923, "sukces", 2997, "postgres_100k_with_indexes.txt"),
    ("PostgreSQL", "100_000", "z indeksami", "R3", 0.078, "sukces", 2, "postgres_100k_with_indexes.txt"),
    ("PostgreSQL", "100_000", "z indeksami", "R4", 0.149, "sukces", 1, "postgres_100k_with_indexes.txt"),
    ("PostgreSQL", "100_000", "z indeksami", "R5", 743.645, "sukces", 20000, "postgres_100k_with_indexes.txt"),
    ("PostgreSQL", "100_000", "z indeksami", "R6", 11.686, "sukces", 4, "postgres_100k_with_indexes.txt"),
    # MySQL 1M — root actual time z EXPLAIN ANALYZE
    ("MySQL", "1_000_000", "bez indeksow pomocniczych", "R1", 240.0, "sukces", 0, "mysql_no_indexes.txt"),
    ("MySQL", "1_000_000", "bez indeksow pomocniczych", "R2", 290.0, "sukces", 8334, "mysql_no_indexes.txt"),
    ("MySQL", "1_000_000", "bez indeksow pomocniczych", "R3", 0.023, "sukces", 2, "mysql_no_indexes.txt"),
    ("MySQL", "1_000_000", "bez indeksow pomocniczych", "R4", 94.2, "sukces", 1, "mysql_no_indexes.txt"),
    ("MySQL", "1_000_000", "bez indeksow pomocniczych", "R5", 4158.0, "sukces", 200000, "mysql_no_indexes.txt"),
    ("MySQL", "1_000_000", "bez indeksow pomocniczych", "R6", 2077.0, "sukces", 4, "mysql_no_indexes.txt"),
    ("MySQL", "1_000_000", "z indeksami", "R1", 0.062, "sukces", 0, "mysql_with_indexes.txt"),
    ("MySQL", "1_000_000", "z indeksami", "R2", 98.3, "sukces", 8334, "mysql_with_indexes.txt"),
    ("MySQL", "1_000_000", "z indeksami", "R3", 0.025, "sukces", 2, "mysql_with_indexes.txt"),
    ("MySQL", "1_000_000", "z indeksami", "R4", 0.008, "sukces", 1, "mysql_with_indexes.txt"),
    ("MySQL", "1_000_000", "z indeksami", "R5", 2976.0, "sukces", 200000, "mysql_with_indexes.txt"),
    ("MySQL", "1_000_000", "z indeksami", "R6", 0.176, "sukces", 4, "mysql_with_indexes.txt"),
    # Mongo 1M
    ("MongoDB", "1_000_000", "bez indeksow pomocniczych", "R1", 3131.0, "sukces", 2, "mongo_no_indexes.txt"),
    ("MongoDB", "1_000_000", "bez indeksow pomocniczych", "R2", 227072.0, "przerwane (killOp po 227 s)", None, "mongo_no_indexes.txt"),
    ("MongoDB", "1_000_000", "bez indeksow pomocniczych", "R3", 2612.0, "sukces", 2, "mongo_no_indexes.txt"),
    ("MongoDB", "1_000_000", "bez indeksow pomocniczych", "R4", 517.0, "sukces", 1, "mongo_no_indexes.txt"),
    ("MongoDB", "1_000_000", "bez indeksow pomocniczych", "R5", 20848.0, "przerwane (killOp po 21 s)", None, "mongo_no_indexes.txt"),
    ("MongoDB", "1_000_000", "bez indeksow pomocniczych", "R6", 10451.0, "sukces", 2, "mongo_no_indexes.txt"),
    ("MongoDB", "1_000_000", "z indeksami", "R1", 8.0, "sukces", 2, "mongo_with_indexes.txt"),
    ("MongoDB", "1_000_000", "z indeksami", "R2", 48919.0, "sukces (COLLSCAN etapu startowego)", None, "mongo_with_indexes.txt"),
    ("MongoDB", "1_000_000", "z indeksami", "R3", 0.0, "sukces (<1 ms)", 2, "mongo_with_indexes.txt"),
    ("MongoDB", "1_000_000", "z indeksami", "R4", 0.0, "sukces (<1 ms)", 1, "mongo_with_indexes.txt"),
    ("MongoDB", "1_000_000", "z indeksami", "R5", 253894.0, "sukces (COLLSCAN etapu startowego)", None, "mongo_with_indexes.txt"),
    ("MongoDB", "1_000_000", "z indeksami", "R6", 7.0, "sukces", 2, "mongo_with_indexes.txt"),
    # Couchbase 1M
    ("Couchbase", "1_000_000", "bez indeksow pomocniczych", "R1", 31941.402, "przerwane (N1QL 5420 nested-loop)", 0, "couchbase_no_indexes.txt"),
    ("Couchbase", "1_000_000", "bez indeksow pomocniczych", "R2", 100.820, "przerwane (N1QL 5420 nested-loop)", 0, "couchbase_no_indexes.txt"),
    ("Couchbase", "1_000_000", "bez indeksow pomocniczych", "R3", 74032.800, "przerwane (N1QL 5420 nested-loop)", 0, "couchbase_no_indexes.txt"),
    ("Couchbase", "1_000_000", "bez indeksow pomocniczych", "R4", 754.993, "przerwane (N1QL 5420 nested-loop)", 0, "couchbase_no_indexes.txt"),
    ("Couchbase", "1_000_000", "bez indeksow pomocniczych", "R5", 289.693, "przerwane (N1QL 5420 nested-loop)", 0, "couchbase_no_indexes.txt"),
    ("Couchbase", "1_000_000", "bez indeksow pomocniczych", "R6", 351.267, "przerwane (N1QL 5420 nested-loop)", 0, "couchbase_no_indexes.txt"),
    ("Couchbase", "1_000_000", "z indeksami", "R1", 386.185, "sukces", 0, "couchbase_with_indexes.txt"),
    ("Couchbase", "1_000_000", "z indeksami", "R2", 457415.201, "sukces", 8334, "couchbase_with_indexes.txt"),
    ("Couchbase", "1_000_000", "z indeksami", "R3", 17.425, "sukces", 2, "couchbase_with_indexes.txt"),
    ("Couchbase", "1_000_000", "z indeksami", "R4", 48.501, "sukces", 1, "couchbase_with_indexes.txt"),
    ("Couchbase", "1_000_000", "z indeksami", "R5", 600000.002, "timeout 10 min", 0, "couchbase_with_indexes.txt"),
    ("Couchbase", "1_000_000", "z indeksami", "R6", 193.540, "sukces", 4, "couchbase_with_indexes.txt"),
    # Couchbase 100k
    ("Couchbase", "100_000", "bez indeksow pomocniczych", "R1", 4314.271, "przerwane (N1QL 5420 nested-loop)", 0, "couchbase_100k_no_indexes.txt"),
    ("Couchbase", "100_000", "bez indeksow pomocniczych", "R2", 91.061, "przerwane (N1QL 5420 nested-loop)", 0, "couchbase_100k_no_indexes.txt"),
    ("Couchbase", "100_000", "bez indeksow pomocniczych", "R3", 4720.902, "przerwane (N1QL 5420 nested-loop)", 0, "couchbase_100k_no_indexes.txt"),
    ("Couchbase", "100_000", "bez indeksow pomocniczych", "R4", 3059.375, "przerwane (N1QL 5420 nested-loop)", 0, "couchbase_100k_no_indexes.txt"),
    ("Couchbase", "100_000", "bez indeksow pomocniczych", "R5", 57.725, "przerwane (N1QL 5420 nested-loop)", 0, "couchbase_100k_no_indexes.txt"),
    ("Couchbase", "100_000", "bez indeksow pomocniczych", "R6", 66.257, "przerwane (N1QL 5420 nested-loop)", 0, "couchbase_100k_no_indexes.txt"),
    ("Couchbase", "100_000", "z indeksami", "R1", 16.919, "sukces", 0, "couchbase_100k_with_indexes.txt"),
    ("Couchbase", "100_000", "z indeksami", "R2", 151928.251, "sukces", 2997, "couchbase_100k_with_indexes.txt"),
    ("Couchbase", "100_000", "z indeksami", "R3", 8.063, "sukces", 2, "couchbase_100k_with_indexes.txt"),
    ("Couchbase", "100_000", "z indeksami", "R4", 6.069, "sukces", 1, "couchbase_100k_with_indexes.txt"),
    ("Couchbase", "100_000", "z indeksami", "R5", 600052.966, "timeout 10 min", 0, "couchbase_100k_with_indexes.txt"),
    ("Couchbase", "100_000", "z indeksami", "R6", 26.239, "sukces", 4, "couchbase_100k_with_indexes.txt"),
]

HEADER = Font(bold=True, color="FFFFFF")
HEADER_FILL = PatternFill("solid", fgColor="1F4E79")
FILL_OK = PatternFill("solid", fgColor="C6EFCE")
FILL_BAD = PatternFill("solid", fgColor="FFC7CE")
FILL_MISS = PatternFill("solid", fgColor="D9D9D9")
FILL_ALT = PatternFill("solid", fgColor="D6EAF8")
THIN = Border(
    left=Side(style="thin", color="B0B0B0"),
    right=Side(style="thin", color="B0B0B0"),
    top=Side(style="thin", color="B0B0B0"),
    bottom=Side(style="thin", color="B0B0B0"),
)
WRAP = Alignment(wrap_text=True, vertical="center")
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)


def style_header(ws, ncols):
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:{get_column_letter(ncols)}1"
    for col in range(1, ncols + 1):
        cell = ws.cell(1, col)
        cell.font = HEADER
        cell.fill = HEADER_FILL
        cell.alignment = CENTER
        cell.border = THIN


def autosize(ws, min_w=10, max_w=42):
    for col in ws.columns:
        letter = get_column_letter(col[0].column)
        length = 0
        for cell in col:
            if cell.value is None:
                continue
            length = max(length, min(len(str(cell.value)), max_w))
        ws.column_dimensions[letter].width = max(min_w, length + 2)


def apply_status_fill(cell, status):
    if not status:
        cell.fill = FILL_MISS
        return
    if status.startswith("sukces"):
        cell.fill = FILL_OK
    elif status.startswith("brak"):
        cell.fill = FILL_MISS
    else:
        cell.fill = FILL_BAD


def lookup(engine, size, idx, q):
    for r in ROWS:
        if r[0] == engine and r[1] == size and r[2] == idx and r[3] == q:
            return r
    return None


def add_long_table(wb):
    ws = wb.create_sheet("Wszystkie_pomiary", 0)
    headers = [
        "Silnik",
        "Zbior",
        "Klienci",
        "Wariant indeksow",
        "Zapytanie",
        "Opis",
        "Czas_ms",
        "Czas_s",
        "Status",
        "Liczba_wierszy",
        "Plik_zrodlowy",
        "Metryka",
    ]
    metrics = {
        "PostgreSQL": "EXPLAIN ANALYZE Execution Time",
        "MySQL": "EXPLAIN ANALYZE actual time korzenia planu",
        "MongoDB": "explain executionStats.executionTimeMillis",
        "Couchbase": "N1QL metrics.executionTime",
    }
    qdesc = dict(QUERIES)
    size_clients = {"1_000_000": 1_000_000, "100_000": 100_000, "500_000": 500_000}
    ws.append(headers)
    for engine, size, idx, q, ms, status, rows, src in ROWS:
        ws.append(
            [
                engine,
                size,
                size_clients[size],
                idx,
                q,
                qdesc[q],
                round(ms, 3) if ms is not None else None,
                round(ms / 1000, 6) if ms is not None else None,
                status,
                rows,
                src,
                metrics[engine],
            ]
        )
    # puste pola: MySQL/Mongo 100k oraz caly 500k
    missing = []
    for engine in ("MySQL", "MongoDB"):
        for idx in ("bez indeksow pomocniczych", "z indeksami"):
            for q, desc in QUERIES:
                missing.append((engine, "100_000", idx, q))
    for engine in ("PostgreSQL", "MySQL", "MongoDB", "Couchbase"):
        for idx in ("bez indeksow pomocniczych", "z indeksami"):
            for q, desc in QUERIES:
                missing.append((engine, "500_000", idx, q))
    for engine, size, idx, q in missing:
        ws.append(
            [
                engine,
                size,
                size_clients[size],
                idx,
                q,
                qdesc[q],
                None,
                None,
                "brak pomiaru",
                None,
                "",
                metrics[engine],
            ]
        )
    style_header(ws, len(headers))
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=len(headers)):
        for c in row:
            c.border = THIN
            c.alignment = Alignment(vertical="center")
        row[6].number_format = "#,##0.000"
        row[7].number_format = "0.000000"
        apply_status_fill(row[8], row[8].value)
        if row[0].value in ("PostgreSQL", "Couchbase") and row[1].value == "100_000":
            row[0].fill = FILL_ALT
    autosize(ws)
    ws.column_dimensions["F"].width = 48
    ws.row_dimensions[1].height = 22
    return ws


def add_matrix(wb, title, size):
    ws = wb.create_sheet(title)
    engines = ["PostgreSQL", "MySQL", "MongoDB", "Couchbase"]
    variants = ["bez indeksow pomocniczych", "z indeksami"]
    headers = ["Zapytanie", "Opis"]
    for e in engines:
        for v in variants:
            headers.append(f"{e} | {v} [ms]")
            headers.append(f"{e} | {v} status")
    ws.append(headers)
    qdesc = dict(QUERIES)
    for q, desc in QUERIES:
        line = [q, desc]
        for e in engines:
            for v in variants:
                hit = lookup(e, size, v, q)
                if hit:
                    line.append(round(hit[4], 3))
                    line.append(hit[5])
                else:
                    line.append(None)
                    line.append("brak pomiaru")
        ws.append(line)
    style_header(ws, len(headers))
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=len(headers)):
        for c in row:
            c.border = THIN
            c.alignment = WRAP
        for col in range(3, len(headers) + 1, 2):
            row[col - 1].number_format = "#,##0.000"
            apply_status_fill(row[col], row[col].value)
    ws.column_dimensions["A"].width = 12
    ws.column_dimensions["B"].width = 46
    for i in range(3, len(headers) + 1):
        ws.column_dimensions[get_column_letter(i)].width = 18
    ws.row_dimensions[1].height = 36
    for r in range(2, 8):
        ws.row_dimensions[r].height = 32
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    return ws


def add_notes(wb):
    ws = wb.create_sheet("Uwagi")
    notes = [
        ["Pole", "Tresc"],
        ["Jednostka", "Wszystkie czasy w arkuszu sa w milisekundach (kolumna Czas_s to to samo / 1000)."],
        ["Powtorzenia", "Kazde zapytanie: 1 przebieg (nie 3 proby Gatling)."],
        ["PostgreSQL / MySQL", "Czas z EXPLAIN ANALYZE (Execution Time albo actual time korzenia planu)."],
        ["MongoDB", "Czas z executionStats.executionTimeMillis. 0 ms oznacza wynik ponizej 1 ms (zaokraglenie)."],
        ["Couchbase", "Czas z N1QL metrics.executionTime. Bez indeksow pomocniczych JOIN pada na bledzie 5420 (max 1000 dokumentow w nested-loop)."],
        ["Mongo R2/R5 bez indeksow", "Przerwane killOp; maxTimeMS nie zatrzymal explain. To nie sa czasy sukcesu."],
        ["Couchbase R5 z indeksami", "Limit 10 min; zapytanie nie zwrocilo liczby maili (1 mln i 100k)."],
        ["Zbior 100k, R4", "W katalogu 100_000 nie ma product_id=1; mierzono product_id=5."],
        ["Kontrola R2", "1 mln: 8334 wierszy (MySQL i Couchbase z indeksami, Postgres). 100k: 2997 wierszy (Postgres i Couchbase z indeksami)."],
        ["Braki", "MySQL 100k, MongoDB 100k, caly zestaw 500_000, macierz Gatling 24 scenariusze x 3 proby."],
        ["Dane w bazie", "Couchbase: scope shop = 1 mln, shop_100k = 100k. Postgres aktualnie trzyma 100k (1 mln skasowany TRUNCATE; wyniki 1 mln sa w plikach)."],
        ["Zrodla", "Pliki w database/explain/*.txt"],
    ]
    for line in notes:
        ws.append(line)
    style_header(ws, 2)
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, max_col=2):
        for c in row:
            c.border = THIN
            c.alignment = WRAP
    ws.column_dimensions["A"].width = 28
    ws.column_dimensions["B"].width = 110
    for r in range(2, ws.max_row + 1):
        ws.row_dimensions[r].height = 32


def add_chart_sheet(wb):
    """Arkusz liczbowy pod wykres: 1 mln, tylko sukcesy, logarytmicznie latwiej w Excelu recznie."""
    ws = wb.create_sheet("Wykres_1mln_z_indeksami")
    ws.append(["Zapytanie", "PostgreSQL", "MySQL", "MongoDB", "Couchbase"])
    for q, _ in QUERIES:
        line = [q]
        for e in ("PostgreSQL", "MySQL", "MongoDB", "Couchbase"):
            hit = lookup(e, "1_000_000", "z indeksami", q)
            if hit and hit[5].startswith("sukces"):
                line.append(round(hit[4], 3))
            else:
                line.append(None)
        ws.append(line)
    style_header(ws, 5)
    for row in ws.iter_rows(min_row=2, max_row=7, max_col=5):
        for c in row:
            c.border = THIN
        for c in row[1:]:
            c.number_format = "#,##0.000"
    chart = BarChart()
    chart.type = "col"
    chart.grouping = "clustered"
    chart.title = "1 mln klientow, z indeksami [ms] — tylko zakonczenie sukcesem (R5 Couchbase puste = timeout)"
    chart.y_axis.title = "ms"
    chart.x_axis.title = "Zapytanie"
    data = Reference(ws, min_col=2, min_row=1, max_col=5, max_row=7)
    cats = Reference(ws, min_col=1, min_row=2, max_row=7)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    chart.shape = 4
    chart.y_axis.scaling.logBase = 10
    chart.width = 18
    chart.height = 10
    ws.add_chart(chart, "A10")
    autosize(ws)


def main():
    wb = Workbook()
    default = wb.active
    wb.remove(default)
    add_long_table(wb)
    add_matrix(wb, "Tabela_1_000_000", "1_000_000")
    add_matrix(wb, "Tabela_100_000", "100_000")
    add_chart_sheet(wb)
    add_notes(wb)
    wb.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
