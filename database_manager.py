import sqlite3
import os

class DatabaseManager:
    """
    Clase responsable de gestionar la conexión y operaciones con la base de datos SQLite.
    Se encarga de crear las tablas, ejecutar consultas y manejar transacciones.
    """
    def __init__(self, db_name="sistema_inventario.db"):
        """
        Inicializa el administrador de la base de datos.
        :param db_name: Nombre del archivo de la base de datos (por defecto 'sistema_inventario.db').
        """
        self.db_name = db_name
        self.create_tables()

    def get_connection(self):
        """
        Establece y retorna una conexión a la base de datos SQLite.
        :return: Objeto de conexión sqlite3.
        """
        return sqlite3.connect(self.db_name)

    def create_tables(self):
        """
        Crea las tablas necesarias para el sistema si no existen.
        Define la estructura de la tabla 'activos' con sus campos.
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Tabla 'activos': Almacena la información de cada producto en el inventario.
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS activos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                descripcion TEXT,
                cantidad INTEGER DEFAULT 0,
                precio_compra REAL DEFAULT 0.0,
                precio_venta REAL DEFAULT 0.0,
                categoria TEXT
            )
        ''')
        
        conn.commit()
        conn.close()

    def execute_query(self, query, parameters=()):
        """
        Ejecuta una consulta SQL de modificación (INSERT, UPDATE, DELETE).
        :param query: Sentencia SQL a ejecutar.
        :param parameters: Tupla de parámetros para la sentencia SQL.
        :return: El ID de la última fila insertada (útil para INSERTs).
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(query, parameters)
            conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            print(f"Error executing query: {e}")
            raise
        finally:
            conn.close()

    def fetch_all(self, query, parameters=()):
        """
        Ejecuta una consulta SQL de selección y retorna todos los resultados.
        :param query: Sentencia SQL SELECT.
        :param parameters: Tupla de parámetros para la consulta.
        :return: Lista de tuplas con los resultados.
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(query, parameters)
            rows = cursor.fetchall()
            return rows
        except sqlite3.Error as e:
            print(f"Error fetching data: {e}")
            return []
        finally:
            conn.close()

    def fetch_one(self, query, parameters=()):
        """
        Ejecuta una consulta SQL de selección y retorna un solo resultado.
        :param query: Sentencia SQL SELECT.
        :param parameters: Tupla de parámetros para la consulta.
        :return: Una tupla con el resultado o None si no hay coincidencias.
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(query, parameters)
            row = cursor.fetchone()
            return row
        except sqlite3.Error as e:
            print(f"Error fetching data: {e}")
            return None
        finally:
            conn.close()
