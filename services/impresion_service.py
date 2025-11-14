from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, HRFlowable, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from io import BytesIO
from datetime import datetime
import os
from PIL import Image as PilImage
from reportlab.lib.units import inch
import requests
import tempfile
import base64


def generar_pdf_asignacion_activos_tablas(
    datos_responsable, datos_entrega, lista_activos,
    observaciones=""
):
    """
    Genera un documento PDF para la asignación de activos fijos,
    ahora con soporte mejorado para imágenes base64.
    """
    # ✅ MANTENER LA IMPORTACIÓN GLOBAL DE BytesIO
    from io import BytesIO
    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer, pagesize=letter,
        rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30
    )

    page_width = letter[0] - doc.leftMargin - doc.rightMargin

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='NormalBold', fontName='Helvetica-Bold', fontSize=10, alignment=1))
    styles.add(ParagraphStyle(name='NormalCustom', fontName='Helvetica', fontSize=10, alignment=1))
    styles.add(ParagraphStyle(name='ClauseStyle', fontName='Helvetica', fontSize=9, leading=11))
    styles.add(ParagraphStyle(name='CenterTitle', fontName='Helvetica-Bold', fontSize=12, alignment=1))
    styles.add(ParagraphStyle(name='TableHeader', fontName='Helvetica-Bold', fontSize=9, alignment=1))
    styles.add(ParagraphStyle(name='BoxedTitle', fontName='Helvetica-Bold', fontSize=10, alignment=1))
    styles.add(ParagraphStyle(name='CenteredImageCaption', fontName='Helvetica', fontSize=10, alignment=1))
    styles.add(ParagraphStyle(name='LeftAligned', fontName='Helvetica', fontSize=10, alignment=0))
    
    base_path = os.path.dirname(os.path.abspath(__file__))
    logo_path = os.path.normpath(os.path.join(base_path, "..", "static", "images", "logo.png"))
    if not os.path.exists(logo_path):
        logo_path = None

    elements = []
    num_activos = len(lista_activos)

    # 1. ENCABEZADO (mantener igual)
    logo_width_inch = 1.8
    logo_height_inch = 1.8

    control_data = [[Paragraph("Página 1 de 2", styles['NormalCustom'])], [Paragraph("Código: AF-FR-01", styles['NormalCustom'])], [Paragraph(f"Fecha: {datetime.now().strftime('%d/%m/%Y')}", styles['NormalCustom'])], [Paragraph("Versión: 2", styles['NormalCustom'])]]
    control_table = Table(control_data, colWidths=[page_width * 0.20], style=[('GRID', (0, 0), (-1, -1), 1, colors.black), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('ALIGN', (0, 0), (-1, -1), 'CENTER')])
    
    title_data = [[Paragraph("FORMATO DE ASIGNACIÓN DE RESPONSABLE DE ACTIVO FIJO", styles['CenterTitle'])]]
    title_table = Table(title_data, colWidths=[page_width * 0.55], style=[('VALIGN', (0,0), (-1,-1), 'MIDDLE'), ('ALIGN', (0,0), (-1,-1), 'CENTER'),])
    
    # Logo
    logo_data = [[Image(logo_path, width=logo_width_inch * inch, height=logo_height_inch * inch, kind='proportional') if logo_path else ""]]
    logo_table = Table(logo_data, colWidths=[page_width * 0.25], style=[('VALIGN', (0,0), (-1,-1), 'MIDDLE'), ('ALIGN', (0,0), (-1,-1), 'CENTER'),])
    
    header_data = [[control_table, title_table, logo_table]]
    header_table = Table(header_data, colWidths=[page_width * 0.20, page_width * 0.55, page_width * 0.25], hAlign='CENTER')
    header_table.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 1, colors.black), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('ALIGN', (0, 0), (-1, -1), 'CENTER'),]))
    elements.append(header_table)
    elements.append(Spacer(1, 15))

    # 2. INFORMACIÓN DEL RESPONSABLE (mantener igual)
    responsable_data = [[Paragraph("<b>INFORMACION DEL RESPONSABLE</b>", styles['BoxedTitle'])]]
    responsable_table_title = Table(responsable_data, colWidths=[page_width], style=[('BOX', (0,0), (-1,-1), 1, colors.black), ('BACKGROUND', (0,0), (-1,-1), colors.Color(0.7, 0.7, 0.7))])
    responsable_info = [
        [Paragraph("<b>FUNCIONARIO RESPONSABLE:</b>", styles['NormalCustom']), Paragraph(datos_responsable.get('FUNCIONARIO RESPONSABLE',''), styles['NormalCustom']), Paragraph("<b>CORREO ELECTRONICO:</b>", styles['NormalCustom']), Paragraph(datos_responsable.get('CORREO ELECTRONICO',''), styles['NormalCustom'])],
        [Paragraph("<b>CEDULA:</b>", styles['NormalCustom']), Paragraph(datos_responsable.get('CEDULA',''), styles['NormalCustom']), Paragraph("<b>ÁREA:</b>", styles['NormalCustom']), Paragraph(datos_responsable.get('ÁREA',''), styles['NormalCustom'])],
        [Paragraph("<b>CARGO:</b>", styles['NormalCustom']), Paragraph(datos_responsable.get('CARGO',''), styles['NormalCustom']), Paragraph("<b>JEFE DE ÁREA:</b>", styles['NormalCustom']), Paragraph("HERMES ARIZA", styles['NormalCustom'])],
        [Paragraph("<b>EXTENSION:</b>", styles['NormalCustom']), Paragraph(datos_responsable.get('EXTENSION',''), styles['NormalCustom']), Paragraph("<b>UBICACIÓN ACTIVO:</b>", styles['NormalCustom']), Paragraph(datos_responsable.get('UBICACIÓN ACTIVO',''), styles['NormalCustom'])]
    ]
    responsable_table_info = Table(responsable_info, colWidths=[page_width * 0.23, page_width * 0.27, page_width * 0.23, page_width * 0.27])
    responsable_table_info.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 1, colors.black), ('VALIGN', (0,0), (-1,-1), 'MIDDLE'), ('ALIGN', (0,0), (-1,-1), 'CENTER'),]))
    elements.append(responsable_table_title)
    elements.append(responsable_table_info)
    elements.append(Spacer(1, 15))

    # 3. INFORMACIÓN DE LA ENTREGA (mantener igual)
    entrega_data_title = [[Paragraph("<b>INFORMACION DE LA ENTREGA</b>", styles['BoxedTitle'])]]
    entrega_table_title = Table(entrega_data_title, colWidths=[page_width], style=[('BOX', (0,0), (-1,-1), 1, colors.black), ('BACKGROUND', (0,0), (-1,-1), colors.Color(0.7, 0.7, 0.7))])
    entrega_info = [
        [Paragraph("<b>DEPENDENCIA QUE REALIZA LA ENTREGA:</b>", styles['NormalCustom']), Paragraph(datos_entrega.get('DEPENDENCIA QUE REALIZA LA ENTREGA',''), styles['NormalCustom']), Paragraph("<b>FUNCIONARIO QUE REALIZA LA ENTREGA:</b>", styles['NormalCustom']), Paragraph(datos_entrega.get('FUNCIONARIO QUE REALIZA LA ENTREGA',''), styles['NormalCustom'])],
        [Paragraph("<b>JEFE DEPENDENCIA:</b>", styles['NormalCustom']), Paragraph("WILLMAR ROLONG", styles['NormalCustom']), Paragraph("<b>CARGO:</b>", styles['NormalCustom']), Paragraph("ANALISTA DE SISTEMAS", styles['NormalCustom'])]
    ]
    entrega_table_info = Table(entrega_info, colWidths=[page_width * 0.23, page_width * 0.27, page_width * 0.23, page_width * 0.27])
    entrega_table_info.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 1, colors.black), ('VALIGN', (0,0), (-1,-1), 'MIDDLE'), ('ALIGN', (0,0), (-1,-1), 'CENTER'),]))
    elements.append(entrega_table_title)
    elements.append(entrega_table_info)
    elements.append(Spacer(1, 15))

    # 4. INFORMACIÓN BÁSICA DE LOS ACTIVOS FIJOS (mantener igual)
    activos_data_title = [[Paragraph("<b>INFORMACIÓN BASICA DE LOS ACTIVOS FIJOS</b>", styles['BoxedTitle'])]]
    activos_table_title = Table(activos_data_title, colWidths=[page_width], style=[('BOX', (0,0), (-1,-1), 1, colors.black), ('BACKGROUND', (0,0), (-1,-1), colors.Color(0.7, 0.7, 0.7))])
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
    tabla_activos_info.setStyle(TableStyle([('GRID', (0, 0), (-1, -1), 1, colors.black), ('BACKGROUND', (0, 0), (-1, 0), colors.Color(0.8, 0.8, 0.8)), ('ALIGN', (0, 0), (-1, -1), 'CENTER'), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'), ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold')]))
    elements.append(activos_table_title)
    elements.append(tabla_activos_info)

    # 5. CLAUSULA DE COMPROMISO (mantener igual)
    elements.append(Spacer(1, 15))
    clausula_data_title = [[Paragraph("<b>CLAUSULA DE COMPROMISO</b>", styles['BoxedTitle'])]]
    clausula_table_title = Table(clausula_data_title, colWidths=[page_width], style=[('BOX', (0,0), (-1,-1), 1, colors.black), ('BACKGROUND', (0,0), (-1,-1), colors.Color(0.7, 0.7, 0.7))])
    elements.append(clausula_table_title)

    clausula_text = """
"Como funcionario del Club Campestre Guaymaral declaro que los Activos Fijos relacionados "con sus correspondientes accesorios" en el presente documento se encuentran en perfecto estado y quedan bajo mi responsabilidad y custodia, por lo cual daré el uso adecuado al desempeño de mis funciones y a la destinación institucional prevista para cada uno de ellos. Dado que la omisión de estas disposiciones son consideradas como falta por el reglamento interno de trabajo, asumo las consecuencias económicas que conlleven a la pérdida o daño de los bienes mencionados si ocurren por mi negligencia o incumplimiento de los instructivos correspondientes, que se constituye en una falta grave que podrá dar lugar a la terminación del contrato de trabajo con justa causa de conformidad con lo establecido en el numeral 6 del literal a del artículo 7 del Decreto Ley 2351 de 1965, y en tal evento autorizo al Club Campestre Guaymaral a efectuar el descuento correspondiente al valor de reposición del bien afectado, deduciendo de mis salarios y prestaciones sociales o eventuales indemnizaciones a mi favor. Me comprometo a informar oportunamente al Área de Activos Fijos sobre cualquier desplazamiento, traslado temporal o definitivo de dichos activos mediante la tramitación de los formatos respectivos y sobre cualquier situación que ponga en inminente riesgo los bienes relacionados. No seré responsable de los deterioros que sufran los Activos Fijos entregados, cuando los mismos provengan de su normal uso u operación."
"""
    clausula_para = Paragraph(clausula_text, styles['ClauseStyle'])
    clausula_table_info = Table([[clausula_para]], colWidths=[page_width], style=[('BOX', (0, 0), (-1, -1), 1, colors.black)])
    elements.append(clausula_table_info)
    elements.append(Spacer(1, 15))

    # 6. OBSERVACIONES ADICIONALES (mantener igual)
    obs_data_title = [[Paragraph("<b>OBSERVACIONES ADICIONALES</b>", styles['BoxedTitle'])]]
    obs_table_title = Table(obs_data_title, colWidths=[page_width], style=[('BOX', (0,0), (-1,-1), 1, colors.black), ('BACKGROUND', (0,0), (-1,-1), colors.Color(0.7, 0.7, 0.7))])
    elements.append(obs_table_title)
    obs_para = Paragraph(observaciones, styles['NormalCustom'])
    obs_table_info = Table([[obs_para]], colWidths=[page_width], style=[('BOX', (0, 0), (-1, -1), 1, colors.black)])
    elements.append(obs_table_info)
    elements.append(Spacer(1, 15))

    # Saltos de página según cantidad de equipos
    if num_activos <= 5:
        elements.append(PageBreak())

    # 7. SECCIÓN DE FIRMAS (mantener igual)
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

    # 8. ANEXO DE FOTOS - ✅ VERSIÓN CORREGIDA SIN CONFLICTOS DE NOMBRES
    if lista_activos:
        elements.append(Spacer(1, 15))
        anexo_title_data = [[Paragraph("<b>ANEXO 1: REGISTROS FOTOGRÁFICOS DE LOS ACTIVOS FIJOS ASIGNADOS</b>", styles['BoxedTitle'])]]
        anexo_title_table = Table(anexo_title_data, colWidths=[page_width], style=[('BOX', (0,0), (-1,-1), 1, colors.black), ('BACKGROUND', (0,0), (-1,-1), colors.Color(0.7, 0.7, 0.7))])
        elements.append(anexo_title_table)
        elements.append(Spacer(1, 15))
    
        img_width_per_col = (page_width / 3) * 0.8
        rows = [lista_activos[i:i + 3] for i in range(0, len(lista_activos), 3)]
    
        for row_of_photos in rows:
            row_data = []
            for activo in row_of_photos:
                # ✅ PRIORIZAR FOTO_BASE64 SOBRE FOTO_URL
                foto_base64 = activo.get('foto_base64', '')
                foto_url = activo.get('foto_url', '')
            
                print(f"🔍 Procesando imagen para equipo {activo.get('placa')}:")
                print(f"   - Base64: {'SÍ' if foto_base64 else 'NO'}")
                print(f"   - URL: {foto_url}")
            
                img_element = None
                caption = f"<b>Descripción:</b> {activo.get('descripcion', 'N/A')} - <b>Placa:</b> {activo.get('placa', 'N/A')}"
            
                # ✅ PRIMERO INTENTAR CON BASE64 (PRIORIDAD) - SIN ARCHIVOS TEMPORALES
                if foto_base64 and foto_base64 not in ['null', 'undefined', '']:
                    try:
                        print(f"✅ Procesando imagen Base64 para {activo.get('placa')}")
                        
                        # Extraer datos base64
                        if ',' in foto_base64:
                            header, data = foto_base64.split(',', 1)
                        else:
                            data = foto_base64
                            
                        image_data = base64.b64decode(data)
                        
                        # ✅ USAR BytesIO CON NOMBRE DIFERENTE (img_buffer)
                        img_buffer = BytesIO(image_data)
                        
                        # Procesar imagen con PIL para obtener dimensiones
                        with PilImage.open(img_buffer) as img:
                            original_width, original_height = img.size
                        
                        # Resetear buffer para usarlo en ReportLab
                        img_buffer.seek(0)
                        
                        ratio = img_width_per_col / original_width
                        new_height = original_height * ratio
                        
                        max_height = 1.5 * inch
                        if new_height > max_height:
                            ratio = max_height / original_height
                            img_width_per_col_adj = original_width * ratio
                            img_element = Image(img_buffer, width=img_width_per_col_adj, height=max_height, hAlign='CENTER')
                        else:
                            img_element = Image(img_buffer, width=img_width_per_col, height=new_height, hAlign='CENTER')
                        
                        print(f"✅ Imagen Base64 procesada correctamente para {activo.get('placa')}")
                        
                    except Exception as base64_error:
                        print(f"❌ Error procesando Base64 para {activo.get('placa')}: {base64_error}")
                        img_element = Paragraph("<b>(Error procesando imagen)</b>", styles['CenteredImageCaption'])
                
                # ✅ SI NO HAY BASE64, INTENTAR CON FOTO_URL
                elif foto_url and foto_url not in ['null', 'undefined', '']:
                    try:
                        if foto_url.startswith('blob:'):
                            print(f"⚠️ URL blob no soportada: {foto_url}")
                            img_element = Paragraph("<b>(Imagen en navegador - no accesible)</b>", styles['CenteredImageCaption'])
                        
                        elif foto_url.startswith('data:image/'):
                            # Procesar base64 desde foto_url
                            print(f"✅ Procesando imagen Base64 desde foto_url")
                            try:
                                if ',' in foto_url:
                                    header, data = foto_url.split(',', 1)
                                else:
                                    data = foto_url
                                    
                                image_data = base64.b64decode(data)
                                
                                # ✅ USAR BytesIO CON NOMBRE DIFERENTE
                                img_buffer = BytesIO(image_data)
                                
                                with PilImage.open(img_buffer) as img:
                                    original_width, original_height = img.size
                                
                                img_buffer.seek(0)
                                
                                ratio = img_width_per_col / original_width
                                new_height = original_height * ratio
                                
                                max_height = 1.5 * inch
                                if new_height > max_height:
                                    ratio = max_height / original_height
                                    img_width_per_col_adj = original_width * ratio
                                    img_element = Image(img_buffer, width=img_width_per_col_adj, height=max_height, hAlign='CENTER')
                                else:
                                    img_element = Image(img_buffer, width=img_width_per_col, height=new_height, hAlign='CENTER')
                                
                                print(f"✅ Imagen Base64 procesada correctamente desde foto_url")
                                
                            except Exception as base64_error:
                                print(f"❌ Error procesando Base64 desde foto_url: {base64_error}")
                                img_element = Paragraph("<b>(Error procesando imagen)</b>", styles['CenteredImageCaption'])
                        
                        elif foto_url.startswith('http'):
                            print(f"🌐 Descargando imagen de URL: {foto_url}")
                            try:
                                response = requests.get(foto_url, timeout=10)
                                if response.status_code == 200:
                                    # ✅ USAR BytesIO CON NOMBRE DIFERENTE
                                    img_buffer = BytesIO(response.content)
                                    
                                    with PilImage.open(img_buffer) as img:
                                        original_width, original_height = img.size
                                    
                                    img_buffer.seek(0)
                                    
                                    ratio = img_width_per_col / original_width
                                    new_height = original_height * ratio
                                    
                                    max_height = 1.5 * inch
                                    if new_height > max_height:
                                        ratio = max_height / original_height
                                        img_width_per_col_adj = original_width * ratio
                                        img_element = Image(img_buffer, width=img_width_per_col_adj, height=max_height, hAlign='CENTER')
                                    else:
                                        img_element = Image(img_buffer, width=img_width_per_col, height=new_height, hAlign='CENTER')
                                    
                                    print(f"✅ Imagen descargada y procesada correctamente")
                                else:
                                    raise Exception(f"Error HTTP {response.status_code}")
                                    
                            except Exception as download_error:
                                print(f"❌ Error descargando imagen: {download_error}")
                                img_element = Paragraph("<b>(Error descargando imagen)</b>", styles['CenteredImageCaption'])
                        
                        elif foto_url.startswith('/') or 'static' in foto_url:
                            base_path = os.path.dirname(os.path.abspath(__file__))
                            
                            if foto_url.startswith('/static/'):
                                foto_path = os.path.normpath(os.path.join(base_path, "..", foto_url.lstrip("/")))
                            elif foto_url.startswith('/'):
                                foto_path = os.path.normpath(os.path.join(base_path, "..", foto_url.lstrip("/")))
                            else:
                                foto_path = os.path.normpath(os.path.join(base_path, "..", "static", "images", foto_url))
                            
                            print(f"🗺️ Buscando imagen en: {foto_path}")
                            
                            if os.path.exists(foto_path):
                                print(f"✅ Imagen local encontrada: {foto_path}")
                                
                                with PilImage.open(foto_path) as img:
                                    original_width, original_height = img.size
                                
                                ratio = img_width_per_col / original_width
                                new_height = original_height * ratio
                                
                                max_height = 1.5 * inch
                                if new_height > max_height:
                                    ratio = max_height / original_height
                                    img_width_per_col_adj = original_width * ratio
                                    img_element = Image(foto_path, width=img_width_per_col_adj, height=max_height, hAlign='CENTER')
                                else:
                                    img_element = Image(foto_path, width=img_width_per_col, height=new_height, hAlign='CENTER')
                                
                                print(f"📐 Dimensiones: {original_width}x{original_height} -> {img_element.drawWidth}x{img_element.drawHeight}")
                            else:
                                print(f"❌ Imagen NO encontrada en: {foto_path}")
                                img_element = Paragraph("<b>(Imagen no encontrada)</b>", styles['CenteredImageCaption'])
                        
                        else:
                            print(f"⚠️ Formato de URL no soportado: {foto_url}")
                            img_element = Paragraph("<b>(Formato no soportado)</b>", styles['CenteredImageCaption'])
                            
                    except Exception as e:
                        print(f"❌ Error general procesando foto_url: {str(e)}")
                        img_element = Paragraph("<b>(Error cargando imagen)</b>", styles['CenteredImageCaption'])
                else:
                    print(f"📭 Sin imagen para {activo.get('placa')}")
                    img_element = Paragraph("<b>(Sin imagen)</b>", styles['CenteredImageCaption'])
            
                # Crear celda con imagen o texto alternativo
                cell_content = []
                if img_element:
                    cell_content.append(img_element)
            
                cell_content.append(Paragraph(caption, styles['CenteredImageCaption']))
            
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
        
            # Completar fila si hay menos de 3 elementos
            while len(row_data) < 3:
                empty_cell = Table([[Paragraph("", styles['NormalCustom'])]], colWidths=[img_width_per_col], 
                             style=[('BOX', (0, 0), (-1, -1), 1, colors.black)])
                row_data.append(empty_cell)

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
            elements.append(Spacer(1, 15))

    # Construir el documento y devolver el PDF
    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf