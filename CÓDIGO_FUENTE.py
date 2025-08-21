"""
CATWORKING - Proyecto integrador
Autores:
- Derek Moreno
- Eduardo Granja
- Sebastián Huiracocha
"""
#------------------------------------------------------------------------------------------------------------------------------------
#IMPORTACIONES IMPORTANTES ---> LIBRERIAS:
import tkinter as tk
from tkinter import simpledialog
import threading
import time
from PIL import Image, ImageTk
#------------------------------------------------------------------------------------------------------------------------------------
#Ventana raiz oculta
ventana_principal = tk.Tk()
ventana_principal.withdraw()
#------------------------------------------------------------------------------------------------------------------------------------
#Pedir filas y columnas
try:
    filas = simpledialog.askinteger("Config", "Ingrese número de filas:", minvalue=1, maxvalue=10, parent=ventana_principal)
    columnas = simpledialog.askinteger("Config", "Ingrese número de columnas:", minvalue=1, maxvalue=10, parent=ventana_principal)
except Exception as error:
    print("Error al ingresar datos:", error)
    ventana_principal.destroy()
    exit()
#------------------------------------------------------------------------------------------------------------------------------------
#Validacion y salida
if filas is None or columnas is None:
    ventana_principal.destroy()
    exit()
#------------------------------------------------------------------------------------------------------------------------------------
#Generacion de nombres de PCs
lista_pcs = []
contador = 1
for _ in range(filas):
    fila_actual = []
    for _ in range(columnas):
        fila_actual.append(f"PC{contador}")
        contador += 1
    lista_pcs.append(fila_actual)
#------------------------------------------------------------------------------------------------------------------------------------
#Estado de cada PC tomando encuenta: 
#Algebra Booleana ... [ocupada, nombre, color, tiempo_restante]
estado_pcs = [
    [[False, lista_pcs[f][c], "green", 0] for c in range(columnas)]
    for f in range(filas)
]
#------------------------------------------------------------------------------------------------------------------------------------
#Contadores
total_reservas = 0
pcs_finalizadas = 0
tiempo_total = 0
monto_total = 0
#------------------------------------------------------------------------------------------------------------------------------------
#FUNCIONES IMPORTANTES
# 1ra Funcion ===> Muestra el monto total usado por espacio:
def mostrar_resumen():
    """ Muestra un resumen al finalizar todas las reservas """
    resumen = tk.Toplevel(ventana_principal)
    resumen.title("Resumen Final")
    resumen.geometry("350x300")
    resumen.configure(bg="white")

    tk.Label(resumen, text="RESUMEN FINAL", font=("Arial", 16, "bold"), bg="white").pack(pady=10)
    tk.Label(resumen, text=f"Total de PCs utilizadas: {total_reservas}", font=("Arial", 14), bg="white").pack(pady=5)
    tk.Label(resumen, text=f"Filas: {filas}", font=("Arial", 12), bg="white").pack()
    tk.Label(resumen, text=f"Columnas: {columnas}", font=("Arial", 12), bg="white").pack()
    tk.Label(resumen, text=f"Suma filas + columnas: {filas + columnas}", font=("Arial", 12), bg="white").pack(pady=5)
    tk.Label(resumen, text=f"Tiempo total usado: {tiempo_total} segundos", font=("Arial", 12), bg="white").pack(pady=5)
    tk.Label(resumen, text=f"Monto total recaudado: ${monto_total}", font=("Arial", 12), bg="white").pack(pady=5)

    tk.Button(resumen, text="Cerrar Todo", command=ventana_principal.destroy,
              bg="red", fg="white", font=("Arial", 12, "bold")).pack(pady=10)
#------------------------------------------------------------------------------------------------------------------------------------
# 2da Funcion ===> Cierra el splash y abre las ventanas:
def cerrar_splash(splash):
    splash.destroy()
    abrir_ventanas()

def mostrar_splash():
    """ Muestra logo inicial """
    splash = tk.Toplevel(ventana_principal)
    splash.overrideredirect(True)
    splash.configure(bg="white")

    try:
        logo = Image.open(r"C:\Users\Derito\Desktop\proyecto_PPY\CATWORKING_logo.png") #Cambiar la ruta, para el logo principal
        max_ancho, max_alto = 400, 300
        ancho, alto = logo.size
        escala = min(max_ancho / ancho, max_alto / alto, 1)
        logo = logo.resize((int(ancho * escala), int(alto * escala)), Image.Resampling.LANCZOS)

        logo_tk = ImageTk.PhotoImage(logo)
        splash.geometry(f"{logo_tk.width()}x{logo_tk.height()}+{(splash.winfo_screenwidth()//2)-(logo_tk.width()//2)}+{(splash.winfo_screenheight()//2)-(logo_tk.height()//2)}")

        etiqueta = tk.Label(splash, image=logo_tk, bg="white")
        etiqueta.pack()
        splash.image = logo_tk
    except:
        tk.Label(splash, text="Logo no encontrado", font=("Arial", 20), bg="white").pack(pady=20)
        splash.geometry("400x200")

    splash.after(3000, lambda: cerrar_splash(splash))
#------------------------------------------------------------------------------------------------------------------------------------
# 3ra Funcion ===> Temporizador para cada PC:
def temporizador(boton_usuario, boton_admin, fila, col, tiempo_total):
    """ Maneja el conteo de tiempo de cada PC """
    estado_pcs[fila][col][2] = "red"
    estado_pcs[fila][col][3] = tiempo_total

    while estado_pcs[fila][col][3] > 0:
        tiempo_restante = estado_pcs[fila][col][3]
        nombre = estado_pcs[fila][col][1]
        texto = f"{nombre}\n{tiempo_restante}s"

        def actualizar_ui():
            if tiempo_restante <= 30:
                boton_usuario.config(text=texto, bg="yellow")
                boton_admin.config(text=texto, bg="yellow")
            else:
                boton_usuario.config(text=texto, bg="red")
                boton_admin.config(text=texto, bg="red")

        ventana_usuario.after(0, actualizar_ui)
        time.sleep(1)
        estado_pcs[fila][col][3] -= 1

    def resetear_ui():
        global pcs_finalizadas
        estado_pcs[fila][col] = [False, lista_pcs[fila][col], "green", 0]
        boton_usuario.config(text=lista_pcs[fila][col], bg="green")
        boton_admin.config(text=lista_pcs[fila][col], bg="green")

        pcs_finalizadas += 1
        if pcs_finalizadas == total_reservas:
            mostrar_resumen()

    ventana_usuario.after(0, resetear_ui)
#------------------------------------------------------------------------------------------------------------------------------------
# 4ta Funcion ===> Menu de seleccion de tiempo:
def elegir_tiempo():
    """ Menú de selección de tiempo """
    ventana_opciones = tk.Toplevel(ventana_principal)
    ventana_opciones.title("Seleccionar Tiempo")
    ventana_opciones.geometry("300x200")
    ventana_opciones.grab_set()

    seleccion = {"tiempo": None}

    def set_tiempo(t):
        seleccion["tiempo"] = t
        ventana_opciones.destroy()

    tk.Label(ventana_opciones, text="Elija un paquete de tiempo:", font=("Arial", 12)).pack(pady=10)
    tk.Button(ventana_opciones, text="1min - $1", command=lambda: set_tiempo(60), width=30).pack(pady=5)
    tk.Button(ventana_opciones, text="1min 30s - $2", command=lambda: set_tiempo(90), width=30).pack(pady=5)
    tk.Button(ventana_opciones, text="2min - $3", command=lambda: set_tiempo(120), width=30).pack(pady=5)

    ventana_opciones.wait_window()
    return seleccion["tiempo"]
#------------------------------------------------------------------------------------------------------------------------------------
# 5ta Funcion ===> Calcula el precio segun el tiempo:
def calcular_precio(tiempo):
    """ Calcula el costo según el tiempo """
    match tiempo:
        case 60:
            return 1
        case 90:
            return 2
        case 120:
            return 3
        case _:
            return 0
#------------------------------------------------------------------------------------------------------------------------------------
# 6ta Funcion ===> Reserva una con el nombre del usuario:
def reservar_pc(fila, col, boton_usuario, boton_admin):
    """ Reserva una PC para un usuario """
    if estado_pcs[fila][col][0]:
        return

    tiempo = elegir_tiempo()
    if not tiempo:
        return

    nombre = simpledialog.askstring("Reserva", "Ingrese su nombre:", parent=ventana_principal)
    if not nombre:
        return

    global total_reservas, tiempo_total, monto_total
    total_reservas += 1
    tiempo_total += tiempo
    monto_total += calcular_precio(tiempo)

    estado_pcs[fila][col] = [True, nombre, "red", tiempo]
    boton_usuario.config(text=f"{nombre}\n{tiempo}s", bg="red")
    boton_admin.config(text=f"{nombre}\n{tiempo}s", bg="red")

    hilo = threading.Thread(target=temporizador, args=(boton_usuario, boton_admin, fila, col, tiempo), daemon=True)
    hilo.start()
#------------------------------------------------------------------------------------------------------------------------------------
# 7ma Funcion ===> Abre las ventanas de usuario y del administrador:
def abrir_ventanas():
    """ Abre las ventanas de cliente y administración """
    global ventana_usuario, ventana_admin
    ventana_usuario = tk.Toplevel(ventana_principal)
    ventana_usuario.title("Cliente - Selección de PC")
    ventana_admin = tk.Toplevel(ventana_principal)
    ventana_admin.title("Administración")
    ventana_admin.configure(bg="gray") #CAMBIO DE COLOR PARA EL ADMINISTRADOR

    marco_usuario = tk.Frame(ventana_usuario)
    marco_usuario.pack(padx=10, pady=10)
    marco_admin = tk.Frame(ventana_admin, bg="gray") #CAMBIO DE COLOR PARA EL ADMINISTRADOR
    marco_admin.pack(padx=10, pady=10)

    for f in range(filas):
        for c in range(columnas):
            boton_usuario = tk.Button(marco_usuario, text=lista_pcs[f][c], width=12, height=4, bg="green", font=("Arial", 16, "bold"))
            boton_usuario.grid(row=f, column=c, padx=5, pady=5)
            # Cambio de color en las letras del boton del administrador, cambio con fg
            boton_admin = tk.Button(marco_admin, text=lista_pcs[f][c], width=12, height=4, bg="green", fg = "black", font=("Arial", 16, "bold"), command=lambda: None)
            boton_admin.grid(row=f, column=c, padx=5, pady=5)                                         #state="disabled  ---> opcional si no quieres que sea clicleable remplaza por el fg

            boton_usuario.config(command=lambda ff=f, cc=c, bu=boton_usuario, ba=boton_admin: reservar_pc(ff, cc, bu, ba))

    tk.Button(marco_admin, text="Cerrar Programa", bg="red", fg="white", font=("Arial", 14, "bold"),
              command=ventana_principal.destroy).grid(row=filas, column=0, columnspan=columnas, pady=10)

    ventana_usuario.protocol("WM_DELETE_WINDOW", ventana_principal.destroy)
    ventana_admin.protocol("WM_DELETE_WINDOW", ventana_principal.destroy)
#------------------------------------------------------------------------------------------------------------------------------------
#Inicio del programa
mostrar_splash()
ventana_principal.mainloop()
