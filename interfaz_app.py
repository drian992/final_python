import tkinter as tk
from tkinter import ttk, messagebox
from activo_model import Activo
from utils_csv import exportar_inventario_csv

class InterfazApp:
    """
    Clase principal de la Interfaz Gráfica de Usuario (GUI) basada en Tkinter.
    Administra las ventanas, pestañas y eventos del sistema de inventario.
    """
    def __init__(self, root):
        """
        Inicializa la ventana principal y configura los componentes de la interfaz.
        :param root: Objeto root de Tkinter.
        """
        self.root = root
        self.root.title("SistemaInventario - Gestión de Ventas y Compras")
        self.root.geometry("1000x600")

        # Configuración de Pestañas (Tabs)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)

        self.tab_inventario = ttk.Frame(self.notebook)
        self.tab_ventas = ttk.Frame(self.notebook)
        self.tab_compras = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_inventario, text="Inventario")
        self.notebook.add(self.tab_ventas, text="Ventas")
        self.notebook.add(self.tab_compras, text="Compras")

        # Configuración de Estilos (Styles)
        self.style = ttk.Style()
        self.style.theme_use('clam') # 'clam' permite modificar colores de fondo de botones
        
        # Estilos personalizados para botones
        self.style.configure('Green.TButton', background='green', foreground='white')
        self.style.map('Green.TButton', background=[('active', 'dark green')])
        
        self.style.configure('Yellow.TButton', background='yellow', foreground='black')
        self.style.map('Yellow.TButton', background=[('active', 'gold')])
        
        self.style.configure('Red.TButton', background='red', foreground='white')
        self.style.map('Red.TButton', background=[('active', 'dark red')])

        # Inicializar contenido de las pestañas
        self.setup_inventario_tab()
        self.setup_ventas_tab()
        self.setup_compras_tab()

    def setup_inventario_tab(self):
        """
        Configura la pestaña de Inventario.
        Incluye el buscador, la tabla de activos y los botones de acción CRUD.
        """
        # --- Buscador ---
        search_frame = ttk.LabelFrame(self.tab_inventario, text="Buscador")
        search_frame.pack(fill='x', padx=5, pady=5)
        
        ttk.Label(search_frame, text="Nombre:").pack(side='left', padx=5)
        self.search_nombre_entry = ttk.Entry(search_frame)
        self.search_nombre_entry.pack(side='left', padx=5)
        
        ttk.Label(search_frame, text="Categoría:").pack(side='left', padx=5)
        self.search_categoria_entry = ttk.Entry(search_frame)
        self.search_categoria_entry.pack(side='left', padx=5)
        
        ttk.Button(search_frame, text="Buscar", command=self.filtrar_activos).pack(side='left', padx=5)
        ttk.Button(search_frame, text="Limpiar", command=self.limpiar_busqueda).pack(side='left', padx=5)

        # --- Botones de Control ---
        control_frame = ttk.Frame(self.tab_inventario)
        control_frame.pack(fill='x', padx=5, pady=5)

        ttk.Button(control_frame, text="Actualizar Lista", command=self.cargar_activos).pack(side='left', padx=5)
        ttk.Button(control_frame, text="Nuevo Activo", command=self.mostrar_dialogo_nuevo, style='Green.TButton').pack(side='left', padx=5)
        ttk.Button(control_frame, text="Editar Activo", command=self.editar_seleccionado, style='Yellow.TButton').pack(side='left', padx=5)
        ttk.Button(control_frame, text="Eliminar Activo", command=self.eliminar_seleccionado, style='Red.TButton').pack(side='left', padx=5)
        ttk.Button(control_frame, text="Exportar a CSV", command=self.exportar_csv).pack(side='left', padx=5)

        # --- Tabla (Treeview) y Scrollbar ---
        tree_frame = ttk.Frame(self.tab_inventario)
        tree_frame.pack(fill='both', expand=True, padx=5, pady=5)

        # Scrollbar vertical a la derecha
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical")
        scrollbar.pack(side='right', fill='y')

        columns = ('ID', 'Nombre', 'Descripción', 'Cantidad', 'Precio Compra', 'Precio Venta', 'Categoría')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', yscrollcommand=scrollbar.set)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)

        self.tree.pack(side='left', fill='both', expand=True)
        scrollbar.config(command=self.tree.yview)
        
        # Evento doble clic para ver detalles
        self.tree.bind("<Double-1>", self.on_double_click)

        self.cargar_activos()

    def setup_ventas_tab(self):
        """Configura la pestaña para registrar ventas (salidas de stock)."""
        frame = ttk.Frame(self.tab_ventas)
        frame.pack(padx=20, pady=20)

        ttk.Label(frame, text="ID del Activo:").grid(row=0, column=0, padx=5, pady=5)
        self.venta_id_entry = ttk.Entry(frame)
        self.venta_id_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Cantidad a Vender:").grid(row=1, column=0, padx=5, pady=5)
        self.venta_cantidad_entry = ttk.Entry(frame)
        self.venta_cantidad_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Button(frame, text="Registrar Venta", command=self.procesar_venta).grid(row=2, column=0, columnspan=2, pady=10)

    def setup_compras_tab(self):
        """Configura la pestaña para registrar compras (entradas de stock)."""
        frame = ttk.Frame(self.tab_compras)
        frame.pack(padx=20, pady=20)

        ttk.Label(frame, text="ID del Activo:").grid(row=0, column=0, padx=5, pady=5)
        self.compra_id_entry = ttk.Entry(frame)
        self.compra_id_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(frame, text="Cantidad a Comprar:").grid(row=1, column=0, padx=5, pady=5)
        self.compra_cantidad_entry = ttk.Entry(frame)
        self.compra_cantidad_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Button(frame, text="Registrar Compra", command=self.procesar_compra).grid(row=2, column=0, columnspan=2, pady=10)

    def cargar_activos(self):
        """Recarga los datos de la tabla Treeview desde la base de datos."""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        activos = Activo.obtener_todos()
        for activo in activos:
            self.tree.insert('', 'end', values=(
                activo.id,
                activo.nombre,
                activo.descripcion,
                activo.cantidad,
                activo.precio_compra,
                activo.precio_venta,
                activo.categoria
            ))
    
    def filtrar_activos(self):
        """Filtra los activos en la tabla según los criterios de búsqueda."""
        nombre = self.search_nombre_entry.get()
        categoria = self.search_categoria_entry.get()
        
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        activos = Activo.buscar_activos(nombre, categoria)
        for activo in activos:
            self.tree.insert('', 'end', values=(
                activo.id,
                activo.nombre,
                activo.descripcion,
                activo.cantidad,
                activo.precio_compra,
                activo.precio_venta,
                activo.categoria
            ))

    def limpiar_busqueda(self):
        """Limpia los campos de búsqueda y recarga todos los activos."""
        self.search_nombre_entry.delete(0, 'end')
        self.search_categoria_entry.delete(0, 'end')
        self.cargar_activos()

    def on_double_click(self, event):
        """Manejador del evento doble clic en una fila de la tabla."""
        item_id = self.tree.identify_row(event.y)
        if item_id:
            item = self.tree.item(item_id)
            activo_id = item['values'][0]
            activo = Activo.obtener_por_id(activo_id)
            if activo:
                self.mostrar_detalle_activo(activo)

    def mostrar_detalle_activo(self, activo):
        """Muestra una alerta de solo lectura con los detalles del activo."""
        mensaje = f"ID: {activo.id}\n" \
                  f"Nombre: {activo.nombre}\n" \
                  f"Descripción: {activo.descripcion}\n" \
                  f"Cantidad: {activo.cantidad}\n" \
                  f"Precio Compra: {activo.precio_compra}\n" \
                  f"Precio Venta: {activo.precio_venta}\n" \
                  f"Categoría: {activo.categoria}"
        messagebox.showinfo("Detalles del Activo", mensaje)

    def mostrar_dialogo_nuevo(self):
        """Abre el diálogo para crear un nuevo activo."""
        self.mostrar_dialogo_activo()

    def editar_seleccionado(self):
        """Abre el diálogo para editar el activo seleccionado."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione un activo para editar.")
            return

        item = self.tree.item(selected[0])
        valores = item['values']
        activo_id = valores[0]
        
        activo = Activo.obtener_por_id(activo_id)
        if activo:
            self.mostrar_dialogo_activo(activo)

    def eliminar_seleccionado(self):
        """Elimina el activo seleccionado tras confirmación."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Advertencia", "Seleccione un activo para eliminar.")
            return

        item = self.tree.item(selected[0])
        activo_id = item['values'][0]

        if messagebox.askyesno("Confirmar", "¿Está seguro de eliminar este activo?"):
            activo = Activo(id=activo_id)
            activo.eliminar()
            self.cargar_activos()
            messagebox.showinfo("Éxito", "Activo eliminado.")

    def exportar_csv(self):
        """Llama a la función de utilidad para exportar datos a CSV."""
        if exportar_inventario_csv():
            messagebox.showinfo("Éxito", "Inventario exportado a inventario.csv")
        else:
            messagebox.showerror("Error", "No se pudo exportar el inventario.")

    def procesar_venta(self):
        """Procesa la lógica de venta desde la pestaña Ventas."""
        try:
            id_activo = int(self.venta_id_entry.get())
            cantidad = int(self.venta_cantidad_entry.get())
            
            activo = Activo.obtener_por_id(id_activo)
            if not activo:
                messagebox.showerror("Error", "Activo no encontrado.")
                return

            activo.vender(cantidad)
            self.cargar_activos()
            self.venta_id_entry.delete(0, 'end')
            self.venta_cantidad_entry.delete(0, 'end')
            messagebox.showinfo("Éxito", "Venta registrada.")
        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un error: {e}")

    def procesar_compra(self):
        """Procesa la lógica de compra desde la pestaña Compras."""
        try:
            id_activo = int(self.compra_id_entry.get())
            cantidad = int(self.compra_cantidad_entry.get())

            activo = Activo.obtener_por_id(id_activo)
            if not activo:
                messagebox.showerror("Error", "Activo no encontrado.")
                return

            activo.comprar(cantidad)
            self.cargar_activos()
            self.compra_id_entry.delete(0, 'end')
            self.compra_cantidad_entry.delete(0, 'end')
            messagebox.showinfo("Éxito", "Compra registrada.")
        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un error: {e}")

    def mostrar_dialogo_activo(self, activo=None):
        """
        Muestra una ventana emergente para crear o editar un activo.
        
        :param activo: Objeto Activo a editar. Si es None, se asume creación de nuevo activo.
        """
        dialog = tk.Toplevel(self.root)
        dialog.title("Detalles del Activo")
        
        ttk.Label(dialog, text="Nombre:").grid(row=0, column=0, padx=5, pady=5)
        nombre_entry = ttk.Entry(dialog)
        nombre_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(dialog, text="Descripción:").grid(row=1, column=0, padx=5, pady=5)
        descripcion_entry = ttk.Entry(dialog)
        descripcion_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(dialog, text="Cantidad:").grid(row=2, column=0, padx=5, pady=5)
        cantidad_entry = ttk.Entry(dialog)
        cantidad_entry.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(dialog, text="Precio Compra:").grid(row=3, column=0, padx=5, pady=5)
        p_compra_entry = ttk.Entry(dialog)
        p_compra_entry.grid(row=3, column=1, padx=5, pady=5)

        ttk.Label(dialog, text="Precio Venta:").grid(row=4, column=0, padx=5, pady=5)
        p_venta_entry = ttk.Entry(dialog)
        p_venta_entry.grid(row=4, column=1, padx=5, pady=5)

        ttk.Label(dialog, text="Categoría:").grid(row=5, column=0, padx=5, pady=5)
        # Usar Combobox para sugerir categorías existentes
        categorias_existentes = Activo.obtener_categorias()
        categoria_entry = ttk.Combobox(dialog, values=categorias_existentes)
        categoria_entry.grid(row=5, column=1, padx=5, pady=5)

        # Pre-llenar campos si es edición
        if activo:
            nombre_entry.insert(0, activo.nombre)
            descripcion_entry.insert(0, activo.descripcion)
            cantidad_entry.insert(0, str(activo.cantidad))
            p_compra_entry.insert(0, str(activo.precio_compra))
            p_venta_entry.insert(0, str(activo.precio_venta))
            categoria_entry.set(activo.categoria)

        def guardar():
            try:
                nombre = nombre_entry.get()
                descripcion = descripcion_entry.get()
                cantidad = int(cantidad_entry.get())
                p_compra = float(p_compra_entry.get())
                p_venta = float(p_venta_entry.get())
                categoria = categoria_entry.get()

                if not nombre:
                    messagebox.showerror("Error", "El nombre es obligatorio")
                    return

                new_activo = Activo(
                    id=activo.id if activo else None,
                    nombre=nombre,
                    descripcion=descripcion,
                    cantidad=cantidad,
                    precio_compra=p_compra,
                    precio_venta=p_venta,
                    categoria=categoria
                )
                new_activo.guardar()
                
                if activo:
                    messagebox.showinfo("Éxito", "Activo actualizado correctamente.")
                else:
                    messagebox.showinfo("Éxito", "Activo creado correctamente.")
                
                self.cargar_activos()
                dialog.destroy()
            except ValueError:
                messagebox.showerror("Error", "Por favor ingrese valores numéricos válidos para cantidad y precios.")

        ttk.Button(dialog, text="Guardar", command=guardar).grid(row=6, column=0, columnspan=2, pady=10)
