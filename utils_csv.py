import csv
from activo_model import Activo

def exportar_inventario_csv(nombre_archivo="inventario.csv"):
    """
    Exporta todos los datos del inventario actual a un archivo CSV.
    
    Recupera todos los activos de la base de datos y los escribe fila por fila
    en el archivo especificado. Incluye una cabecera con los nombres de las columnas.
    
    :param nombre_archivo: Ruta o nombre del archivo de salida (por defecto 'inventario.csv').
    :return: True si la exportación fue exitosa, False si ocurrió un error.
    """
    activos = Activo.obtener_todos()
    
    try:
        with open(nombre_archivo, mode='w', newline='', encoding='utf-8') as archivo_csv:
            writer = csv.writer(archivo_csv)
            # Escribir cabecera
            writer.writerow(["ID", "Nombre", "Descripción", "Cantidad", "Precio Compra", "Precio Venta", "Categoría"])
            
            # Escribir datos de cada activo
            for activo in activos:
                writer.writerow([
                    activo.id,
                    activo.nombre,
                    activo.descripcion,
                    activo.cantidad,
                    activo.precio_compra,
                    activo.precio_venta,
                    activo.categoria
                ])
        return True
    except Exception as e:
        print(f"Error al exportar a CSV: {e}")
        return False
