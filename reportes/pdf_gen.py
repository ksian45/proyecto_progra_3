import os
from fpdf import FPDF
import qrcode
from PIL import Image

def generar_carnet_pdf(carnet, datos, ruta_foto=None, ruta_logo=None):
    pdf = FPDF(orientation='P', unit='mm', format='A4')
    pdf.add_page()

    # --- Logo UMG (izquierda) ---
    if ruta_logo and os.path.exists(ruta_logo):
        pdf.image(ruta_logo, x=10, y=10, w=30)
    else:
        pdf.set_font('Arial', 'B', 14)
        pdf.set_xy(10, 10)
        pdf.cell(30, 10, 'UMG', border=1, align='C')

    # --- Título ---
    pdf.set_font('Arial', 'B', 16)
    pdf.set_xy(50, 12)
    pdf.cell(110, 10, 'UNIVERSIDAD MARIANO GALVEZ', align='C')
    pdf.set_font('Arial', 'I', 10)
    pdf.set_xy(50, 22)
    pdf.cell(110, 6, 'Sede Boca del Monte', align='C')
    pdf.set_font('Arial', '', 10)
    pdf.set_xy(50, 28)
    pdf.cell(110, 6, 'Registro Biometrico de Ingreso', align='C')

    # --- Línea separadora ---
    pdf.set_line_width(0.5)                    # ← CORREGIDO
    pdf.line(10, 38, 200, 38)

    # --- Datos del estudiante ---
    pdf.set_font('Arial', 'B', 12)
    pdf.set_xy(10, 42)
    pdf.cell(60, 8, 'Carnet:', 'LTR')
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 8, carnet, 'LTR', ln=True)

    pdf.set_font('Arial', 'B', 12)
    pdf.set_x(10)
    pdf.cell(60, 8, 'Nombre:', 'LR')
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 8, f"{datos['nombre']} {datos['apellido']}", 'LR', ln=True)

    pdf.set_font('Arial', 'B', 12)
    pdf.set_x(10)
    pdf.cell(60, 8, 'Telefono:', 'LR')
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 8, datos.get('telefono', ''), 'LR', ln=True)

    pdf.set_font('Arial', 'B', 12)
    pdf.set_x(10)
    pdf.cell(60, 8, 'Correo UMG:', 'LR')
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 8, datos.get('correo', ''), 'LR', ln=True)

    pdf.set_font('Arial', 'B', 12)
    pdf.set_x(10)
    pdf.cell(60, 8, 'Tipo:', 'LR')
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 8, datos.get('tipo', ''), 'LR', ln=True)

    pdf.set_font('Arial', 'B', 12)
    pdf.set_x(10)
    pdf.cell(60, 8, 'Carrera:', 'LR')
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 8, datos.get('carrera', ''), 'LR', ln=True)

    pdf.set_font('Arial', 'B', 12)
    pdf.set_x(10)
    pdf.cell(60, 8, 'Seccion:', 'LBR')
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 8, datos.get('seccion', ''), 'LBR', ln=True)

    # --- Foto del estudiante (derecha) ---
        # --- Foto del estudiante (derecha) ---
    if ruta_foto and os.path.exists(ruta_foto):
        try:
            from PIL import Image as PILImage
            img = PILImage.open(ruta_foto)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            # Dimensiones deseadas en mm: 35 x 40
            # Convertir a píxeles asumiendo 150 DPI (1 pulgada = 25.4 mm)
            ancho_px = int(35 * 150 / 25.4)   # ≈ 207 píxeles
            alto_px = int(40 * 150 / 25.4)    # ≈ 236 píxeles
            img = img.resize((ancho_px, alto_px), PILImage.LANCZOS)
            temp_path = ruta_foto.replace('.jpg', '_temp.jpg')
            img.save(temp_path, 'JPEG', quality=95, dpi=(150, 150))
            pdf.image(temp_path, x=150, y=42, w=35, h=40)
            if os.path.exists(temp_path):
                os.remove(temp_path)
        except Exception as e:
            print(f"No se pudo agregar foto: {e}")

    # --- Código QR ---
    qr = qrcode.QRCode(box_size=4, border=2)
    qr.add_data(carnet)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white")
    qr_path = f"temp_qr_{carnet}.png"
    qr_img.save(qr_path)
    pdf.image(qr_path, x=150, y=95, w=35)
    if os.path.exists(qr_path):
        os.remove(qr_path)

    pdf.set_font('Arial', 'I', 8)
    pdf.set_xy(150, 130)
    pdf.cell(35, 5, 'Escanea para verificar', align='C')

    # --- Firma digital ---
    pdf.set_xy(10, 110)
    pdf.set_font('Arial', 'B', 10)
    pdf.cell(60, 6, 'Firma digital:', align='L')
    pdf.set_line_width(0.3)                     # ← CORREGIDO
    pdf.line(10, 118, 60, 118)

    # Guardar PDF
    carpeta_pdfs = os.path.join(os.path.dirname(__file__), '..', 'pdfs')
    if not os.path.exists(carpeta_pdfs):
        os.makedirs(carpeta_pdfs)
    pdf_path = os.path.join(carpeta_pdfs, f'ID_{carnet}.pdf')
    pdf.output(pdf_path)
    return pdf_path

def generar_pdf_asistencia(seccion, fecha, nombre_catedratico, estudiantes, ingresos):
    """
    Genera PDF oficial de asistencia.
    estudiantes: lista de tuplas (carnet, datos_dict)
    ingresos: set de carnets presentes
    Retorna: ruta del PDF o None si falla.
    """
    pdf = FPDF(orientation='P', unit='mm', format='A4')
    pdf.add_page()

    # Logo UMG
    ruta_logo = os.path.join(os.path.dirname(__file__), '..', 'logo_umg.png')
    if os.path.exists(ruta_logo):
        pdf.image(ruta_logo, x=10, y=10, w=30)
    else:
        pdf.set_font('Arial', 'B', 14)
        pdf.set_xy(10, 10)
        pdf.cell(30, 10, 'UMG', border=1, align='C')

    # Título
    pdf.set_font('Arial', 'B', 16)
    pdf.cell(0, 10, 'UNIVERSIDAD MARIANO GALVEZ', ln=True, align='C')
    pdf.set_font('Arial', '', 10)
    pdf.cell(0, 6, 'Sede Boca del Monte', ln=True, align='C')
    pdf.ln(5)

    # Detalles del reporte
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

    # Encabezado de tabla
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

    # Pie de página
    pdf.ln(10)
    pdf.set_font('Arial', 'I', 9)
    pdf.cell(0, 7, 'Este documento es generado automáticamente y constituye un registro oficial.', ln=True, align='C')

    # Guardar
    carpeta_pdfs = os.path.join(os.path.dirname(__file__), '..', 'pdfs')
    os.makedirs(carpeta_pdfs, exist_ok=True)
    pdf_path = os.path.join(carpeta_pdfs, f'Asistencia_{seccion}_{fecha}.pdf')
    pdf.output(pdf_path)
    return pdf_path