
"""Excel-Übersichten für einzelne Prüfungshalbtage."""

from collections import defaultdict
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter


def ergaenze_halbtage(wb, plan):
    halbtage = defaultdict(list)

    for slot in plan:
        halbtage[slot.session].append(slot)

    sortiert = sorted(
        halbtage.items(),
        key=lambda x: (x[0].start, x[0].group, x[0].room)
    )

    for nr, (session, termine) in enumerate(sortiert, 1):
        termine.sort(key=lambda x: x.start)
        ws = wb.create_sheet(f'HT_{nr:02d}')

        ws.append([f'Prüfungseinteilung {session.group}'])
        ws.merge_cells('A1:I1')
        ws['A1'].font = Font(bold=True, size=16)

        ws.append(['Datum', session.start.date()])
        ws['B2'].number_format = 'dd.mm.yyyy'

        ws.append(['Prüfungsraum', session.room])
        ws.append(['Vorbereitungsraum', session.prep_room])
        ws.append(['Vorsitz', session.chair])
        ws.append(['Jahrgangsvorstand', session.supervisor])

        ws.append(['Erste Vorbereitung',
                   min(t.prep for t in termine).time()])
        ws.append(['Erste Prüfung', termine[0].start.time()])

        ws['B7'].number_format = 'hh:mm'
        ws['B8'].number_format = 'hh:mm'

        ws.append([])

        ws.append([
            'Nr.', 'Kandidat', 'Gegenstand',
            'Vorbereitung', 'Beginn', 'Ende',
            'Dauer [min]', 'Prüfer', 'Beisitzer'
        ])

        for i, t in enumerate(termine, 1):
            ws.append([
                i,
                t.exam.candidate_name or t.exam.candidate,
                t.exam.subject,
                t.prep.time(),
                t.start.time(),
                t.end.time(),
                t.exam.duration,
                t.exam.examiner_name or t.exam.examiner,
                t.exam.assessor_name or t.exam.assessor
            ])

            for col in ('D', 'E', 'F'):
                ws[f'{col}{ws.max_row}'].number_format = 'hh:mm'

        for row in ws.iter_rows():
            for cell in row:
                if cell.data_type == 'f':
                    cell.data_type = 's'

        for cell in ws[10]:
            cell.font = Font(bold=True, color='FFFFFF')
            cell.fill = PatternFill('solid', fgColor='183C56')
            cell.alignment = Alignment(wrap_text=True)

        for zeile in range(11, ws.max_row + 1):
            ws[f'C{zeile}'].alignment = Alignment(wrap_text=True)
            ws.row_dimensions[zeile].height = 32

        breiten = [24, 23, 36, 16, 13, 13, 14, 18, 18]

        for i, width in enumerate(breiten, 1):
            ws.column_dimensions[get_column_letter(i)].width = width

        ws.freeze_panes = 'A11'
        ws.auto_filter.ref = f'A10:I{ws.max_row}'

        ws.page_setup.orientation = 'landscape'
        ws.page_setup.paperSize = ws.PAPERSIZE_A4
        ws.sheet_properties.pageSetUpPr.fitToPage = True
        ws.page_setup.fitToWidth = 1
        ws.page_setup.fitToHeight = 0
        ws.print_title_rows = '1:10'
