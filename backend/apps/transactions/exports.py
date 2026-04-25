"""
Transaction Export Service
Generates CSV, PDF, and Excel exports of user transactions.
"""
import csv
import io
from datetime import date
from decimal import Decimal

from django.http import HttpResponse
from apps.transactions.models import Transaction


def export_csv(user, month=None, year=None):
    """Generate CSV export of transactions."""
    qs = _get_queryset(user, month, year)

    response = HttpResponse(content_type='text/csv')
    filename = _get_filename('transactions', month, year, 'csv')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    writer = csv.writer(response)
    writer.writerow(['Date', 'Description', 'Amount', 'Category', 'AI Category',
                      'Confidence', 'Is Anomaly', 'Notes', 'Source'])

    for tx in qs:
        writer.writerow([
            tx.date.isoformat(),
            tx.description,
            float(tx.amount),
            tx.category.name if tx.category else '',
            tx.ai_category,
            f'{tx.confidence_score:.0%}',
            'Yes' if tx.is_anomaly else 'No',
            tx.notes,
            tx.source,
        ])

    return response


def export_xlsx(user, month=None, year=None):
    """Generate Excel export of transactions."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

    qs = _get_queryset(user, month, year)
    wb = Workbook()
    ws = wb.active
    ws.title = 'Transactions'

    # Styles
    header_font = Font(bold=True, color='FFFFFF', size=11)
    header_fill = PatternFill('solid', fgColor='4338CA')
    header_alignment = Alignment(horizontal='center', vertical='center')
    thin_border = Border(
        bottom=Side(style='thin', color='E0E0E0'),
    )

    headers = ['Date', 'Description', 'Amount', 'Category', 'AI Category',
               'Confidence', 'Anomaly', 'Notes', 'Source']

    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment

    for row_idx, tx in enumerate(qs, 2):
        ws.cell(row=row_idx, column=1, value=tx.date.isoformat())
        ws.cell(row=row_idx, column=2, value=tx.description)
        ws.cell(row=row_idx, column=3, value=float(tx.amount))
        ws.cell(row=row_idx, column=4, value=tx.category.name if tx.category else '')
        ws.cell(row=row_idx, column=5, value=tx.ai_category)
        ws.cell(row=row_idx, column=6, value=f'{tx.confidence_score:.0%}')
        ws.cell(row=row_idx, column=7, value='Yes' if tx.is_anomaly else 'No')
        ws.cell(row=row_idx, column=8, value=tx.notes)
        ws.cell(row=row_idx, column=9, value=tx.source)

        for col in range(1, 10):
            ws.cell(row=row_idx, column=col).border = thin_border

    # Auto-width
    for col in range(1, 10):
        max_len = max(len(str(ws.cell(row=r, column=col).value or '')) for r in range(1, ws.max_row + 1))
        ws.column_dimensions[chr(64 + col)].width = min(40, max(12, max_len + 2))

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)

    filename = _get_filename('transactions', month, year, 'xlsx')
    response = HttpResponse(
        output.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


def export_pdf(user, month=None, year=None):
    """Generate PDF export of transactions."""
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer

    qs = _get_queryset(user, month, year)

    output = io.BytesIO()
    doc = SimpleDocTemplate(output, pagesize=landscape(A4), topMargin=30, bottomMargin=30)

    styles = getSampleStyleSheet()
    elements = []

    # Title
    title = f'Transaction Report'
    if month and year:
        title += f' — {month}/{year}'
    elements.append(Paragraph(title, styles['Title']))
    elements.append(Spacer(1, 12))

    # Table data
    table_data = [['Date', 'Description', 'Amount', 'Category', 'Anomaly']]
    for tx in qs:
        table_data.append([
            tx.date.isoformat(),
            tx.description[:40],
            f'${float(tx.amount):.2f}',
            (tx.category.name if tx.category else tx.ai_category)[:20],
            'Yes' if tx.is_anomaly else '',
        ])

    if len(table_data) > 1:
        table = Table(table_data, colWidths=[80, 200, 70, 120, 50])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4338CA')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F5FF')]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E0E0E0')),
            ('ALIGN', (2, 0), (2, -1), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        elements.append(table)
    else:
        elements.append(Paragraph('No transactions found.', styles['Normal']))

    doc.build(elements)
    output.seek(0)

    filename = _get_filename('transactions', month, year, 'pdf')
    response = HttpResponse(output.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


def _get_queryset(user, month=None, year=None):
    qs = Transaction.objects.filter(user=user, amount__gt=0).select_related('category').order_by('-date')
    if month and year:
        qs = qs.filter(date__month=month, date__year=year)
    return qs


def _get_filename(prefix, month, year, ext):
    if month and year:
        return f'{prefix}_{year}_{month:02d}.{ext}'
    return f'{prefix}_{date.today().isoformat()}.{ext}'
