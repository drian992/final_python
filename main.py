import tkinter as tk
from database_manager import DatabaseManager
from interfaz_app import InterfazApp

def main():
    """
    Punto de entrada principal de la aplicación.
    
    1. Inicializa la conexión y tablas de la base de datos.
    2. Crea la ventana raíz de Tkinter.
    3. Instancia la aplicación principal (InterfazApp).
    4. Inicia el bucle principal de eventos (mainloop).
    """
    # Inicializar base de datos (crea tablas si no existen)
    db = DatabaseManager()
    
    # Inicializar GUI
    root = tk.Tk()
    app = InterfazApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
