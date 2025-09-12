from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from io import BytesIO
from reportlab.lib.units import inch
from datetime import datetime
import os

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

    # --- Se crea la tabla maestra que contendrá todo el documento ---
    main_table_data = []

    # 1. ENCABEZADO
    control_data = [
        [Paragraph("Página 1 de 2", styles['LeftAligned'])],
        [Paragraph("Código: AF-FR-01", styles['LeftAligned'])],
        [Paragraph(f"Fecha: {datetime.now().strftime('%d/%m/%Y')}", styles['LeftAligned'])],
        [Paragraph("Versión: 2", styles['LeftAligned'])]
    ]
    control_table = Table(control_data, colWidths=[page_width * 0.20], style=[
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('LEFTPADDING', (0,0), (-1,-1), 5),
        ('RIGHTPADDING', (0,0), (-1,-1), 5),
    ])

    title_data = [[Paragraph("FORMATO DE ASIGNACIÓN DE RESPONSABLE DE ACTIVO FIJO", styles['CenterTitle'])]]
    title_table = Table(title_data, colWidths=[page_width * 0.55], style=[
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ])

    logo_data = [[Image(logo_path, width=1.3*inch, height=1.3*inch) if logo_path else ""]]
    logo_table = Table(logo_data, colWidths=[page_width * 0.25], style=[
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ])
    
    header_data = [[control_table, title_table, logo_table]]
    header_table = Table(header_data, colWidths=[page_width * 0.20, page_width * 0.55, page_width * 0.25], hAlign='CENTER')
    header_table.setStyle(TableStyle([
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ('BOX', (0,0), (-1,-1), 1, colors.black),
    ]))
    main_table_data.append([header_table])
    
    # 2. INFORMACIÓN DEL RESPONSABLE
    responsable_data = [
        [Paragraph("<b>INFORMACION DEL RESPONSABLE</b>", styles['BoxedTitle'])]
    ]
    responsable_table_title = Table(responsable_data, colWidths=[page_width], style=[('BOX', (0,0), (-1,-1), 1, colors.black)])
    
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
    main_table_data.append([responsable_table_title])
    main_table_data.append([responsable_table_info])

    # 3. INFORMACIÓN DE LA ENTREGA
    entrega_data_title = [
        [Paragraph("<b>INFORMACION DE LA ENTREGA</b>", styles['BoxedTitle'])]
    ]
    entrega_table_title = Table(entrega_data_title, colWidths=[page_width], style=[('BOX', (0,0), (-1,-1), 1, colors.black)])
    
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
    main_table_data.append([entrega_table_title])
    main_table_data.append([entrega_table_info])

    # 4. INFORMACIÓN BÁSICA DE LOS ACTIVOS FIJOS
    activos_data_title = [
        [Paragraph("<b>INFORMACIÓN BASICA DE LOS ACTIVOS FIJOS</b>", styles['BoxedTitle'])]
    ]
    activos_table_title = Table(activos_data_title, colWidths=[page_width], style=[('BOX', (0,0), (-1,-1), 1, colors.black)])
    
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
    
    main_table_data.append([activos_table_title])
    main_table_data.append([tabla_activos_info])

    # 5. CLÁUSULA DE COMPROMISO
    clausula_data_title = [
        [Paragraph("<b>CLAUSULA DE COMPROMISO</b>", styles['BoxedTitle'])]
    ]
    clausula_table_title = Table(clausula_data_title, colWidths=[page_width], style=[('BOX', (0,0), (-1,-1), 1, colors.black)])
    
    clausula_text = """
"Como funcionario del Club Campestre Guaymaral declaro que los Activos Fijos relacionados "con sus correspondientes accesorios" en el presente documento se encuentran en perfecto estado y quedan bajo mi responsabilidad y custodia, por lo cual daré el uso adecuado al desempeño de mis funciones y a la destinación institucional prevista para cada uno de ellos. Dado que la omisión de estas disposiciones son consideradas como falta por el reglamento interno de trabajo, asumo las consecuencias económicas que conlleven a la pérdida o daño de los bienes mencionados si ocurren por mi negligencia o incumplimiento de los instructivos correspondientes, que se constituye en una falta grave que podrá dar lugar a la terminación del contrato de trabajo con justa causa de conformidad con lo establecido en el numeral 6 del literal a del artículo 7 del Decreto Ley 2351 de 1965, y en tal evento autorizo al Club Campestre Guaymaral a efectuar el descuento correspondiente al valor de reposición del bien afectado, deduciendo de mis salarios y prestaciones sociales o eventuales indemnizaciones a mi favor. Me comprometo a informar oportunamente al Área de Activos Fijos sobre cualquier desplazamiento, traslado temporal o definitivo de dichos activos mediante la tramitación de los formatos respectivos y sobre cualquier situación que ponga en inminente riesgo los bienes relacionados. No seré responsable de los deterioros que sufran los Activos Fijos entregados, cuando los mismos provengan de su normal uso u operación."
"""
    clausula_para = Paragraph(clausula_text, styles['ClauseStyle'])
    clausula_table_info = Table([[clausula_para]], colWidths=[page_width], style=[('BOX', (0, 0), (-1, -1), 1, colors.black)])
    
    main_table_data.append([clausula_table_title])
    main_table_data.append([clausula_table_info])

    # 6. OBSERVACIONES ADICIONALES
    obs_data_title = [
        [Paragraph("<b>OBSERVACIONES ADICIONALES</b>", styles['BoxedTitle'])]
    ]
    obs_table_title = Table(obs_data_title, colWidths=[page_width], style=[('BOX', (0,0), (-1,-1), 1, colors.black)])
    
    obs_para = Paragraph(observaciones, styles['NormalCustom'])
    obs_table_info = Table([[obs_para]], colWidths=[page_width], style=[('BOX', (0, 0), (-1, -1), 1, colors.black)])
    
    main_table_data.append([obs_table_title])
    main_table_data.append([obs_table_info])
    
    # 7. FIRMAS
    # Se crea una tabla para organizar las firmas con el espacio correcto
    # La estructura es: espacio para firma, línea, texto de firma
    firmas_table_data = [
        # Fila para el espacio de la primera línea de firmas
        [Spacer(1, 40), "", Spacer(1, 40)], # Aumentado el espacio vertical aquí (para firma a mano)
        # Primera línea de firmas
        [HRFlowable(width=page_width * 0.38, thickness=1, color=colors.black), "", HRFlowable(width=page_width * 0.38, thickness=1, color=colors.black)],
        # Textos de las firmas
        [Paragraph("<b>FIRMA QUIEN ENTREGA:</b>", styles['NormalBold']), "", Paragraph("<b>FIRMA QUIEN RECIBE:</b>", styles['NormalBold'])],
        # Fila para el espacio de la firma de Activos Fijos
        [Spacer(1, 40), "", ""], # Espacio vertical para la firma a mano
        # Línea para firma de Activos Fijos
        [HRFlowable(width=page_width * 0.38, thickness=1, color=colors.black), "", ""],
        # Texto de firma de Activos Fijos
        [Paragraph("<b>FIRMA ACTIVOS FIJOS:</b>", styles['NormalBold']), "", ""],
    ]
    
    firmas_table = Table(firmas_table_data, colWidths=[page_width * 0.45, page_width * 0.1, page_width * 0.45],
    style=[
        ('VALIGN', (0,0), (-1,-1), 'BOTTOM'), # Alinear al fondo para que el texto esté debajo de la línea
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ('SPAN', (1,0), (1,1)), # Para que el spacer central no ocupe las columnas de firma
        ('SPAN', (1,2), (1,3)), # Ajuste de SPAN para el spacer de la segunda columna
    ])
    
    # La tabla de firmas se envuelve en otra tabla para que tenga el borde
    firmas_container = Table([[firmas_table]], colWidths=[page_width], style=[('BOX', (0,0), (-1,-1), 1, colors.black)])
    main_table_data.append([firmas_container])
    
    # 8. ANEXO DE FOTOS
    anexo_title = Paragraph("<b>ANEXO 1: REGISTROS FOTOGRÁFICOS DE LOS ACTIVOS FIJOS ASIGNADOS</b>", styles['BoxedTitle'])
    anexo_table_title = Table([[anexo_title]], colWidths=[page_width], style=[('BOX', (0,0), (-1,-1), 1, colors.black)])
    main_table_data.append([anexo_table_title])
    
    # Se recorre la lista de activos para agregar las fotos
    for activo in lista_activos:
        foto_url = activo.get('foto_url', '')
        if foto_url:
            base_img_path = os.path.normpath(os.path.join(base_path, ".."))
            # Asegurarse de que foto_url no tenga una barra inicial si se va a unir directamente
            clean_foto_url = foto_url.lstrip("/")
            foto_path = os.path.join(base_img_path, clean_foto_url.replace("/", os.sep))

            if os.path.exists(foto_path):
                foto_table = Table([[Image(foto_path, width=4*inch, hAlign='CENTER')],
                                    [Paragraph(f"<b>Descripción:</b> {activo.get('descripcion', 'N/A')} - <b>Placa:</b> {activo.get('placa', 'N/A')}", styles['CenteredImageCaption'])]],
                                   colWidths=[page_width])
                foto_table.setStyle(TableStyle([
                    ('BOX', (0, 0), (-1, -1), 1, colors.black),
                    ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                    ('ALIGN', (0, 1), (-1, 1), 'CENTER'),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                    ('LEFTPADDING', (0, 0), (-1, -1), 12),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 12),
                    ('TOPPADDING', (0, 0), (-1, -1), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ]))
                main_table_data.append([foto_table])
            else:
                main_table_data.append([Paragraph(f"<b>ADVERTENCIA:</b> La imagen para la placa {activo.get('placa', 'N/A')} no se encontró en la ruta esperada: {foto_path}", styles['NormalCustom'])])

    # Se crea la tabla principal que envuelve todo el contenido
    final_table = Table(main_table_data, colWidths=[page_width])
    final_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 1, colors.black),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('TOPPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    
    # Se añade la tabla final a los elementos del documento
    elements = [final_table]
    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf
