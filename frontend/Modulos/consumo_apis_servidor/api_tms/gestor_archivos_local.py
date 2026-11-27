import os
import io
from PyPDF2 import PdfWriter, PdfReader
from PIL import Image

class GestorArchivosLocal:
    def __init__(self, ruta_raiz_red: str):
        self.ruta_raiz = ruta_raiz_red

    def procesar_y_guardar_directo(self, ruta_relativa_destino: str, rutas_locales: list) -> str:
        
        ruta_limpia = ruta_relativa_destino.lstrip("\\/")
        ruta_final = os.path.join(self.ruta_raiz, ruta_limpia)

        merger = PdfWriter()

        try:

            for ruta_local in rutas_locales:
                extension = os.path.splitext(ruta_local)[1].lower()
                
                # Leemos el archivo físico local
                with open(ruta_local, "rb") as f:
                    contenido = f.read()
                
                # Caso A: Es una imagen (JPG, PNG)  
                if extension in ['.jpg', '.jpeg', '.png', '.gif']:
                    imagen = Image.open(io.BytesIO(contenido))

                    if imagen.mode != 'RGB':
                        imagen = imagen.convert('RGB')

                    ANCHO_A4 = 692
                    ALTO_A4 = 1024
                    
                    if imagen.width > ANCHO_A4 or imagen.height > ALTO_A4:
                        ratio = min(ANCHO_A4 / imagen.width, ALTO_A4 / imagen.height)
                        nuevo_ancho = int(imagen.width * ratio)
                        nuevo_alto = int(imagen.height * ratio)
                        
                        imagen = imagen.resize((nuevo_ancho, nuevo_alto), Image.Resampling.LANCZOS)
                    
                    pdf_bytes = io.BytesIO()
                    imagen.save(pdf_bytes, format="PDF")
                    pdf_bytes.seek(0)
                    
                    merger.append(PdfReader(pdf_bytes))
                    
                # Caso B: Ya es un PDF
                elif extension == '.pdf':
                    merger.append(PdfReader(io.BytesIO(contenido)))
                    
                else:
                    raise ValueError(f"Formato de archivo no soportado: {ruta_local}")
 
            # 3. Creamos la carpeta en el servidor destino y guardamos
            directorio_destino = os.path.dirname(ruta_final)
            os.makedirs(directorio_destino, exist_ok=True)

            with open(ruta_final, "wb") as archivo_salida:
                merger.write(archivo_salida)

            return ruta_final

        except Exception as e:
            print(f"Error procesando archivos localmente: {e}")
            raise RuntimeError("Error interno al fusionar y guardar directamente")
        finally:
            merger.close()