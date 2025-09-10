# services/impresion_service.py
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, FrameBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from io import BytesIO

def generar_pdf_acta(equipos_seleccionados, datos_generales):
    """Genera el PDF con el formato tipo acta de entrega.
    :param equipos_seleccionados: lista de diccionarios con keys: descripcion, cantidad, serial, placa
    :param datos_generales: diccionario con datos fijos/variables (cliente, fecha, consecutivo, etc)
    :return: bytes del PDF generado para enviar en response"""
    buffer = BytesIO()

    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=60, bottomMargin=40)
    styles = getSampleStyleSheet()
    elements = []

    # Estilos personalizados
    titulo_style = ParagraphStyle('Titulo', parent=styles['Title'], alignment=2)  # derecha
    normal_bold = ParagraphStyle('negrita', parent=styles['Normal'], fontName='Helvetica-Bold')

    # Título (Acta de entrega)
    elements.append(Paragraph("ACTA DE ENTREGA", titulo_style))
    elements.append(Spacer(1, 12))

    # Datos generales (cliente, fecha, consecutivo)
    for clave, valor in datos_generales.items():
        p = Paragraph(f"<b>{clave}:</b> {valor}", styles['Normal'])
        elements.append(p)
    elements.append(Spacer(1, 12))

    # Texto introductorio fijo (puedes cambiarlo a lo que necesites)
    intro_text = ("El CLUB CAMPESTRE GUAYMARAL identificado..., mediante este documento entrega las herramientas...")
    elements.append(Paragraph(intro_text, styles['Normal']))
    elements.append(Spacer(1, 24))

    # Tabla con equipos seleccionados
    data = [['DESCRIPCIÓN DEL ARTICULO', 'CANTIDAD', 'SERIAL', 'PLACA']]
    for equipo in equipos_seleccionados:
        fila = [
            equipo.get('descripcion', ''),
            str(equipo.get('cantidad', '')),
            equipo.get('serial', ''),
            equipo.get('placa', '')
        ]
        data.append(fila)

    tabla = Table(data, colWidths=[250, 60, 130, 80])
    tabla.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('TEXTCOLOR',(0,0),(-1,0),colors.whitesmoke),
        ('ALIGN',(0,0),(-1,-1),'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 8),
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
    ]))
    elements.append(tabla)

    elements.append(Spacer(1, 16))

    # Texto complementario y espacios para firmas (puedes detallarlos más)
    elements.append(Paragraph("Nombre y firma del receptor:", normal_bold))
    elements.append(Spacer(1, 48))
    elements.append(Paragraph("Cargo:", normal_bold))
    elements.append(Spacer(1, 48))
    elements.append(Paragraph("Firma del entregador:", normal_bold))
    elements.append(Spacer(1, 48))

    # Construir PDF y regresar bytes
    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf
