from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, HRFlowable, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from io import BytesIO
from reportlab.lib.units import inch
from datetime import datetime
import os
from PIL import Image as PilImage

def generar_pdf_asignacion_activos_tablas(
    datos_responsable, datos_entrega, lista_activos,
    observaciones=""
):
    """
    Genera un documento PDF para la asignación de activos fijos,
    siguiendo la estructura de la plantilla de Word.
    """
    buffer = BytesIO()

    # Se define el documento y sus márgenes
    doc = SimpleDocTemplate(
        buffer, pagesize=letter,
        rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30
    )

    # Ancho disponible para el contenido (considerando los márgenes)
    page_width = letter[0] - doc.leftMargin - doc.rightMargin

    # Se definen los estilos de párrafos y textos
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='NormalBold', fontName='Helvetica-Bold', fontSize=10, alignment=1))
    styles.add(ParagraphStyle(name='NormalCustom', fontName='Helvetica', fontSize=10, alignment=1))
    styles.add(ParagraphStyle(name='ClauseStyle', fontName='Helvetica', fontSize=9, leading=11))
    styles.add(ParagraphStyle(name='CenterTitle', fontName='Helvetica-Bold', fontSize=12, alignment=1))
    styles.add(ParagraphStyle(name='TableHeader', fontName='Helvetica-Bold', fontSize=9, alignment=1))
    styles.add(ParagraphStyle(name='BoxedTitle', fontName='Helvetica-Bold', fontSize=10, alignment=1))
    styles.add(ParagraphStyle(name='CenteredImageCaption', fontName='Helvetica', fontSize=10, alignment=1))
    styles.add(ParagraphStyle(name='LeftAligned', fontName='Helvetica', fontSize=10, alignment=0))
    
    # Se obtienen las rutas del logo
    base_path = os.path.dirname(os.path.abspath(__file__))
    logo_path = os.path.normpath(os.path.join(base_path, "..", "static", "images", "logo.png"))

    if not os.path.exists(logo_path):
        logo_path = None

    # Se inicializa la lista de elementos para el documento
    elements = []

    # 1. ENCABEZADO
    control_data = [
        [Paragraph("Página 1 de 2", styles['NormalCustom'])],
        [Paragraph("Código: AF-FR-01", styles['NormalCustom'])],
        [Paragraph(f"Fecha: {datetime.now().strftime('%d/%m/%Y')}", styles['NormalCustom'])],
        [Paragraph("Versión: 2", styles['NormalCustom'])]
    ]
    control_table = Table(control_data, colWidths=[page_width * 0.20], style=[
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER')
    ])

    title_data = [[Paragraph("FORMATO DE ASIGNACIÓN DE RESPONSABLE DE ACTIVO FIJO", styles['CenterTitle'])]]
    title_table = Table(title_data, colWidths=[page_width * 0.55], style=[
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
    ])

    logo_data = [[Image(logo_path, width=1.5*inch, height=1.5*inch) if logo_path else ""]]
    logo_table = Table(logo_data, colWidths=[page_width * 0.25], style=[
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
    ])
    
    header_data = [[control_table, title_table, logo_table]]
    header_table = Table(header_data, colWidths=[page_width * 0.20, page_width * 0.55, page_width * 0.25], hAlign='CENTER')
    header_table.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
    ]))
    elements.append(header_table)
    elements.append(Spacer(1, 15))

    # 2. INFORMACIÓN DEL RESPONSABLE
    responsable_data = [
        [Paragraph("<b>INFORMACION DEL RESPONSABLE</b>", styles['BoxedTitle'])]
    ]
    responsable_table_title = Table(responsable_data, colWidths=[page_width], style=[
        ('BOX', (0,0), (-1,-1), 1, colors.black),
        ('BACKGROUND', (0,0), (-1,-1), colors.Color(0.7, 0.7, 0.7))
    ])
    
    responsable_info = [
        [Paragraph("<b>FUNCIONARIO RESPONSABLE:</b>", styles['NormalCustom']), Paragraph(datos_responsable.get('FUNCIONARIO RESPONSABLE',''), styles['NormalCustom']),
         Paragraph("<b>CORREO ELECTRONICO:</b>", styles['NormalCustom']), Paragraph(datos_responsable.get('CORREO ELECTRONICO',''), styles['NormalCustom'])],
        [Paragraph("<b>CEDULA:</b>", styles['NormalCustom']), Paragraph(datos_responsable.get('CEDULA',''), styles['NormalCustom']),
         Paragraph("<b>ÁREA:</b>", styles['NormalCustom']), Paragraph(datos_responsable.get('ÁREA',''), styles['NormalCustom'])],
        [Paragraph("<b>CARGO:</b>", styles['NormalCustom']), Paragraph(datos_responsable.get('CARGO',''), styles['NormalCustom']),
         Paragraph("<b>JEFE DE ÁREA:</b>", styles['NormalCustom']), Paragraph("HERMES ARIZA", styles['NormalCustom'])],
        [Paragraph("<b>EXTENSION:</b>", styles['NormalCustom']), Paragraph(datos_responsable.get('EXTENSION',''), styles['NormalCustom']),
         Paragraph("<b>UBICACIÓN ACTIVO:</b>", styles['NormalCustom']), Paragraph(datos_responsable.get('UBICACIÓN ACTIVO',''), styles['NormalCustom'])]
    ]
    responsable_table_info = Table(responsable_info, colWidths=[page_width * 0.23, page_width * 0.27, page_width * 0.23, page_width * 0.27])
    responsable_table_info.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
    ]))
    elements.append(responsable_table_title)
    elements.append(responsable_table_info)
    elements.append(Spacer(1, 15))

    # 3. INFORMACIÓN DE LA ENTREGA
    entrega_data_title = [
        [Paragraph("<b>INFORMACION DE LA ENTREGA</b>", styles['BoxedTitle'])]
    ]
    entrega_table_title = Table(entrega_data_title, colWidths=[page_width], style=[
        ('BOX', (0,0), (-1,-1), 1, colors.black),
        ('BACKGROUND', (0,0), (-1,-1), colors.Color(0.7, 0.7, 0.7))
    ])
    
    entrega_info = [
        [Paragraph("<b>DEPENDENCIA QUE REALIZA LA ENTREGA:</b>", styles['NormalCustom']), Paragraph(datos_entrega.get('DEPENDENCIA QUE REALIZA LA ENTREGA',''), styles['NormalCustom']),
         Paragraph("<b>FUNCIONARIO QUE REALIZA LA ENTREGA:</b>", styles['NormalCustom']), Paragraph(datos_entrega.get('FUNCIONARIO QUE REALIZA LA ENTREGA',''), styles['NormalCustom'])],
        [Paragraph("<b>JEFE DEPENDENCIA:</b>", styles['NormalCustom']), Paragraph("WILLMAR ROLONG", styles['NormalCustom']),
         Paragraph("<b>CARGO:</b>", styles['NormalCustom']), Paragraph("ANALISTA DE SISTEMAS", styles['NormalCustom'])]
    ]
    entrega_table_info = Table(entrega_info, colWidths=[page_width * 0.23, page_width * 0.27, page_width * 0.23, page_width * 0.27])
    entrega_table_info.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
    ]))
    elements.append(entrega_table_title)
    elements.append(entrega_table_info)
    elements.append(Spacer(1, 15))

    # 4. INFORMACIÓN BÁSICA DE LOS ACTIVOS FIJOS
    activos_data_title = [
        [Paragraph("<b>INFORMACIÓN BASICA DE LOS ACTIVOS FIJOS</b>", styles['BoxedTitle'])]
    ]
    activos_table_title = Table(activos_data_title, colWidths=[page_width], style=[
        ('BOX', (0,0), (-1,-1), 1, colors.black),
        ('BACKGROUND', (0,0), (-1,-1), colors.Color(0.7, 0.7, 0.7))
    ])

    activos_data = [['  PLACA   ', '  DESCRIPCION  ', '  MARCA  ', '  MODELO  ', '  SERIE  ', '  ESTADO  ']]
    for activo in lista_activos:
        activos_data.append([
            Paragraph(activo.get('placa', ''), styles['NormalCustom']),
            Paragraph(activo.get('descripcion', ''), styles['NormalCustom']),
            Paragraph(activo.get('marca', ''), styles['NormalCustom']),
            Paragraph(activo.get('modelo', ''), styles['NormalCustom']),
            Paragraph(activo.get('serie', ''), styles['NormalCustom']),
            Paragraph(activo.get('estado', ''), styles['NormalCustom'])
        ])

    tabla_activos_info = Table(activos_data, colWidths=[page_width * 0.1, page_width * 0.3, page_width * 0.15, page_width * 0.15, page_width * 0.15, page_width * 0.15])
    tabla_activos_info.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('BACKGROUND', (0, 0), (-1, 0), colors.Color(0.8, 0.8, 0.8)),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold')
    ]))
    
    elements.append(activos_table_title)
    elements.append(tabla_activos_info)
    elements.append(Spacer(1, 15))

    # 5. CLÁUSULA DE COMPROMISO
    clausula_data_title = [
        [Paragraph("<b>CLAUSULA DE COMPROMISO</b>", styles['BoxedTitle'])]
    ]
    clausula_table_title = Table(clausula_data_title, colWidths=[page_width], style=[
        ('BOX', (0,0), (-1,-1), 1, colors.black),
        ('BACKGROUND', (0,0), (-1,-1), colors.Color(0.7, 0.7, 0.7))
    ])

    clausula_text = """
"Como funcionario del Club Campestre Guaymaral declaro que los Activos Fijos relacionados "con sus correspondientes accesorios" en el presente documento se encuentran en perfecto estado y quedan bajo mi responsabilidad y custodia, por lo cual daré el uso adecuado al desempeño de mis funciones y a la destinación institucional prevista para cada uno de ellos. Dado que la omisión de estas disposiciones son consideradas como falta por el reglamento interno de trabajo, asumo las consecuencias económicas que conlleven a la pérdida o daño de los bienes mencionados si ocurren por mi negligencia o incumplimiento de los instructivos correspondientes, que se constituye en una falta grave que podrá dar lugar a la terminación del contrato de trabajo con justa causa de conformidad con lo establecido en el numeral 6 del literal a del artículo 7 del Decreto Ley 2351 de 1965, y en tal evento autorizo al Club Campestre Guaymaral a efectuar el descuento correspondiente al valor de reposición del bien afectado, deduciendo de mis salarios y prestaciones sociales o eventuales indemnizaciones a mi favor. Me comprometo a informar oportunamente al Área de Activos Fijos sobre cualquier desplazamiento, traslado temporal o definitivo de dichos activos mediante la tramitación de los formatos respectivos y sobre cualquier situación que ponga en inminente riesgo los bienes relacionados. No seré responsable de los deterioros que sufran los Activos Fijos entregados, cuando los mismos provengan de su normal uso u operación."
"""
    clausula_para = Paragraph(clausula_text, styles['ClauseStyle'])
    clausula_table_info = Table([[clausula_para]], colWidths=[page_width], style=[('BOX', (0, 0), (-1, -1), 1, colors.black)])
    
    elements.append(clausula_table_title)
    elements.append(clausula_table_info)
    elements.append(Spacer(1, 15))

    # 6. OBSERVACIONES ADICIONALES
    obs_data_title = [
        [Paragraph("<b>OBSERVACIONES ADICIONALES</b>", styles['BoxedTitle'])]
    ]
    obs_table_title = Table(obs_data_title, colWidths=[page_width], style=[
        ('BOX', (0,0), (-1,-1), 1, colors.black),
        ('BACKGROUND', (0,0), (-1,-1), colors.Color(0.7, 0.7, 0.7))
    ])

    obs_para = Paragraph(observaciones, styles['NormalCustom'])
    obs_table_info = Table([[obs_para]], colWidths=[page_width], style=[('BOX', (0, 0), (-1, -1), 1, colors.black)])
    
    elements.append(obs_table_title)
    elements.append(obs_table_info)
    
    # 7. Sección de firmas
    firmas_table_data = [
        [Spacer(1, 40), "", Spacer(1, 40)],
        [HRFlowable(width=page_width * 0.38, thickness=1, color=colors.black), "", HRFlowable(width=page_width * 0.38, thickness=1, color=colors.black)],
        [Paragraph("<b>FIRMA QUIEN ENTREGA:</b>", styles['NormalBold']), "", Paragraph("<b>FIRMA QUIEN RECIBE:</b>", styles['NormalBold'])],
        [Spacer(1, 40), "", ""],
        [HRFlowable(width=page_width * 0.38, thickness=1, color=colors.black), "", ""],
        [Paragraph("<b>FIRMA ACTIVOS FIJOS:</b>", styles['NormalBold']), "", ""],
    ]
    firmas_table = Table(firmas_table_data, colWidths=[page_width * 0.45, page_width * 0.1, page_width * 0.45])
    firmas_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'BOTTOM'),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ('BOX', (0,0), (-1,-1), 1, colors.black),
    ]))
    elements.append(firmas_table)

    # 8. Anexo de fotos con redimensionamiento y diseño de 3 imágenes por fila
    if lista_activos:
        elements.append(Spacer(1, 15)) # Espaciado entre la sección de firmas y el anexo de fotos
        
        anexo_title_data = [[Paragraph("<b>ANEXO 1: REGISTROS FOTOGRÁFICOS DE LOS ACTIVOS FIJOS ASIGNADOS</b>", styles['BoxedTitle'])]]
        anexo_title_table = Table(anexo_title_data, colWidths=[page_width], style=[
            ('BOX', (0,0), (-1,-1), 1, colors.black),
            ('BACKGROUND', (0,0), (-1,-1), colors.Color(0.7, 0.7, 0.7))
        ])
        elements.append(anexo_title_table)
        elements.append(Spacer(1, 15)) # Espacio después del título del anexo
        
        # Calcular dimensiones para 3 imágenes por fila con un pequeño margen
        img_width_per_col = (page_width / 3) * 0.9 # Reducimos el porcentaje para dar más margen entre las columnas
        
        # Agrupa las fotos de 3 en 3
        rows = [lista_activos[i:i + 3] for i in range(0, len(lista_activos), 3)]
        
        for row_of_photos in rows:
            row_data = []
            
            # Procesar cada foto en la fila actual
            for activo in row_of_photos:
                foto_url = activo.get('foto_url', '')
                
                img_element = Paragraph("<b>(Aquí va la imagen)</b>", styles['CenteredImageCaption'])
                if foto_url:
                    foto_path = os.path.normpath(os.path.join(base_path, "..", foto_url.lstrip("/").replace("/", os.sep)))
                    
                    if os.path.exists(foto_path):
                        try:
                            with PilImage.open(foto_path) as img:
                                original_width, original_height = img.size

                            # Redimensionar la imagen para que quepa en la columna
                            ratio = img_width_per_col / original_width
                            new_width = original_width * ratio
                            new_height = original_height * ratio
                            
                            img_element = Image(foto_path, width=new_width, height=new_height, hAlign='CENTER')
                            
                        except Exception:
                            pass
                
                # Crear la celda de la tabla para la foto y su descripción
                cell_content = [
                    img_element,
                    Paragraph(f"<b>Descripción:</b> {activo.get('descripcion', 'N/A')} - <b>Placa:</b> {activo.get('placa', 'N/A')}", styles['CenteredImageCaption'])
                ]
                
                # Crear una tabla interna para la celda, con un relleno más generoso
                inner_table = Table([[c] for c in cell_content], colWidths=[img_width_per_col], style=[
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('BOX', (0, 0), (-1, -1), 1, colors.black),
                    ('LEFTPADDING', (0,0), (-1,-1), 5),
                    ('RIGHTPADDING', (0,0), (-1,-1), 5),
                    ('TOPPADDING', (0,0), (-1,-1), 5),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 5),
                ])
                
                row_data.append(inner_table)
            
            # Rellenar con celdas vacías si la fila no tiene 3 elementos
            while len(row_data) < 3:
                empty_cell = Table([[Spacer(1,1)]], colWidths=[img_width_per_col], style=[
                    ('BOX', (0, 0), (-1, -1), 1, colors.black)
                ])
                row_data.append(empty_cell)

            # Crear la tabla de fila para el documento principal
            row_table = Table([row_data], colWidths=[page_width/3, page_width/3, page_width/3])
            row_table.setStyle(TableStyle([
                ('BOX', (0,0), (-1,-1), 1, colors.black),
                ('LEFTPADDING', (0,0), (-1,-1), 10),
                ('RIGHTPADDING', (0,0), (-1,-1), 10),
                ('TOPPADDING', (0,0), (-1,-1), 10),
                ('BOTTOMPADDING', (0,0), (-1,-1), 10),
                ('ALIGN', (0,0), (-1,-1), 'CENTER')
            ]))
            
            elements.append(row_table)
            elements.append(Spacer(1, 15)) # Aumentamos el espacio entre las filas de fotos

    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf
