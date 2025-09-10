from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from io import BytesIO
from reportlab.lib.units import inch
import os


def generar_pdf_acta(equipos_seleccionados, datos_generales):
    """Genera el PDF con el formato tipo acta de entrega.
    :param equipos_seleccionados: lista de diccionarios con keys: descripcion, cantidad, serial, placa, foto_url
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

    data = [['DESCRIPCIÓN DEL ARTICULO', 'CANTIDAD', 'SERIAL', 'PLACA', 'FOTO']]

    # Ruta imagen por defecto usada si no existe la imagen real.
    imagen_default_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "static", "images", "placeholder.jpg")
    imagen_default_path = os.path.normpath(imagen_default_path)

    for equipo in equipos_seleccionados:
        imagen = None
        foto_url = equipo.get('foto_url')

        # Construir ruta absoluta correcta
        if foto_url:
            base_path = os.path.dirname(os.path.abspath(__file__))
            ruta_imagen = os.path.join(base_path, "..", foto_url.lstrip("/").replace("/", os.sep))
            ruta_imagen = os.path.normpath(ruta_imagen)

            if not os.path.exists(ruta_imagen):
                # Si no existe imagen real, usar imagen default (si existe)
                if os.path.exists(imagen_default_path):
                    ruta_imagen = imagen_default_path
                else:
                    ruta_imagen = None
        else:
            # Sin foto_url usamos imagen default en caso exista
            if os.path.exists(imagen_default_path):
                ruta_imagen = imagen_default_path
            else:
                ruta_imagen = None

        if ruta_imagen:
            try:
                imagen = Image(ruta_imagen)
                imagen.drawHeight = 1 * inch
                imagen.drawWidth = 1 * inch
            except Exception:
                imagen = None

        fila = [
            equipo.get('descripcion', ''),
            str(equipo.get('cantidad', '')),
            equipo.get('serial', ''),
            equipo.get('placa', ''),
            imagen if imagen else ''
        ]
        data.append(fila)

    tabla = Table(data, colWidths=[200, 50, 90, 70, 70])
    tabla.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.black),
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
