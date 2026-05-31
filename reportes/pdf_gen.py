import os
from fpdf import FPDF
import qrcode
from PIL import Image

def generar_carnet_pdf(carnet, datos, ruta_foto=None, ruta_logo=None):
    """
    Genera un carnet digital en PDF con diseño profesional.
    """
    # Buscar el logo automáticamente si no se pasa ruta
    if ruta_logo is None:
        posible_logo = os.path.join(os.path.dirname(__file__), '..', 'logo_umg.png')
        if os.path.exists(posible_logo):
            ruta_logo = posible_logo

    pdf = FPDF(orientation='L', unit='mm', format='A4')
    pdf.add_page()
    pdf.set_auto_page_break(auto=False)

    margen_x = 15
    margen_y = 15
    tarjeta_w = 267
    tarjeta_h = 180

    pdf.set_fill_color(245, 245, 250)
    pdf.rect(margen_x, margen_y, tarjeta_w, tarjeta_h, 'F')

    pdf.set_fill_color(0, 51, 102)
    pdf.rect(margen_x, margen_y, tarjeta_w, 35, 'F')

    # Logo UMG con transparencia conservada
    if ruta_logo and os.path.exists(ruta_logo):
        try:
            img = Image.open(ruta_logo)
            # NO convertir a RGB; mantener RGBA si tiene transparencia
            ancho_mm_logo = 25
            ancho_px_logo = int(ancho_mm_logo * 300 / 25.4)
            proporcion = img.height / img.width
            alto_px_logo = int(ancho_px_logo * proporcion)
            img = img.resize((ancho_px_logo, alto_px_logo), Image.LANCZOS)
            temp_logo = "temp_logo_umg_alta.png"
            img.save(temp_logo, dpi=(300, 300))  # PNG preserva transparencia
            pdf.image(temp_logo, x=margen_x + 6, y=margen_y + 6, w=ancho_mm_logo)
            os.remove(temp_logo)
        except Exception as e:
            pdf.set_font('Arial', 'B', 14)
            pdf.set_text_color(255, 255, 255)
            pdf.set_xy(margen_x + 6, margen_y + 10)
            pdf.cell(25, 8, 'UMG', align='C')
    else:
        pdf.set_font('Arial', 'B', 14)
        pdf.set_text_color(255, 255, 255)
        pdf.set_xy(margen_x + 6, margen_y + 10)
        pdf.cell(25, 8, 'UMG', align='C')

    # ... resto del código igual (sin cambios desde la última versión)

    # Título universidad en banda azul
    pdf.set_font('Arial', 'B', 20)
    pdf.set_text_color(255, 255, 255)
    pdf.set_xy(margen_x + 35, margen_y + 4)
    pdf.cell(tarjeta_w - 40, 10, 'UNIVERSIDAD MARIANO GALVEZ', align='C')
    pdf.set_font('Arial', 'I', 10)
    pdf.set_xy(margen_x + 35, margen_y + 14)
    pdf.cell(tarjeta_w - 40, 6, 'Sede Boca del Monte', align='C')
    pdf.set_font('Arial', '', 10)
    pdf.set_xy(margen_x + 35, margen_y + 22)
    pdf.cell(tarjeta_w - 40, 6, 'Registro Biométrico de Ingreso', align='C')

    # Línea dorada decorativa
    pdf.set_draw_color(212, 175, 55)
    pdf.set_line_width(0.8)
    pdf.line(margen_x + 10, margen_y + 37, margen_x + tarjeta_w - 10, margen_y + 37)

    # Foto del estudiante (sin cambios)
    if ruta_foto and os.path.exists(ruta_foto):
        try:
            img = Image.open(ruta_foto)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            ancho_mm = 35
            alto_mm = 40
            ancho_px = int(ancho_mm * 300 / 25.4)
            alto_px = int(alto_mm * 300 / 25.4)
            img = img.resize((ancho_px, alto_px), Image.LANCZOS)
            temp_foto = "temp_foto_alta.jpg"
            img.save(temp_foto, 'JPEG', quality=95, dpi=(300, 300))
            pdf.image(temp_foto, x=margen_x + tarjeta_w - 45, y=margen_y + 45, w=ancho_mm, h=alto_mm)
            if os.path.exists(temp_foto):
                os.remove(temp_foto)
        except Exception as e:
            pass

    # Datos del estudiante
    pdf.set_text_color(0, 0, 0)
    x_datos = margen_x + 20
    y_datos = margen_y + 50
    interlinea = 9

    def campo_pdf(etiqueta, valor, y_pos):
        pdf.set_font('Arial', 'B', 12)
        pdf.set_xy(x_datos, y_pos)
        pdf.cell(25, 7, etiqueta, align='R')
        pdf.set_font('Arial', '', 12)
        pdf.set_xy(x_datos + 28, y_pos)
        pdf.cell(100, 7, str(valor))

    campo_pdf("Carnet:", carnet, y_datos)
    campo_pdf("Nombre:", f"{datos.get('nombre', '')} {datos.get('apellido', '')}", y_datos + interlinea)
    campo_pdf("Teléfono:", datos.get('telefono', ''), y_datos + interlinea * 2)
    campo_pdf("Correo:", datos.get('correo', ''), y_datos + interlinea * 3)
    campo_pdf("Tipo:", datos.get('tipo', ''), y_datos + interlinea * 4)
    campo_pdf("Carrera:", datos.get('carrera', ''), y_datos + interlinea * 5)
    campo_pdf("Sección:", datos.get('seccion', ''), y_datos + interlinea * 6)

    # Código QR
    qr = qrcode.QRCode(box_size=6, border=1)
    qr.add_data(carnet)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white")
    qr_path = f"temp_qr_{carnet}.png"
    qr_img.save(qr_path)
    qr_x = margen_x + tarjeta_w - 50
    qr_y = margen_y + tarjeta_h - 55
    pdf.image(qr_path, x=qr_x, y=qr_y, w=35)
    if os.path.exists(qr_path):
        os.remove(qr_path)

    pdf.set_font('Arial', 'I', 7)
    pdf.set_text_color(100, 100, 100)
    pdf.set_xy(qr_x - 2, qr_y + 36)
    pdf.cell(39, 4, 'Escanear para verificar', align='C')

    # Firma digital
    pdf.set_text_color(0, 0, 0)
    pdf.set_font('Arial', 'B', 10)
    pdf.set_xy(margen_x + 25, margen_y + tarjeta_h - 25)
    pdf.cell(30, 6, 'Firma digital:', align='L')
    pdf.set_draw_color(0, 0, 0)
    pdf.set_line_width(0.3)
    pdf.line(margen_x + 55, margen_y + tarjeta_h - 20, margen_x + 110, margen_y + tarjeta_h - 20)

    # Pie institucional
    pdf.set_font('Arial', 'I', 7)
    pdf.set_text_color(100, 100, 100)
    pdf.set_xy(margen_x, margen_y + tarjeta_h - 8)
    pdf.cell(tarjeta_w, 4, 'Documento generado electrónicamente - Universidad Mariano Gálvez 2025', align='C')

    carpeta_pdfs = os.path.join(os.path.dirname(__file__), '..', 'pdfs')
    os.makedirs(carpeta_pdfs, exist_ok=True)
    pdf_path = os.path.join(carpeta_pdfs, f'ID_{carnet}.pdf')
    pdf.output(pdf_path)
    return pdf_path


def generar_pdf_asistencia(seccion, fecha, nombre_catedratico, estudiantes, ingresos):
    """Genera PDF oficial de asistencia (sin cambios)."""
    pdf = FPDF(orientation='P', unit='mm', format='A4')
    pdf.add_page()

    ruta_logo = os.path.join(os.path.dirname(__file__), '..', 'logo_umg.png')
    if os.path.exists(ruta_logo):
        pdf.image(ruta_logo, x=10, y=10, w=30)
    else:
        pdf.set_font('Arial', 'B', 14)
        pdf.set_xy(10, 10)
        pdf.cell(30, 10, 'UMG', border=1, align='C')

    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 10, 'UNIVERSIDAD MARIANO GALVEZ', ln=True, align='C')
    pdf.set_font('Arial', '', 10)
    pdf.cell(0, 6, 'Sede Boca del Monte', ln=True, align='C')
    pdf.ln(5)

    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 8, 'LISTADO OFICIAL DE ASISTENCIA', ln=True, align='C')
    pdf.ln(4)

    pdf.set_font('Arial', '', 10)
    pdf.cell(40, 6, 'Sección:', 1)
    pdf.cell(50, 6, seccion, 1, ln=True)
    pdf.cell(40, 6, 'Fecha:', 1)
    pdf.cell(50, 6, fecha, 1, ln=True)
    pdf.cell(40, 6, 'Catedrático:', 1)
    pdf.cell(50, 6, nombre_catedratico, 1, ln=True)
    pdf.ln(5)

    pdf.set_font('Arial', 'B', 9)
    pdf.cell(25, 7, 'Carnet', 1)
    pdf.cell(60, 7, 'Nombre completo', 1)
    pdf.cell(60, 7, 'Correo electrónico', 1)
    pdf.cell(35, 7, 'Estado', 1, ln=True)

    pdf.set_font('Arial', '', 9)
    for carnet, datos in estudiantes:
        nombre_completo = f"{datos['nombre']} {datos['apellido']}"
        correo = datos.get('correo', '')
        presente = carnet in ingresos
        estado = "Presente" if presente else "Ausente"
        pdf.cell(25, 7, carnet, 1)
        pdf.cell(60, 7, nombre_completo, 1)
        pdf.cell(60, 7, correo, 1)
        pdf.cell(35, 7, estado, 1, ln=True)

    pdf.ln(10)
    pdf.set_font('Arial', 'I', 9)
    pdf.cell(0, 7, 'Este documento es generado automáticamente y constituye un registro oficial.', ln=True, align='C')

    carpeta_pdfs = os.path.join(os.path.dirname(__file__), '..', 'pdfs')
    os.makedirs(carpeta_pdfs, exist_ok=True)
    pdf_path = os.path.join(carpeta_pdfs, f'Asistencia_{seccion}_{fecha}.pdf')
    pdf.output(pdf_path)
    return pdf_path