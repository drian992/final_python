from database_manager import DatabaseManager

class Activo:
    """
    Representa un activo (producto) en el inventario y contiene la lógica de negocio asociada.
    Maneja las operaciones CRUD y la lógica específica de compras y ventas.
    """
    def __init__(self, id=None, nombre="", descripcion="", cantidad=0, precio_compra=0.0, precio_venta=0.0, categoria=""):
        """
        Constructor de la clase Activo.
        :param id: Identificador único del activo en la base de datos (None si es nuevo).
        :param nombre: Nombre del activo.
        :param descripcion: Descripción detallada.
        :param cantidad: Cantidad actual en stock.
        :param precio_compra: Costo de adquisición.
        :param precio_venta: Precio de venta al público.
        :param categoria: Categoría a la que pertenece el activo.
        """
        self.id = id
        self.nombre = nombre
        self.descripcion = descripcion
        self.cantidad = cantidad
        self.precio_compra = precio_compra
        self.precio_venta = precio_venta
        self.categoria = categoria

    @staticmethod
    def _get_db():
        """
        Método auxiliar para obtener una instancia del administrador de base de datos.
        """
        return DatabaseManager()

    def guardar(self):
        """
        Guarda el estado actual del activo en la base de datos.
        Si el activo tiene un ID (ya existe), realiza un UPDATE.
        Si el ID es None (es nuevo), realiza un INSERT y asigna el nuevo ID.
        """
        db = self._get_db()
        if self.id is None:
            # Crear nuevo registro
            query = '''
                INSERT INTO activos (nombre, descripcion, cantidad, precio_compra, precio_venta, categoria)
                VALUES (?, ?, ?, ?, ?, ?)
            '''
            self.id = db.execute_query(query, (self.nombre, self.descripcion, self.cantidad, self.precio_compra, self.precio_venta, self.categoria))
        else:
            # Actualizar registro existente
            query = '''
                UPDATE activos
                SET nombre = ?, descripcion = ?, cantidad = ?, precio_compra = ?, precio_venta = ?, categoria = ?
                WHERE id = ?
            '''
            db.execute_query(query, (self.nombre, self.descripcion, self.cantidad, self.precio_compra, self.precio_venta, self.categoria, self.id))

    @classmethod
    def obtener_todos(cls):
        """
        Recupera todos los activos de la base de datos.
        :return: Lista de objetos Activo.
        """
        db = cls._get_db()
        rows = db.fetch_all("SELECT * FROM activos")
        activos = []
        for row in rows:
            # Orden de columnas: id, nombre, descripcion, cantidad, precio_compra, precio_venta, categoria
            activos.append(cls(id=row[0], nombre=row[1], descripcion=row[2], cantidad=row[3], 
                               precio_compra=row[4], precio_venta=row[5], categoria=row[6]))
        return activos

    @classmethod
    def obtener_por_id(cls, id):
        """
        Busca un activo específico por su ID.
        :param id: ID del activo a buscar.
        :return: Objeto Activo si se encuentra, None en caso contrario.
        """
        db = cls._get_db()
        row = db.fetch_one("SELECT * FROM activos WHERE id = ?", (id,))
        if row:
            return cls(id=row[0], nombre=row[1], descripcion=row[2], cantidad=row[3], 
                       precio_compra=row[4], precio_venta=row[5], categoria=row[6])
        return None

    @classmethod
    def buscar_activos(cls, nombre="", categoria=""):
        """
        Filtra activos basándose en nombre y categoría.
        :param nombre: Subcadena a buscar en el nombre del activo.
        :param categoria: Subcadena a buscar en la categoría.
        :return: Lista de objetos Activo que coinciden con los filtros.
        """
        db = cls._get_db()
        query = "SELECT * FROM activos WHERE 1=1"
        params = []
        
        if nombre:
            query += " AND nombre LIKE ?"
            params.append(f"%{nombre}%")
        
        if categoria:
            query += " AND categoria LIKE ?"
            params.append(f"%{categoria}%")
            
        rows = db.fetch_all(query, tuple(params))
        activos = []
        for row in rows:
            activos.append(cls(id=row[0], nombre=row[1], descripcion=row[2], cantidad=row[3], 
                               precio_compra=row[4], precio_venta=row[5], categoria=row[6]))
        return activos

    @classmethod
    def obtener_categorias(cls):
        """
        Obtiene una lista de todas las categorías únicas existentes en la base de datos.
        :return: Lista de strings con los nombres de las categorías.
        """
        db = cls._get_db()
        rows = db.fetch_all("SELECT DISTINCT categoria FROM activos WHERE categoria IS NOT NULL AND categoria != '' ORDER BY categoria ASC")
        return [row[0] for row in rows]

    def eliminar(self):
        """
        Elimina el activo actual de la base de datos.
        """
        if self.id:
            db = self._get_db()
            db.execute_query("DELETE FROM activos WHERE id = ?", (self.id,))

    def comprar(self, cantidad):
        """
        Lógica de Compra: Aumenta el stock del activo.
        :param cantidad: Cantidad a agregar al inventario.
        :raise ValueError: Si la cantidad no es positiva.
        """
        if cantidad > 0:
            self.cantidad += cantidad
            self.guardar()
        else:
             raise ValueError("La cantidad de compra debe ser positiva.")

    def vender(self, cantidad):
        """
        Lógica de Venta: Disminuye el stock del activo si hay suficiente disponible.
        :param cantidad: Cantidad a retirar del inventario.
        :raise ValueError: Si la cantidad no es positiva o si no hay suficiente stock.
        """
        if cantidad > 0:
            if self.cantidad >= cantidad:
                self.cantidad -= cantidad
                self.guardar()
            else:
                raise ValueError("Stock insuficiente para realizar la venta.")
        else:
             raise ValueError("La cantidad de venta debe ser positiva.")
