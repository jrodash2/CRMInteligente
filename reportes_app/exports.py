from io import BytesIO
from xml.sax.saxutils import escape
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter

def excel(datos,inicio,fin):
    wb=Workbook()
    ws=wb.active
    ws.title='Resumen'
    def fila(sheet,label,value):
        # Fuerza texto literal, incluso si el nombre comienza por "=".
        c=sheet.cell(sheet.max_row+1,1,str(label))
        c.data_type='s'
        sheet.cell(c.row,2,value)
    def preparar(sheet,titulo,rows):
        sheet.append([titulo,None])
        sheet.merge_cells('A1:B1')
        sheet.append(['Indicador','Cantidad'])
        for label,value in rows:
            fila(sheet,label,value)
        for c in sheet[1]+sheet[2]:
            c.fill=PatternFill('solid',fgColor='193B59')
            c.font=Font(bold=True,color='FFFFFF')
        sheet.column_dimensions['A'].width=55
        sheet.column_dimensions['B'].width=18
        sheet.freeze_panes='A3'
        sheet.auto_filter.ref=f'A2:B{sheet.max_row}'
    preparar(ws,f'TDG | {inicio:%d/%m/%Y} - {fin:%d/%m/%Y}',datos['indicadores'])
    for i,(titulo,rows) in enumerate(datos['secciones'],1):
        preparar(wb.create_sheet(f'Detalle {i}'),titulo,rows)
    b=BytesIO()
    wb.save(b)
    return b.getvalue()

def pdf(datos,inicio,fin):
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle
    b=BytesIO()
    styles=getSampleStyleSheet()
    normal=styles['BodyText']
    heading=styles['Heading2']
    story=[Paragraph('Tecnologías de Guatemala',styles['Title']),Paragraph('CRM Inteligente | Informe ejecutivo',heading),Paragraph(f'Período: {inicio:%d/%m/%Y} al {fin:%d/%m/%Y}',normal),Paragraph('Los estados corresponden al momento de consulta; no representan transiciones históricas. Seguimientos vencidos: indicador global actual.',normal),Spacer(1,12)]
    def tabla(titulo,rows):
        story.append(Paragraph(escape(titulo),heading))
        data=[['Indicador','Cantidad']]+[[Paragraph(escape(str(k)),normal),str(v)] for k,v in rows]
        if not rows:
            data.append(['Sin registros','0'])
        t=Table(data,colWidths=[365,105],repeatRows=1)
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#193B59')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('VALIGN',(0,0),(-1,-1),'TOP'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F1F5F9')]),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
        story.extend([t,Spacer(1,12)])
    tabla('Indicadores',datos['indicadores'])
    for titulo,rows in datos['secciones']:
        tabla(titulo,rows)
    def pie(canvas,doc):
        canvas.setFont('Helvetica',9)
        canvas.drawString(54,30,'CRM Inteligente | Uso interno')
        canvas.drawRightString(A4[0]-54,30,f'Página {doc.page}')
    SimpleDocTemplate(b,pagesize=A4,leftMargin=54,rightMargin=54,topMargin=42,bottomMargin=48).build(story,onFirstPage=pie,onLaterPages=pie)
    return b.getvalue()
