# ─────────────────────────────────────────────────────────────────────────────
#  IMPORTACIONES
# ─────────────────────────────────────────────────────────────────────────────

import tkinter as tk                          # Librería estándar de Python para crear interfaces gráficas
from tkinter import messagebox                # Módulo de tkinter para mostrar cuadros de diálogo emergentes
import random                                 # Módulo para generar números aleatorios (golpes críticos, equipos)
import os                                     # Módulo para operaciones del sistema de archivos (rutas, existencia)

try:                                          # Intenta importar Pillow; si no está instalado usa fallback
    from PIL import Image, ImageTk, ImageDraw # PIL: abre, convierte y redimensiona imágenes; ImageDraw dibuja
    PIL_DISPONIBLE = True                     # Marca que Pillow está disponible para cargar imágenes reales
except ImportError:                           # Si Pillow no está instalado, captura el error sin detener el programa
    PIL_DISPONIBLE = False                    # Marca que no hay Pillow; se usarán placeholders de color sólido

try:                                          # Intenta importar pygame para reproducción de audio
    import pygame                             # pygame: librería multimedia con soporte para audio MP3/OGG
    pygame.mixer.init()                       # Inicializa el subsistema de mezcla de audio de pygame
    PYGAME_DISPONIBLE = True                  # Marca que pygame está listo para reproducir música
except ImportError:                           # Si pygame no está instalado, el juego corre sin música
    PYGAME_DISPONIBLE = False                 # Marca que no hay pygame; los métodos de música serán silenciosos


# ─────────────────────────────────────────────────────────────────────────────
#  SECCIÓN 1: CONSTANTES GLOBALES
# ─────────────────────────────────────────────────────────────────────────────

COLOR_FONDO    = "#0d0d1a"    # Color de fondo principal de todas las pantallas (azul muy oscuro)
COLOR_PANEL    = "#1a1a2e"    # Color de fondo para paneles secundarios (azul oscuro medio)
COLOR_PANEL2   = "#16213e"    # Color de fondo alternativo para sub-paneles (azul oscuro más frío)
COLOR_ACENTO   = "#e94560"    # Color de acento/resaltado principal (rojo rosado vibrante)
COLOR_TEXTO    = "#eaeaea"    # Color de texto principal (blanco suave)
COLOR_DIM      = "#666680"    # Color para texto apagado o elementos deshabilitados (gris azulado)
COLOR_VERDE    = "#4ecca3"    # Color para HP alto o estado vivo (verde menta)
COLOR_AMARILLO = "#f5a623"    # Color para HP medio (naranja-amarillo)
COLOR_ROJO     = "#e94560"    # Color para HP bajo o KO (mismo rojo que el acento)
COLOR_ORO      = "#ffd700"    # Color para puntaje y elementos destacados especiales (dorado)

F_TITULO  = ("Courier New", 20, "bold")   # Fuente grande para títulos principales de pantalla
F_GRANDE  = ("Courier New", 13, "bold")   # Fuente mediana-grande para encabezados de sección
F_NORMAL  = ("Courier New", 10)           # Fuente estándar para texto general y etiquetas
F_MINI    = ("Courier New", 8)            # Fuente pequeña para estadísticas y texto secundario

PROB_CRITICO = 0.02           # Probabilidad de golpe crítico del jugador: 2% por ataque

ARCHIVO_MUSICA = "musica_combate.mp3"     # Nombre del archivo de música de fondo durante el combate

AVATARES = [                              # Lista de tuplas (nombre, archivo) con los avatares disponibles
    ("Avatar1", "Avatar1.png"),           # Primer avatar: nombre de display y archivo de imagen
    ("Avatar2", "Avatar2.png"),           # Segundo avatar: nombre de display y archivo de imagen
    ("Avatar3", "Avatar3.png"),           # Tercer avatar: nombre de display y archivo de imagen
]

UBICACIONES = [                           # Lista de diccionarios con la configuración de cada nivel/hollow
    {
        "nombre":        "La Casa del Parque",               # Nombre visible de la ubicación en el mapa
        "descripcion":   "Un Show Más — El hogar de Mordecai y Rigby",  # Descripción corta del lugar
        "hollow":        "Mordecai",                         # Nombre del jefe enemigo (hollow) de esta ubicación
        "img_escenario": "casa_del_parque.jpg",              # Archivo de imagen del fondo del escenario
        "img_hollow":    "mordecai.png",                     # Archivo de imagen del hollow enemigo
        "emoji":         "🏠",                               # Emoji representativo de la ubicación
    },
    {
        "nombre":        "South Park",                       # Nombre visible de la segunda ubicación
        "descripcion":   "El caótico pueblo de Colorado",   # Descripción del segundo escenario
        "hollow":        "Ash Ketchum",                      # Jefe enemigo del segundo nivel
        "img_escenario": "south_park.jpg",                   # Fondo del segundo escenario
        "img_hollow":    "ash_ketchum.png",                  # Imagen del segundo hollow
        "emoji":         "❄️",                               # Emoji del segundo nivel
    },
    {
        "nombre":        "El Crustáceo Cascarudo",           # Nombre visible del tercer escenario
        "descripcion":   "Bob Esponja — La burger más famosa del océano",  # Descripción del tercer nivel
        "hollow":        "Plankton",                         # Jefe enemigo del tercer nivel
        "img_escenario": "crustaceo_cascarudo.jpg",          # Fondo del tercer escenario
        "img_hollow":    "plankton.png",                     # Imagen del tercer hollow
        "emoji":         "🦀",                               # Emoji del tercer nivel
    },
    {
        "nombre":        "Erdtree — Elden Ring",             # Nombre visible del cuarto escenario
        "descripcion":   "Bajo el resplandor dorado del árbol eterno",  # Descripción del cuarto nivel
        "hollow":        "Kratos",                           # Jefe enemigo del cuarto nivel
        "img_escenario": "erdtree.jpg",                      # Fondo del cuarto escenario
        "img_hollow":    "kratos.png",                       # Imagen del cuarto hollow
        "emoji":         "🌳",                               # Emoji del cuarto nivel
    },
    {
        "nombre":        "Destello",                         # Nombre visible del quinto y último escenario
        "descripcion":   "Hollow Knight — Reino de las mariposas eternas",  # Descripción del nivel final
        "hollow":        "The Radiance",                     # Jefe final del juego
        "img_escenario": "destello.png",                     # Fondo del escenario final
        "img_hollow":    "the_radiance.png",                 # Imagen del hollow final
        "emoji":         "☀️",                               # Emoji del nivel final
    },
]

COLORES_PLACEHOLDER = [          # Paleta de colores para los rectángulos placeholder cuando no hay imagen
    "#2d6a4f", "#1d3557", "#6d2b3d", "#3d405b", "#81b29a",   # Cinco colores de la primera fila
    "#f4a261", "#e76f51", "#264653", "#2a9d8f", "#e9c46a",   # Cinco colores de la segunda fila
    "#8338ec", "#3a86ff", "#fb5607", "#ffbe0b", "#06d6a0",   # Cinco colores de la tercera fila
]


# ─────────────────────────────────────────────────────────────────────────────
#  SECCIÓN 2: UTILIDADES DE IMÁGENES
# ─────────────────────────────────────────────────────────────────────────────

def _ruta(carpeta, archivo):
    """Construye la ruta completa a un archivo de imagen dentro de la carpeta Imagenes/."""
    return os.path.join("Imagenes", carpeta, archivo)   # Une "Imagenes", la subcarpeta y el nombre del archivo


def _placeholder_tk(ancho, alto, color, texto, texto2=""):
    """
    Crea una imagen de reemplazo (placeholder) cuando no existe el archivo real.
    Si PIL está disponible dibuja un rectángulo coloreado con texto; si no, un PhotoImage vacío.
    """
    if PIL_DISPONIBLE:                                    # Si Pillow está instalado, genera imagen real
        img = Image.new("RGB", (ancho, alto), color)      # Crea imagen RGB del tamaño indicado con color de fondo
        draw = ImageDraw.Draw(img)                        # Crea objeto de dibujo sobre la imagen
        draw.rectangle([0, 0, ancho - 1, alto - 1],      # Dibuja un borde rectangular fino alrededor de la imagen
                       outline="#ffffff33", width=1)      # Borde blanco semitransparente de 1 píxel de grosor
        draw.text((ancho // 2, alto // 2 - 8), texto,    # Dibuja el texto principal centrado en la imagen
                  fill="#ffffffcc", anchor="mm")          # Color blanco semitransparente, anclado al centro exacto
        if texto2:                                        # Si hay un segundo texto opcional, lo dibuja debajo
            draw.text((ancho // 2, alto // 2 + 10), texto2,  # Segundo texto desplazado 10 px hacia abajo
                      fill="#ffffff88", anchor="mm")      # Más transparente que el texto principal
        return ImageTk.PhotoImage(img)                    # Convierte la imagen PIL a formato compatible con tkinter
    else:                                                 # Si no hay Pillow, crea un PhotoImage mínimo vacío
        img = tk.PhotoImage(width=ancho, height=alto)     # PhotoImage nativo de tkinter sin color real
        return img                                        # Devuelve el placeholder vacío


def cargar_imagen(carpeta, archivo, ancho, alto, texto_placeholder="?", color_idx=0):
    """
    Intenta cargar una imagen real desde disco y redimensionarla al tamaño indicado.
    Si el archivo no existe o falla la carga, devuelve un placeholder coloreado.
    """
    ruta  = _ruta(carpeta, archivo)                              # Construye la ruta completa al archivo de imagen
    color = COLORES_PLACEHOLDER[color_idx % len(COLORES_PLACEHOLDER)]  # Selecciona color cíclico de la paleta

    if PIL_DISPONIBLE and os.path.exists(ruta):                  # Solo intenta cargar si PIL existe y el archivo también
        try:                                                     # Intenta abrir y redimensionar la imagen
            img = Image.open(ruta).convert("RGBA")               # Abre la imagen y convierte a RGBA con transparencia
            img = img.resize((ancho, alto), Image.LANCZOS)       # Redimensiona con filtro Lanczos de alta calidad
            return ImageTk.PhotoImage(img)                       # Devuelve la imagen lista para tkinter
        except Exception:                                        # Si cualquier error ocurre al cargar la imagen
            pass                                                 # Cae al return de placeholder sin detener el programa

    return _placeholder_tk(ancho, alto, color, texto_placeholder)  # Devuelve placeholder si no se pudo cargar


# ─────────────────────────────────────────────────────────────────────────────
#  SECCIÓN 3: CLASE PERSONAJE
# ─────────────────────────────────────────────────────────────────────────────

class Personaje:
    """Representa un personaje del juego con sus atributos de combate y estado actual."""

    def __init__(self, nombre, rol, hp, atk, defensa, img_archivo, indice):
        """Inicializa el personaje con todos sus atributos de combate y estado inicial."""
        self.nombre      = nombre        # Nombre visible del personaje (ej: "Hollow Knight")
        self.rol         = rol           # Rol del personaje: "ataque", "defensa" o "balanceado"
        self.hp_max      = hp            # HP máximo del personaje (valor inicial y tope de restauración)
        self.hp          = hp            # HP actual del personaje (disminuye al recibir daño)
        self.atk         = atk           # Valor de ataque base (determina el daño que inflige al atacar)
        self.defensa     = defensa       # Valor de defensa base (reduce el daño recibido del enemigo)
        self.ko          = False         # Estado KO: True si el personaje fue derrotado en combate
        self.img_archivo = img_archivo   # Nombre del archivo de imagen del personaje (ej: "hollow_knight.png")
        self.indice      = indice        # Índice numérico en la lista global (para seleccionar color placeholder)

    def esta_vivo(self):
        """Retorna True si el personaje tiene HP mayor a 0 (aún puede combatir)."""
        return self.hp > 0              # Compara HP actual con 0; True significa que puede seguir combatiendo

    def calcular_danio(self, defensor, critico=False):
        """
        Calcula el daño neto que este personaje inflige al defensor.
        El daño mínimo es siempre 1 para evitar que la defensa lo anule completamente.
        Si es crítico, el daño final se duplica.
        """
        danio = self.atk - defensor.defensa   # Daño bruto: ataque propio menos la defensa del enemigo
        if danio < 1:                          # Garantiza que el daño nunca sea 0 ni negativo
            danio = 1                          # Daño mínimo de 1 punto aunque la defensa supere el ataque
        if critico:                            # Si el ataque resultó ser un golpe crítico
            danio *= 2                         # El daño se duplica (multiplicado por 2)
        return danio                           # Retorna el daño final calculado

    def recibir_danio(self, cantidad):
        """
        Resta la cantidad de daño al HP actual.
        Si el HP cae a 0 o menos, lo fija en 0 y marca el personaje como KO.
        """
        self.hp -= cantidad              # Descuenta el daño recibido del HP actual
        if self.hp <= 0:                 # Si el HP llegó a cero o quedó negativo
            self.hp = 0                  # Fija el HP en exactamente 0 (no puede ser negativo)
            self.ko = True               # Marca el personaje como eliminado del combate activo

    def restaurar(self):
        """Restaura el personaje a su HP máximo y limpia el estado KO para reutilizarlo."""
        self.hp  = self.hp_max           # Devuelve el HP al valor máximo original del personaje
        self.ko  = False                 # Limpia la bandera KO para que el personaje pueda combatir de nuevo

    def clonar(self):
        """Crea y retorna una copia independiente de este personaje con los mismos atributos base."""
        return Personaje(                # Crea una nueva instancia de Personaje con los mismos valores
            self.nombre, self.rol, self.hp_max,     # Copia nombre, rol y HP máximo
            self.atk, self.defensa, self.img_archivo, self.indice  # Copia ataque, defensa, imagen e índice
        )

    def __repr__(self):
        """Representación en string del personaje para depuración (muestra stats clave)."""
        return f"{self.nombre}(HP:{self.hp}/{self.hp_max} ATK:{self.atk} DEF:{self.defensa})"  # Formato legible


# ─────────────────────────────────────────────────────────────────────────────
#  SECCIÓN 4: CARGA DE PERSONAJES DESDE ARCHIVO (RECURSIVA)
# ─────────────────────────────────────────────────────────────────────────────

def _parsear_lineas(lineas, acumulado, indice_personaje):
    """
    Función recursiva que procesa la lista de líneas del archivo de personajes.
    Ignora líneas vacías y comentarios (#). Por cada línea válida crea un Personaje
    y lo agrega al acumulado. Caso base: lista vacía retorna el acumulado completo.
    """
    if not lineas:                                    # Caso base: no quedan más líneas por procesar
        return acumulado                              # Retorna la lista completa de personajes construida

    linea = lineas[0].strip()                         # Toma la primera línea y elimina espacios y saltos de línea

    if linea == "" or linea.startswith("#"):          # Si la línea está vacía o es un comentario con #
        return _parsear_lineas(lineas[1:], acumulado, indice_personaje)  # La omite y continúa con el resto

    partes   = linea.split(",")                       # Separa la línea en campos usando la coma como delimitador
    nombre   = partes[0].strip()                      # Campo 0: nombre del personaje (sin espacios extra)
    rol      = partes[1].strip()                      # Campo 1: rol (ataque / defensa / balanceado)
    hp       = int(partes[2].strip())                 # Campo 2: HP máximo convertido a entero
    defensa  = int(partes[3].strip())                 # Campo 3: valor de defensa convertido a entero
    atk      = int(partes[4].strip())                 # Campo 4: valor de ataque convertido a entero
    img_arch = partes[5].strip()                      # Campo 5: nombre del archivo de imagen del personaje

    p = Personaje(nombre, rol, hp, atk, defensa, img_arch, indice_personaje)  # Crea el objeto Personaje
    return _parsear_lineas(lineas[1:], acumulado + [p], indice_personaje + 1)  # Recursión añadiendo el nuevo personaje


def cargar_personajes():
    """
    Abre el archivo personajes.txt, lee todas las líneas y las pasa a _parsear_lineas.
    Retorna la lista completa de objetos Personaje listos para usar en el juego.
    """
    with open("personajes.txt", "r", encoding="utf-8") as f:  # Abre el archivo con codificación UTF-8
        lineas = f.readlines()                                  # Lee todas las líneas del archivo como lista
    return _parsear_lineas(lineas, [], 0)                       # Inicia el parseo recursivo desde índice 0


# ─────────────────────────────────────────────────────────────────────────────
#  SECCIÓN 5: FUNCIONES AUXILIARES RECURSIVAS (SIN CICLOS)
# ─────────────────────────────────────────────────────────────────────────────

def contar_vivos(lista, i=0, cuenta=0):
    """
    Cuenta recursivamente cuántos personajes de la lista tienen HP > 0.
    Parámetros: lista de personajes, índice actual i, acumulador cuenta.
    """
    if i >= len(lista):                                  # Caso base: índice fuera de rango, lista recorrida
        return cuenta                                    # Retorna el total de personajes vivos encontrados
    return contar_vivos(lista, i + 1,                   # Llamada recursiva avanzando un índice
                        cuenta + (1 if lista[i].esta_vivo() else 0))  # Suma 1 si está vivo, 0 si no


def primer_vivo(lista, i=0):
    """
    Retorna el primer personaje de la lista que esté vivo (HP > 0).
    Si no hay ninguno vivo retorna None. Búsqueda recursiva de izquierda a derecha.
    """
    if i >= len(lista):          # Caso base: se recorrió toda la lista sin encontrar ninguno vivo
        return None              # Retorna None indicando que no hay personajes vivos disponibles
    if lista[i].esta_vivo():     # Si el personaje en la posición actual está vivo
        return lista[i]          # Lo retorna inmediatamente (es el primer vivo encontrado)
    return primer_vivo(lista, i + 1)  # Si no está vivo, busca recursivamente en el siguiente elemento


def filtrar_vivos(lista, i=0, acc=None):
    """
    Retorna una nueva lista con solo los personajes vivos de la lista original.
    Construcción recursiva: acumula los vivos en acc sin modificar la lista original.
    """
    if acc is None:              # Inicializa el acumulador en la primera llamada (evita mutable default)
        acc = []                 # Lista vacía como base del acumulado
    if i >= len(lista):          # Caso base: todos los elementos fueron revisados
        return acc               # Retorna la lista filtrada solo con personajes vivos
    nuevo = acc + [lista[i]] if lista[i].esta_vivo() else acc  # Incluye en acc solo si está vivo
    return filtrar_vivos(lista, i + 1, nuevo)   # Recursión con el acumulado actualizado


def destruir_widgets(hijos, i=0):
    """
    Destruye recursivamente todos los widgets hijos de un contenedor.
    Se usa para limpiar frames antes de redibujarlos. Sin ciclos explícitos.
    """
    if i >= len(hijos):          # Caso base: no quedan más widgets por destruir
        return                   # Sale de la función sin hacer nada más
    hijos[i].destroy()           # Destruye el widget en la posición actual (lo elimina de la interfaz)
    destruir_widgets(hijos, i + 1)  # Recursión para destruir el siguiente widget de la lista


def insertar_en_log(widget, mensajes, i=0):
    """
    Inserta recursivamente cada mensaje de la lista en el widget Text de combate.
    Habilita el widget para escribir, inserta el texto, hace scroll al final y lo deshabilita.
    """
    if i >= len(mensajes):               # Caso base: todos los mensajes fueron insertados
        return                           # Sale de la función
    widget.config(state="normal")        # Habilita temporalmente el widget Text (normalmente está deshabilitado)
    widget.insert("end", mensajes[i] + "\n")  # Inserta el mensaje seguido de salto de línea al final del texto
    widget.see("end")                    # Hace scroll automático para mostrar el último mensaje insertado
    widget.config(state="disabled")      # Vuelve a deshabilitar el widget para evitar edición manual del usuario
    insertar_en_log(widget, mensajes, i + 1)  # Recursión para insertar el siguiente mensaje de la lista


# ─────────────────────────────────────────────────────────────────────────────
#  SECCIÓN 6: LÓGICA DE COMBATE
# ─────────────────────────────────────────────────────────────────────────────

def atacar_jugador(atacante, defensor):
    """
    Ejecuta el ataque del jugador: determina si es crítico (2% de probabilidad),
    calcula el daño con o sin crítico, aplica el daño al defensor y retorna el resultado.
    """
    critico = random.random() < PROB_CRITICO   # Genera número aleatorio 0.0-1.0; True si cae en el 2% crítico
    danio   = atacante.calcular_danio(defensor, critico)  # Calcula el daño considerando si hubo crítico
    defensor.recibir_danio(danio)              # Aplica el daño calculado al defensor reduciendo su HP
    return danio, critico                      # Retorna el daño infligido y si fue crítico (para el log)


def atacar_hollow(atacante, defensor):
    """
    Ejecuta el ataque del hollow (enemigo): sin posibilidad de golpe crítico.
    Calcula el daño normal, lo aplica al defensor y retorna el valor para el log.
    """
    danio = atacante.calcular_danio(defensor)  # Calcula daño estándar sin crítico (critico=False por defecto)
    defensor.recibir_danio(danio)              # Aplica el daño al personaje del jugador reduciendo su HP
    return danio                               # Retorna solo el daño (el hollow nunca tiene golpe crítico)


# ─────────────────────────────────────────────────────────────────────────────
#  SECCIÓN 7: APLICACIÓN TKINTER
# ─────────────────────────────────────────────────────────────────────────────

class EpicAdventureApp:
    """
    Clase principal que gestiona toda la interfaz gráfica del juego.
    Contiene las tres pantallas: Inicio, Mapa y Combate, y toda la lógica de navegación entre ellas.
    """

    def __init__(self, root):
        """
        Constructor: configura la ventana principal e inicializa todas las variables de estado del juego.
        También crea el contenedor maestro y lanza la pantalla de inicio.
        """
        self.root = root                                           # Guarda referencia a la ventana principal de tkinter
        self.root.title("Epic Adventure — Guardianes de las Historias")  # Título mostrado en la barra de la ventana
        self.root.configure(bg=COLOR_FONDO)                        # Aplica el color de fondo oscuro a la ventana
        self.root.resizable(True, True)                            # Permite redimensionar la ventana en ambas direcciones
        self.root.minsize(900, 620)                                # Tamaño mínimo para que la UI no se rompa

        self.todos_personajes   = cargar_personajes()              # Carga la lista completa de personajes desde el archivo
        self.nombre_jugador     = ""                               # Nombre del jugador, vacío hasta que lo ingrese
        self.avatar_elegido     = AVATARES[0]                      # Avatar por defecto: el primero de la lista
        self.equipo_jugador     = []                               # Lista de personajes seleccionados por el jugador
        self.ubicacion_actual   = 0                                # Índice del nivel actual en la lista UBICACIONES
        self.puntaje_jugador    = 0                                # Número de personajes capturados al hollow
        self.hollows_derrotados = []                               # Lista de nombres de hollows ya vencidos
        self.equipo_hollow      = []                               # Lista de personajes del equipo enemigo actual
        self.p_activo_j         = None                             # Personaje del jugador que combate en este momento
        self.p_activo_h         = None                             # Personaje del hollow que combate en este momento
        self.loc_actual         = None                             # Diccionario con datos de la ubicación en curso
        self._cache_imgs        = {}                               # Diccionario caché para evitar recargar imágenes

        self.contenedor = tk.Frame(self.root, bg=COLOR_FONDO)      # Frame maestro que ocupa toda la ventana
        self.contenedor.pack(fill="both", expand=True)             # Se expande para llenar toda la ventana principal

        self.mostrar_inicio()                                      # Lanza la primera pantalla: selección de nombre y equipo

    # ══════════════════════════════════════════════════════════════════════════
    #  PANTALLA 1 — INICIO
    # ══════════════════════════════════════════════════════════════════════════

    def mostrar_inicio(self):
        """
        Construye la pantalla de inicio con scroll vertical.
        Contiene: título, campo de nombre, selector de avatar, grilla de personajes y botones de acción.
        """
        self._limpiar()                                            # Elimina todos los widgets de la pantalla anterior

        canvas_scroll = tk.Canvas(self.contenedor, bg=COLOR_FONDO, highlightthickness=0)  # Canvas con contenido desplazable
        scrollbar     = tk.Scrollbar(self.contenedor, orient="vertical",                  # Barra de scroll vertical vinculada al canvas
                                     command=canvas_scroll.yview)
        canvas_scroll.configure(yscrollcommand=scrollbar.set)     # Sincroniza el canvas con la scrollbar
        scrollbar.pack(side="right", fill="y")                     # Coloca la scrollbar pegada al borde derecho
        canvas_scroll.pack(side="left", fill="both", expand=True)  # El canvas ocupa todo el espacio restante

        frame = tk.Frame(canvas_scroll, bg=COLOR_FONDO)            # Frame interior donde van todos los widgets de inicio
        ventana_id = canvas_scroll.create_window((0, 0), window=frame,  # Incrusta el frame dentro del canvas
                                                  anchor="nw", tags="frame")

        def _ajustar_scroll(event):                                # Se llama cuando el contenido del frame cambia de tamaño
            canvas_scroll.configure(scrollregion=canvas_scroll.bbox("all"))  # Actualiza el área desplazable del canvas

        def _ajustar_ancho(event):                                 # Se llama cuando el canvas cambia de ancho
            canvas_scroll.itemconfig(ventana_id, width=event.width)  # Ajusta el frame al ancho actual del canvas

        frame.bind("<Configure>", _ajustar_scroll)                 # Vincula el reajuste de scroll al cambio de tamaño del frame
        canvas_scroll.bind("<Configure>", _ajustar_ancho)          # Vincula el reajuste de ancho al cambio del canvas

        tk.Label(frame, text="  EPIC ADVENTURE  ",                 # Título principal del juego en grande
                 font=("Courier New", 26, "bold"),
                 bg=COLOR_FONDO, fg=COLOR_ACENTO).pack(pady=(28, 2))

        tk.Label(frame, text="Guardianes de las Historias",        # Subtítulo decorativo debajo del título
                 font=F_NORMAL, bg=COLOR_FONDO, fg=COLOR_DIM).pack(pady=(0, 22))

        tk.Label(frame, text="Tu nombre de Guardián:",             # Etiqueta descriptiva del campo de nombre
                 font=F_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO).pack()

        self.entry_nombre = tk.Entry(                              # Campo de texto para ingresar el nombre del jugador
            frame, font=("Courier New", 12),
            bg=COLOR_PANEL2, fg=COLOR_TEXTO,
            insertbackground=COLOR_TEXTO,                          # Color del cursor de escritura dentro del campo
            relief="flat", width=30,
        )
        self.entry_nombre.insert(0, "Jugador")                     # Valor por defecto pre-ingresado en el campo
        self.entry_nombre.pack(pady=(4, 20), ipady=6)              # ipady: relleno interno vertical del campo de texto

        tk.Label(frame, text="Elige tu avatar:",                   # Etiqueta para la sección de selección de avatar
                 font=F_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO).pack()

        self.var_avatar = tk.StringVar(value=AVATARES[0][0])       # Variable de control del Radiobutton con valor inicial
        frame_avatares  = tk.Frame(frame, bg=COLOR_FONDO)          # Contenedor horizontal para los botones de avatar
        frame_avatares.pack(pady=(8, 20))                          # Margen vertical alrededor del selector de avatares
        self._crear_btn_avatar(frame_avatares, 0)                  # Inicia la creación recursiva de los botones de avatar

        tk.Label(frame,                                            # Instrucción para la selección de personajes del equipo
                 text="Selecciona exactamente 3 personajes para tu equipo:",
                 font=F_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO).pack()

        tk.Label(frame,                                            # Aclaración sobre cómo interactuar con las tarjetas
                 text="(Haz clic para seleccionar / deseleccionar)",
                 font=F_MINI, bg=COLOR_FONDO, fg=COLOR_DIM).pack(pady=(0, 8))

        frame_personajes = tk.Frame(frame, bg=COLOR_FONDO)         # Grilla que contiene las tarjetas de personajes
        frame_personajes.pack(padx=20, pady=(0, 16), fill="x")     # Relleno lateral y margen inferior de la grilla

        self.seleccion_dict  = {p.nombre: False for p in self.todos_personajes}  # Diccionario nombre→bool de selección
        self.tarjetas_frames = {}                                   # Diccionario para referenciar los frames de tarjetas
        self._crear_tarjetas_personaje(frame_personajes, 0, 5)     # Crea recursivamente tarjetas en grilla de 5 columnas

        frame_botones = tk.Frame(frame, bg=COLOR_FONDO)            # Contenedor para los botones de acción finales
        frame_botones.pack(pady=(10, 30))                          # Margen superior e inferior del área de botones

        self._boton(frame_botones, "▶  INICIAR PARTIDA",          # Botón principal: valida y arranca la partida
                    self._validar_inicio, COLOR_ACENTO).pack(side="left", padx=12)
        self._boton(frame_botones, "ℹ  ABOUT",                    # Botón secundario: muestra información del proyecto
                    self._mostrar_about, COLOR_PANEL2).pack(side="left", padx=12)

    def _crear_btn_avatar(self, frame, i):
        """
        Crea recursivamente los Radiobuttons de selección de avatar con imagen.
        Caso base: índice i mayor o igual a la cantidad de avatares disponibles.
        """
        if i >= len(AVATARES):                                     # Caso base: ya se procesaron todos los avatares
            return                                                 # Sale de la recursión sin crear más botones
        nombre, archivo = AVATARES[i]                             # Desempaqueta nombre y archivo del avatar actual
        key = f"avatar_{nombre}"                                  # Clave única para el caché de esta imagen de avatar
        if key not in self._cache_imgs:                           # Solo carga la imagen si no está en el caché
            self._cache_imgs[key] = cargar_imagen("Avatares", archivo, 80, 80, nombre, i)  # Carga imagen 80×80
        foto = self._cache_imgs[key]                              # Recupera la imagen del caché

        sub = tk.Frame(frame, bg=COLOR_FONDO)                     # Sub-frame para agrupar imagen y nombre del avatar
        sub.pack(side="left", padx=14)                            # Se posiciona horizontalmente con margen lateral

        rb = tk.Radiobutton(                                      # Radiobutton que muestra la imagen del avatar
            sub, image=foto, variable=self.var_avatar, value=nombre,  # Liga el botón al nombre del avatar como valor
            bg=COLOR_FONDO, activebackground=COLOR_FONDO,
            selectcolor=COLOR_ACENTO,                             # Color de fondo resaltado cuando está seleccionado
            cursor="hand2",                                       # Cursor de mano al pasar sobre el botón
            indicatoron=False,                                    # Desactiva el indicador circular estándar del radio
            relief="flat", bd=3,                                  # Sin relieve visual, borde de 3px visible al seleccionar
        )
        rb.pack()                                                 # Coloca el Radiobutton dentro del sub-frame
        tk.Label(sub, text=nombre, font=F_MINI,                   # Etiqueta con el nombre del avatar debajo de su imagen
                 bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=(2, 0))
        self._crear_btn_avatar(frame, i + 1)                      # Recursión para crear el siguiente avatar de la lista

    def _crear_tarjetas_personaje(self, frame_grilla, i, cols):
        """
        Crea recursivamente las tarjetas de personaje en la grilla de selección.
        Cada tarjeta muestra imagen, nombre, stats y rol. Es clickeable para seleccionar/deseleccionar.
        """
        if i >= len(self.todos_personajes):                       # Caso base: todos los personajes ya tienen tarjeta
            return                                                # Sale de la recursión

        p = self.todos_personajes[i]                             # Personaje actual a procesar en esta iteración
        fila, col = divmod(i, cols)                              # Calcula fila y columna de la grilla con división entera

        key = f"sel_{p.nombre}"                                  # Clave única de caché para la imagen de selección
        if key not in self._cache_imgs:                          # Solo carga la imagen si no está ya en el caché
            self._cache_imgs[key] = cargar_imagen(
                "Personajes", p.img_archivo, 80, 80, p.nombre[:8], p.indice  # Imagen 80×80 con fallback de nombre
            )
        foto = self._cache_imgs[key]                             # Recupera la imagen del caché

        tarjeta = tk.Frame(frame_grilla, bg=COLOR_PANEL, relief="flat", bd=2, cursor="hand2")  # Frame de la tarjeta clickeable
        tarjeta.grid(row=fila, column=col, padx=5, pady=5, sticky="nsew")  # Posición en grilla con expansión
        frame_grilla.columnconfigure(col, weight=1)              # Permite que la columna se expanda horizontalmente

        tk.Label(tarjeta, image=foto, bg=COLOR_PANEL).pack(pady=(8, 2))         # Imagen del personaje centrada
        tk.Label(tarjeta, text=p.nombre, font=F_MINI,                            # Nombre del personaje con wraplength
                 bg=COLOR_PANEL, fg=COLOR_TEXTO, wraplength=90, justify="center").pack()
        tk.Label(tarjeta,                                                         # Stats compactos en una línea
                 text=f"HP:{p.hp_max}  ATK:{p.atk}  DEF:{p.defensa}",
                 font=("Courier New", 7), bg=COLOR_PANEL, fg=COLOR_DIM).pack()

        color_rol = {"ataque": COLOR_ROJO, "defensa": COLOR_VERDE,               # Diccionario de color por rol del personaje
                     "balanceado": COLOR_AMARILLO}.get(p.rol, COLOR_TEXTO)        # Fallback: color de texto normal
        tk.Label(tarjeta, text=f"[{p.rol}]",                                     # Etiqueta de rol coloreada según tipo
                 font=("Courier New", 7, "bold"),
                 bg=COLOR_PANEL, fg=color_rol).pack(pady=(0, 6))

        self.tarjetas_frames[p.nombre] = tarjeta                 # Guarda referencia al frame para colorear después

        def _toggle(event, nombre=p.nombre, t=tarjeta):          # Función local para alternar selección al hacer clic
            self._toggle_personaje(nombre, t)                    # Delega en el método principal de toggle

        tarjeta.bind("<Button-1>", _toggle)                      # Vincula el clic izquierdo en la tarjeta al toggle
        self._bind_hijos(tarjeta, _toggle)                       # Vincula el clic en todos los widgets hijos también
        self._crear_tarjetas_personaje(frame_grilla, i + 1, cols)  # Recursión: crea la siguiente tarjeta

    def _bind_hijos(self, widget, callback, i=0):
        """
        Vincula recursivamente el mismo callback a todos los widgets hijos de un widget padre.
        Necesario porque tkinter no propaga eventos de clic automáticamente a los hijos.
        """
        hijos = widget.winfo_children()                          # Obtiene la lista de widgets hijos directos
        if i >= len(hijos):                                      # Caso base: no quedan más hijos por vincular
            return                                               # Sale de la recursión
        hijos[i].bind("<Button-1>", callback)                    # Vincula el evento clic izquierdo al hijo actual
        self._bind_hijos(hijos[i], callback)                     # Recursión en profundidad: vincula hijos del hijo
        self._bind_hijos(widget, callback, i + 1)                # Recursión en anchura: siguiente hermano del widget

    def _toggle_personaje(self, nombre, tarjeta):
        """
        Alterna el estado de selección de un personaje en la pantalla de inicio.
        Si ya hay 3 seleccionados y se intenta agregar uno más, muestra una advertencia.
        """
        ya_sel = self.seleccion_dict[nombre]                     # Estado actual de selección de este personaje
        if not ya_sel:                                           # Si aún no está seleccionado (intento de seleccionar)
            total = _contar_true_dict(list(self.seleccion_dict.values()), 0, 0)  # Cuenta los ya seleccionados
            if total >= 3:                                       # Si ya hay 3 personajes elegidos, no puede haber más
                messagebox.showwarning(                          # Muestra advertencia de límite alcanzado
                    "Máximo de personajes alcanzado",
                    "Ya tienes 3 personajes en tu equipo.\n"
                    "Deselecciona uno antes de elegir otro."
                )
                return                                           # Sale sin cambiar el estado de selección

        self.seleccion_dict[nombre] = not ya_sel                 # Invierte el estado de selección del personaje

        if self.seleccion_dict[nombre]:                          # Si ahora quedó seleccionado
            tarjeta.config(bg=COLOR_ACENTO)                      # Colorea el fondo de la tarjeta con el acento rojo
            self._colorear_hijos(tarjeta.winfo_children(), COLOR_ACENTO)  # Colorea también todos sus widgets hijos
        else:                                                    # Si ahora quedó deseleccionado
            tarjeta.config(bg=COLOR_PANEL)                       # Restaura el color de fondo original del panel
            self._colorear_hijos(tarjeta.winfo_children(), COLOR_PANEL)   # Restaura color en todos los hijos también

    def _colorear_hijos(self, hijos, color, i=0):
        """
        Aplica recursivamente un color de fondo a todos los widgets de la lista hijos.
        Ignora widgets que no soporten el atributo bg (captura la excepción silenciosamente).
        """
        if i >= len(hijos):                                      # Caso base: lista de hijos completamente procesada
            return                                               # Sale de la recursión
        try:                                                     # Intenta cambiar el color de fondo del widget
            hijos[i].config(bg=color)                            # Aplica el color al widget actual
        except Exception:                                        # Algunos widgets no tienen bg (ej: separadores)
            pass                                                 # Ignora silenciosamente el error y continúa
        self._colorear_hijos(hijos, color, i + 1)               # Recursión para el siguiente widget de la lista

    def _validar_inicio(self):
        """
        Valida que el jugador haya ingresado un nombre y seleccionado exactamente 3 personajes.
        Si todo es correcto, inicializa el estado del juego y avanza al mapa.
        """
        nombre = self.entry_nombre.get().strip()                 # Lee el nombre del campo de texto y elimina espacios
        if not nombre:                                           # Valida que el nombre no esté vacío
            messagebox.showwarning("Campo vacío",
                                   "Por favor ingresa tu nombre de Guardián.")
            return                                               # Sale sin avanzar si el nombre está vacío

        seleccionados = _recolectar_seleccionados(               # Recolecta recursivamente los personajes seleccionados
            self.todos_personajes, self.seleccion_dict, 0, []
        )

        if len(seleccionados) != 3:                              # Valida que haya exactamente 3 personajes seleccionados
            messagebox.showwarning(
                "Selección incorrecta",
                f"Debes seleccionar exactamente 3 personajes.\n"
                f"Actualmente tienes: {len(seleccionados)}"
            )
            return                                               # Sale sin avanzar si la selección es incorrecta

        self.nombre_jugador  = nombre                            # Guarda el nombre ingresado por el jugador
        self.avatar_elegido  = next(av for av in AVATARES if av[0] == self.var_avatar.get())  # Busca el avatar elegido
        self.equipo_jugador  = [p.clonar() for p in seleccionados]  # Crea clones independientes de los seleccionados
        self.puntaje_jugador    = 0                              # Reinicia el puntaje al comenzar partida nueva
        self.hollows_derrotados = []                             # Reinicia la lista de hollows vencidos en esta partida
        self.ubicacion_actual   = 0                              # Reinicia al primer nivel del mapa
        self.mostrar_mapa()                                      # Avanza a la pantalla del mapa de ubicaciones

    def _mostrar_about(self):
        """Muestra un cuadro de diálogo informativo con los datos del proyecto académico."""
        messagebox.showinfo(
            "About — Epic Adventure",
            "Epic Adventure: Guardianes de las Historias\n\n"
            "Proyecto 1 — Introducción a la Programación\n"
            "Tecnológico de Costa Rica · I Semestre 2026\n\n"
            "Profesores:\n"
            "  • Santiago Ramírez\n"
            "  • Ellioth Ramírez\n\n"
            "► Sin ciclos: toda iteración usa recursividad.\n"
            "► Golpe crítico del jugador: 2 % de probabilidad.\n"
            "► Imágenes: carpeta Imagenes/ (ver README).\n"
        )

    # ══════════════════════════════════════════════════════════════════════════
    #  PANTALLA 2 — MAPA
    # ══════════════════════════════════════════════════════════════════════════

    def mostrar_mapa(self):
        """
        Construye la pantalla del mapa de ubicaciones/niveles.
        Muestra el avatar y nombre del jugador, botones de nivel y el equipo actual.
        """
        self._limpiar()                                          # Limpia todos los widgets de la pantalla anterior

        frame_top = tk.Frame(self.contenedor, bg=COLOR_FONDO)   # Panel superior con información del jugador
        frame_top.pack(fill="x", padx=30, pady=(20, 8))         # Se extiende horizontalmente con márgenes

        av_nombre, av_archivo = self.avatar_elegido             # Desempaqueta nombre y archivo del avatar elegido
        key = f"av_mapa_{av_nombre}"                            # Clave única de caché para el avatar en el mapa
        if key not in self._cache_imgs:                         # Solo carga si no está en el caché
            self._cache_imgs[key] = cargar_imagen("Avatares", av_archivo, 56, 56, av_nombre, 0)  # Imagen 56×56
        tk.Label(frame_top, image=self._cache_imgs[key],        # Muestra la imagen del avatar del jugador en el mapa
                 bg=COLOR_FONDO).pack(side="left", padx=(0, 10))

        info_frame = tk.Frame(frame_top, bg=COLOR_FONDO)        # Frame para el nombre y puntaje del jugador
        info_frame.pack(side="left")                            # Se coloca a la derecha del avatar
        tk.Label(info_frame, text=self.nombre_jugador,          # Nombre del jugador en tipografía grande
                 font=F_GRANDE, bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(anchor="w")
        tk.Label(info_frame,                                    # Puntaje de personajes capturados en color dorado
                 text=f"Personajes capturados: {self.puntaje_jugador}",
                 font=F_NORMAL, bg=COLOR_FONDO, fg=COLOR_ORO).pack(anchor="w")

        tk.Label(self.contenedor, text="— MAPA DE TIERRAS —",  # Título de la sección del mapa de ubicaciones
                 font=F_GRANDE, bg=COLOR_FONDO, fg=COLOR_ACENTO).pack(pady=(6, 12))

        frame_mapa = tk.Frame(self.contenedor, bg=COLOR_FONDO)  # Contenedor para los botones de ubicación
        frame_mapa.pack(padx=40, fill="x")                      # Margen lateral y relleno horizontal del contenedor
        self._crear_btns_ubicacion(frame_mapa, 0)               # Crea recursivamente los botones de cada nivel

        tk.Label(self.contenedor, text="— TU EQUIPO —",        # Título de la sección de visualización del equipo
                 font=F_NORMAL, bg=COLOR_FONDO, fg=COLOR_DIM).pack(pady=(18, 4))
        self._mostrar_equipo_en_mapa(0)                         # Muestra recursivamente el equipo del jugador

    def _crear_btns_ubicacion(self, frame, i):
        """
        Crea recursivamente los botones de cada ubicación en el mapa.
        Las completadas se muestran en verde; la actual es clickeable; las bloqueadas tienen candado.
        """
        if i >= len(UBICACIONES):                               # Caso base: todas las ubicaciones ya tienen botón
            return                                              # Sale de la recursión

        loc    = UBICACIONES[i]                                 # Diccionario de datos de la ubicación actual
        hollow = loc["hollow"]                                  # Nombre del hollow de esta ubicación
        ya_der = hollow in self.hollows_derrotados              # True si este hollow ya fue vencido antes

        if ya_der:                                              # Ubicación ya completada con éxito
            estado, prefijo, fg = "disabled", "✓ ", COLOR_VERDE   # Deshabilitada con marca visual de completado
        elif i == self.ubicacion_actual:                        # Ubicación actualmente disponible para jugar
            estado, prefijo, fg = "normal",   "▶ ", COLOR_TEXTO   # Habilitada y con flecha indicadora
        else:                                                   # Ubicación todavía bloqueada por nivel
            estado, prefijo, fg = "disabled", "🔒 ", COLOR_DIM    # Deshabilitada con emoji de candado

        texto = (                                               # Texto del botón: emoji, nombre y descripción
            f"{prefijo}{loc['emoji']}  {loc['nombre']}\n"
            f"    Hollow: {hollow}   ·   {loc['descripcion']}"
        )
        btn = tk.Button(
            frame, text=texto, state=estado,                    # Estado dinámico del botón: normal o disabled
            font=F_MINI, bg=COLOR_PANEL, fg=fg,
            relief="flat", anchor="w", justify="left",
            padx=12, pady=10,
            cursor="hand2" if estado == "normal" else "arrow",  # Cursor de mano solo si el botón es clickeable
            command=lambda idx=i: self._ir_a_combate(idx)       # Al hacer clic, inicia combate con ese índice
        )
        btn.pack(fill="x", pady=3)                              # Botón de ancho completo con pequeño margen vertical
        self._crear_btns_ubicacion(frame, i + 1)                # Recursión para crear el botón del siguiente nivel

    def _mostrar_equipo_en_mapa(self, i):
        """
        Muestra recursivamente cada personaje del equipo del jugador en la pantalla del mapa.
        Indica el estado (HP actual o KO) y los stats con color según el estado de salud.
        """
        if i >= len(self.equipo_jugador):                       # Caso base: todos los personajes ya fueron mostrados
            return                                              # Sale de la recursión
        p  = self.equipo_jugador[i]                             # Personaje actual a mostrar en el mapa
        st = "KO" if p.ko else f"HP {p.hp}/{p.hp_max}"         # Estado: "KO" o el rango de HP actual/máximo
        fg = COLOR_ROJO if p.ko else COLOR_VERDE                # Rojo si está KO, verde si está vivo
        tk.Label(self.contenedor,
                 text=f"  {p.nombre} — {st}  |  ATK:{p.atk}  DEF:{p.defensa}",
                 font=F_MINI, bg=COLOR_FONDO, fg=fg).pack(anchor="center")  # Centrado horizontalmente
        self._mostrar_equipo_en_mapa(i + 1)                     # Recursión para mostrar el siguiente personaje

    # ══════════════════════════════════════════════════════════════════════════
    #  PANTALLA 3 — COMBATE
    # ══════════════════════════════════════════════════════════════════════════

    def _ir_a_combate(self, indice):
        """
        Prepara el estado inicial del combate: establece la ubicación, genera el equipo
        del hollow con 3 personajes aleatorios y determina los personajes activos iniciales.
        """
        self.ubicacion_actual = indice                          # Actualiza el índice de la ubicación actual
        self.loc_actual       = UBICACIONES[indice]             # Guarda el diccionario de datos de esa ubicación

        pool = random.sample(self.todos_personajes, 3)          # Elige 3 personajes aleatorios sin repetición
        self.equipo_hollow = [p.clonar() for p in pool]         # Clona los personajes seleccionados para el hollow

        self.p_activo_j = primer_vivo(self.equipo_jugador)      # El primer personaje vivo del jugador sale al frente
        self.p_activo_h = self.equipo_hollow[0]                 # El primer personaje del hollow siempre inicia primero

        self.mostrar_combate()                                  # Construye y muestra la pantalla de combate

    def mostrar_combate(self):
        """
        Construye la pantalla de combate con tres columnas:
        - Columna izquierda: avatar del jugador + lista de personajes con scrollbar vertical
        - Columna central: arena del escenario, botones de acción y log de combate
        - Columna derecha: lista del equipo del hollow
        También inicia la música de fondo.
        """
        self._limpiar()                                         # Elimina todos los widgets de la pantalla anterior
        self._iniciar_musica()                                  # Inicia la reproducción de la música de combate
        loc = self.loc_actual                                   # Atajo local a los datos de la ubicación actual

        tk.Label(self.contenedor,                               # Encabezado de la pantalla: emoji, nombre y hollow
                 text=f"{loc['emoji']}  {loc['nombre']}  ·  Hollow: {loc['hollow']}",
                 font=F_GRANDE, bg=COLOR_FONDO, fg=COLOR_ACENTO).pack(pady=(10, 4))

        frame3 = tk.Frame(self.contenedor, bg=COLOR_FONDO)      # Frame principal que divide la pantalla en 3 columnas
        frame3.pack(fill="both", expand=True, padx=8, pady=4)  # Ocupa todo el espacio disponible

        # ── Columna izquierda: avatar del jugador + lista de personajes con scrollbar vertical ──

        self.col_izq = tk.Frame(frame3, bg=COLOR_PANEL, width=170)   # Panel izquierdo de ancho fijo de 170px
        self.col_izq.pack(side="left", fill="y", padx=(0, 4))        # Ocupa toda la altura con margen derecho
        self.col_izq.pack_propagate(False)                            # Evita que los widgets hijos modifiquen el tamaño

        tk.Label(self.col_izq, text=f"⚔ {self.nombre_jugador}",      # Encabezado del panel con nombre del jugador
                 font=F_NORMAL, bg=COLOR_PANEL, fg=COLOR_TEXTO).pack(pady=(8, 4))

        # ── Avatar del jugador en la columna izquierda (idéntico a la versión original) ──

        av_nombre, av_archivo = self.avatar_elegido                   # Desempaqueta nombre y archivo del avatar elegido
        key_av_izq = f"av_combate_{av_nombre}"                        # Clave de caché única para el avatar en combate
        if key_av_izq not in self._cache_imgs:                        # Solo carga la imagen si no está en el caché
            self._cache_imgs[key_av_izq] = cargar_imagen(
                "Avatares", av_archivo, 56, 56, av_nombre, 0          # Carga imagen del avatar de 56×56 píxeles
            )
        tk.Label(self.col_izq,                                        # Label que muestra la imagen del avatar del jugador
                 image=self._cache_imgs[key_av_izq],
                 bg=COLOR_PANEL).pack(pady=(0, 4))                    # Margen inferior para separar del listado

        # ── Scrollbar vertical nativa sobre el frame de la lista de personajes ──

        frame_scroll_j = tk.Frame(self.col_izq, bg=COLOR_PANEL)       # Frame contenedor del canvas y su scrollbar
        frame_scroll_j.pack(fill="both", expand=True)                 # Ocupa todo el espacio restante de la columna

        sb_j = tk.Scrollbar(frame_scroll_j, orient="vertical")        # Scrollbar vertical para navegar la lista de personajes
        sb_j.pack(side="right", fill="y")                             # Se coloca pegada al borde derecho del contenedor

        canvas_j = tk.Canvas(                                          # Canvas desplazable que contiene los widgets de la lista
            frame_scroll_j, bg=COLOR_PANEL,
            highlightthickness=0,                                      # Sin borde de foco alrededor del canvas
            yscrollcommand=sb_j.set                                    # Conecta el canvas a la scrollbar para sincronía
        )
        canvas_j.pack(side="left", fill="both", expand=True)          # El canvas ocupa el espacio junto a la scrollbar

        sb_j.config(command=canvas_j.yview)                           # Conecta la scrollbar al desplazamiento del canvas

        self.frame_lista_j = tk.Frame(canvas_j, bg=COLOR_PANEL)       # Frame interior que contiene las tarjetas de personajes
        _win_j = canvas_j.create_window(                              # Incrusta el frame interior dentro del canvas
            (0, 0), window=self.frame_lista_j, anchor="nw"            # Anclado en la esquina superior izquierda
        )

        def _ajustar_scroll_j(event):                                 # Se llama al cambiar el tamaño del frame interior
            canvas_j.configure(scrollregion=canvas_j.bbox("all"))     # Recalcula el área total desplazable del canvas

        def _ajustar_ancho_j(event):                                  # Se llama al cambiar el ancho del canvas
            canvas_j.itemconfig(_win_j, width=event.width)            # Ajusta el frame interior al ancho del canvas

        self.frame_lista_j.bind("<Configure>", _ajustar_scroll_j)     # Vincula el reajuste de scroll al frame interior
        canvas_j.bind("<Configure>", _ajustar_ancho_j)                # Vincula el reajuste de ancho al canvas

        def _scroll_rueda_j(event):                                    # Manejador del scroll con la rueda del ratón
            canvas_j.yview_scroll(int(-1 * (event.delta / 120)), "units")  # Desplaza en la dirección de la rueda del ratón

        canvas_j.bind("<MouseWheel>", _scroll_rueda_j)                # Vincula la rueda solo al canvas del equipo del jugador

        # ── Columna central: escenario de arena + botones de acción + log ──

        col_central = tk.Frame(frame3, bg=COLOR_FONDO)                # Frame de la columna central del combate
        col_central.pack(side="left", fill="both", expand=True, padx=4)  # Ocupa todo el espacio central expandible

        self.frame_escenario = tk.Frame(col_central, bg=COLOR_PANEL, height=290)  # Área del escenario visual del combate
        self.frame_escenario.pack(fill="x", pady=(0, 4))              # Ancho completo con margen inferior de 4px
        self.frame_escenario.pack_propagate(False)                    # Altura fija de 290px para el escenario

        frame_acc = tk.Frame(col_central, bg=COLOR_FONDO)             # Contenedor horizontal de los botones de acción
        frame_acc.pack(fill="x", pady=(0, 4))                         # Ancho completo con margen inferior

        self.btn_atacar = self._boton(frame_acc, "⚔ ATACAR",          # Botón para ejecutar el ataque del turno
                                      self._jugador_ataca, COLOR_ACENTO)
        self.btn_atacar.pack(side="left", padx=4)                     # Posicionado a la izquierda del frame de acciones

        self.btn_cambiar = self._boton(frame_acc, "🔄 CAMBIAR",        # Botón para abrir el menú de cambio de personaje
                                       self._abrir_menu_cambio, COLOR_PANEL2)
        self.btn_cambiar.pack(side="left", padx=4)                    # Posicionado junto al botón de atacar

        self.log = tk.Text(col_central, font=F_MINI, bg=COLOR_PANEL,  # Área de texto con el historial del combate
                           fg=COLOR_TEXTO, relief="flat",
                           state="disabled", height=6, wrap="word")   # Deshabilitado para evitar edición del usuario
        self.log.pack(fill="both", expand=True)                       # Se expande para llenar el espacio restante

        # ── Columna derecha: lista del equipo del Hollow ──

        self.col_der = tk.Frame(frame3, bg=COLOR_PANEL, width=170)    # Panel derecho de ancho fijo (espejo del izquierdo)
        self.col_der.pack(side="left", fill="y", padx=(4, 0))         # Ocupa toda la altura con margen izquierdo
        self.col_der.pack_propagate(False)                            # Mantiene el ancho fijo sin importar el contenido
        tk.Label(self.col_der, text=f"👺 {loc['hollow']}",            # Encabezado del panel con nombre del hollow enemigo
                 font=F_NORMAL, bg=COLOR_PANEL, fg=COLOR_ACENTO).pack(pady=(8, 4))
        self.frame_lista_h = tk.Frame(self.col_der, bg=COLOR_PANEL)   # Frame que contendrá las tarjetas del equipo hollow
        self.frame_lista_h.pack(fill="x")                             # Ocupa todo el ancho disponible del panel derecho

        self.lbl_puntaje = tk.Label(self.contenedor, text="",         # Etiqueta del puntaje en la parte inferior de la pantalla
                                    font=F_MINI, bg=COLOR_FONDO, fg=COLOR_ORO)
        self.lbl_puntaje.pack(pady=3)                                 # Pequeño margen vertical alrededor del puntaje

        self._actualizar_combate()                                    # Dibuja el estado inicial visual del combate
        self._log(f"¡Combate iniciado en {loc['nombre']}!")           # Log: mensaje de inicio del combate
        self._log(f"Envías: {self.p_activo_j.nombre}")                # Log: personaje activo del jugador al inicio
        self._log(f"Hollow envía: {self.p_activo_h.nombre}")          # Log: personaje activo del hollow al inicio

    def _actualizar_combate(self):
        """
        Limpia y redibuja todos los elementos visuales del combate:
        escenario, lista del jugador, lista del hollow y puntaje.
        Se llama tras cada turno, KO o cambio de personaje.
        """
        destruir_widgets(self.frame_escenario.winfo_children())       # Elimina todos los widgets del área del escenario
        destruir_widgets(self.frame_lista_j.winfo_children())         # Elimina la lista de personajes del jugador
        destruir_widgets(self.frame_lista_h.winfo_children())         # Elimina la lista de personajes del hollow

        loc = self.loc_actual                                         # Atajo local a los datos de la ubicación actual

        key_esc = f"esc_{loc['nombre']}"                              # Clave de caché única para el fondo del escenario
        if key_esc not in self._cache_imgs:                           # Solo carga la imagen si no está en el caché
            self._cache_imgs[key_esc] = cargar_imagen(
                "Escenarios", loc["img_escenario"], 500, 230,         # Imagen del escenario de 500×230 píxeles
                loc["nombre"][:14], 0                                 # Placeholder con los primeros 14 caracteres del nombre
            )
        lbl_esc = tk.Label(self.frame_escenario,                      # Label que muestra la imagen de fondo del escenario
                           image=self._cache_imgs[key_esc],
                           bg=COLOR_PANEL)
        lbl_esc.place(x=0, y=0, relwidth=1, relheight=1)             # Posiciona cubriendo completamente el frame

        self._panel_entrenador(                                       # Dibuja el panel del jugador en la arena
            self.frame_escenario,
            avatar_carpeta="Avatares",
            avatar_archivo=self.avatar_elegido[1],                    # Archivo del avatar elegido por el jugador
            avatar_nombre=self.avatar_elegido[0],                     # Nombre del avatar para clave de caché
            personaje=self.p_activo_j,                                # Personaje activo del jugador en combate
            etiqueta=self.nombre_jugador,                             # Nombre del jugador como etiqueta en el panel
            lado="left"                                               # Posición: esquina superior izquierda del escenario
        )

        self._panel_entrenador(                                       # Dibuja el panel del hollow en la arena
            self.frame_escenario,
            avatar_carpeta="Hollows",
            avatar_archivo=loc["img_hollow"],                         # Archivo de imagen del hollow actual
            avatar_nombre=loc["hollow"],                              # Nombre del hollow para clave de caché
            personaje=self.p_activo_h,                                # Personaje activo del hollow en combate
            etiqueta=loc["hollow"],                                   # Nombre del hollow como etiqueta en el panel
            lado="right"                                              # Posición: esquina superior derecha del escenario
        )

        self._lista_equipo(self.frame_lista_j, self.equipo_jugador,   # Redibuja la lista del jugador (clickeable)
                           callback=self._cambiar_personaje, clickeable=True, i=0)
        self._lista_equipo(self.frame_lista_h, self.equipo_hollow,    # Redibuja la lista del hollow (solo visual)
                           callback=None, clickeable=False, i=0)

        vj = contar_vivos(self.equipo_jugador)                        # Cuenta recursivamente los personajes vivos del jugador
        vh = contar_vivos(self.equipo_hollow)                         # Cuenta recursivamente los personajes vivos del hollow
        self.lbl_puntaje.config(                                      # Actualiza la etiqueta de puntaje con los conteos
            text=(f"Puntaje: {self.nombre_jugador}: {self.puntaje_jugador}  "
                  f"|  Vivos — Tú: {vj}  Hollow: {vh}")
        )

    def _panel_entrenador(self, frame_esc, avatar_carpeta, avatar_archivo,
                          avatar_nombre, personaje, etiqueta, lado):
        """
        Dibuja en la arena un panel para un entrenador (jugador o hollow):
        muestra su avatar/imagen, el personaje activo con barra de HP y sus stats.
        Se posiciona en el lado izquierdo o derecho según el parámetro 'lado'.
        """
        key_av = f"trainer_{avatar_nombre}"                           # Clave de caché para la imagen del entrenador
        if key_av not in self._cache_imgs:                            # Solo carga si no está en el caché
            self._cache_imgs[key_av] = cargar_imagen(
                avatar_carpeta, avatar_archivo, 64, 64, avatar_nombre[:8], 1  # Imagen del entrenador de 64×64
            )

        if personaje is not None:                                     # Solo carga imagen del personaje si hay uno activo
            key_p = f"arena_{personaje.nombre}"                       # Clave de caché del personaje en la arena
            if key_p not in self._cache_imgs:                         # Solo carga si no está en el caché
                self._cache_imgs[key_p] = cargar_imagen(
                    "Personajes", personaje.img_archivo, 80, 80,      # Imagen del personaje activo de 80×80 píxeles
                    personaje.nombre[:8], personaje.indice
                )

        sub = tk.Frame(frame_esc, bg=COLOR_PANEL2, padx=6, pady=4)   # Panel semitransparente del entrenador en la arena
        if lado == "left":                                            # Si es el jugador, posicionar en la esquina izquierda
            sub.place(relx=0.01, rely=0.03, anchor="nw")             # 1% desde izquierda, 3% desde arriba, ancla noroeste
        else:                                                         # Si es el hollow, posicionar en la esquina derecha
            sub.place(relx=0.99, rely=0.03, anchor="ne")             # 99% desde izquierda, 3% desde arriba, ancla noreste

        tk.Label(sub, text=etiqueta, font=F_MINI,                     # Nombre del entrenador o hollow encima de su imagen
                 bg=COLOR_PANEL2, fg=COLOR_DIM).pack()

        tk.Label(sub, image=self._cache_imgs[key_av],                 # Imagen del avatar del entrenador o del hollow
                 bg=COLOR_PANEL2).pack(pady=(0, 2))

        if personaje is None:                                         # Si no hay personaje activo (equipo agotado)
            tk.Label(sub, text="— sin personaje —", font=F_MINI,     # Texto indicando que no queda personaje
                     bg=COLOR_PANEL2, fg=COLOR_DIM).pack()
            return                                                    # Sale sin dibujar más información del personaje

        tk.Label(sub, image=self._cache_imgs[f"arena_{personaje.nombre}"],  # Imagen del personaje activo en la arena
                 bg=COLOR_PANEL2).pack()

        tk.Label(sub, text=personaje.nombre, font=("Courier New", 9, "bold"),  # Nombre del personaje activo en negrita
                 bg=COLOR_PANEL2, fg=COLOR_TEXTO).pack()

        pct = personaje.hp / personaje.hp_max if personaje.hp_max else 0  # Fracción de HP restante (0.0 a 1.0)
        color_hp = (COLOR_VERDE if pct > 0.5                              # Verde si más del 50% de HP restante
                    else COLOR_AMARILLO if pct > 0.25                     # Amarillo si entre 25% y 50%
                    else COLOR_ROJO)                                       # Rojo si menos del 25% (crítico)

        cv_bg = tk.Canvas(sub, width=100, height=10,                  # Canvas de fondo gris para la barra de HP
                          bg="#333344", highlightthickness=0)
        cv_bg.pack(pady=(2, 0))                                       # Margen superior de 2px antes de la barra
        cv_bg.create_rectangle(0, 0, int(100 * pct), 10,             # Rectángulo coloreado proporcional al HP
                                fill=color_hp, outline="")            # Sin contorno, solo relleno de color HP

        tk.Label(sub, text=f"HP:{personaje.hp}/{personaje.hp_max}",   # Texto con los valores exactos de HP
                 font=("Courier New", 7), bg=COLOR_PANEL2, fg=color_hp).pack()
        tk.Label(sub, text=f"ATK:{personaje.atk}  DEF:{personaje.defensa}",  # Stats de ataque y defensa del personaje
                 font=("Courier New", 7), bg=COLOR_PANEL2, fg=COLOR_DIM).pack()

    def _lista_equipo(self, frame, equipo, callback, clickeable, i):
        """
        Dibuja recursivamente una tarjeta por cada personaje del equipo en el frame dado.
        Cada tarjeta muestra imagen miniatura, nombre, barra de HP y estado.
        Si es clickeable y el personaje está vivo, al hacer clic lo selecciona como activo.
        """
        if i >= len(equipo):                                          # Caso base: todos los personajes fueron dibujados
            return                                                    # Sale de la recursión

        p    = equipo[i]                                              # Personaje actual a dibujar en la lista
        vivo = p.esta_vivo()                                          # True si el personaje tiene HP mayor a 0
        fg   = COLOR_TEXTO if vivo else COLOR_DIM                     # Texto normal si vivo, apagado si está KO
        bg_t = COLOR_PANEL2 if vivo else COLOR_PANEL                  # Fondo más claro para personajes vivos

        key = f"mini_{p.nombre}"                                      # Clave de caché para la imagen en miniatura
        if key not in self._cache_imgs:                               # Solo carga si no está en el caché
            self._cache_imgs[key] = cargar_imagen(
                "Personajes", p.img_archivo, 40, 40, p.nombre[:6], p.indice  # Miniatura de 40×40 píxeles
            )

        sub = tk.Frame(frame, bg=bg_t, pady=3, padx=4,               # Frame de la tarjeta del personaje en la lista
                       cursor="hand2" if (clickeable and vivo) else "arrow")  # Cursor de mano si es seleccionable
        sub.pack(fill="x", padx=4, pady=2)                           # Ocupa todo el ancho con pequeño margen

        tk.Label(sub, image=self._cache_imgs[key], bg=bg_t).pack(side="left", padx=(0, 4))  # Miniatura a la izquierda

        info = tk.Frame(sub, bg=bg_t)                                 # Frame para la información textual del personaje
        info.pack(side="left", fill="x")                              # Se coloca a la derecha de la imagen miniatura

        nombre_texto = p.nombre if not p.ko else f"{p.nombre} [KO]"  # Agrega [KO] al nombre si fue derrotado
        tk.Label(info, text=nombre_texto, font=F_MINI,                # Nombre del personaje en la tarjeta
                 bg=bg_t, fg=fg, anchor="w").pack(anchor="w")

        pct = p.hp / p.hp_max if p.hp_max else 0                     # Fracción de HP restante para la barra visual
        color_hp = (COLOR_VERDE if pct > 0.5                          # Verde si más del 50% de HP
                    else COLOR_AMARILLO if pct > 0.25                 # Amarillo si entre 25% y 50%
                    else COLOR_ROJO)                                   # Rojo si menos del 25%

        cv = tk.Canvas(info, width=80, height=7, bg="#333344", highlightthickness=0)  # Canvas fondo de la barra HP
        cv.pack(anchor="w", pady=(1, 0))                              # Alineado a la izquierda con margen superior
        cv.create_rectangle(0, 0, int(80 * pct), 7, fill=color_hp, outline="")  # Rectángulo de HP proporcional

        tk.Label(info, text=f"HP:{p.hp}/{p.hp_max}",                  # Texto con los valores exactos de HP del personaje
                 font=("Courier New", 7), bg=bg_t, fg=color_hp).pack(anchor="w")

        if clickeable and vivo and callback:                          # Solo vincula clic si es clickeable, vivo y hay callback
            sub.bind("<Button-1>", lambda e, per=p: callback(per))   # Clic en la tarjeta llama al callback con el personaje
            self._bind_hijos(sub, lambda e, per=p: callback(per))    # Vincula el clic a todos los hijos también

        self._lista_equipo(frame, equipo, callback, clickeable, i + 1)  # Recursión para el siguiente personaje

    # ── Lógica de turnos ─────────────────────────────────────────────────────

    def _jugador_ataca(self):
        """
        Ejecuta un turno completo: el jugador ataca primero, luego el hollow contraataca.
        Los botones se bloquean al inicio y se restauran al final si el combate continúa.
        Verifica KO y fin de combate tras cada golpe.
        """
        self.btn_atacar.config(state="disabled")                      # Deshabilita el botón de ataque durante el turno
        self.btn_cambiar.config(state="disabled")                     # Deshabilita el botón de cambio durante el turno

        danio, critico = atacar_jugador(self.p_activo_j, self.p_activo_h)  # Ejecuta el ataque del jugador
        if critico:                                                   # Si resultó ser un golpe crítico
            self._log(f"✨ ¡CRÍTICO! {self.p_activo_j.nombre} inflige {danio} (×2)!")  # Log especial de crítico
        else:                                                         # Si fue un ataque normal sin crítico
            self._log(f"  {self.p_activo_j.nombre} → {danio} daño a {self.p_activo_h.nombre}")  # Log de daño normal

        if not self.p_activo_h.esta_vivo():                           # Verifica si el personaje del hollow cayó KO
            self._procesar_ko_hollow()                                # Procesa el KO: puntaje, transferencia, nuevo activo
            self._actualizar_combate()                                # Redibuja la pantalla con el nuevo estado
            if self._verificar_fin():                                 # Verifica si el combate terminó completamente
                return                                                # Si terminó, no continúa con el contra-ataque

        if self.p_activo_h is not None and self.p_activo_h.esta_vivo():  # El hollow solo ataca si tiene personaje vivo
            danio_h = atacar_hollow(self.p_activo_h, self.p_activo_j)   # Ejecuta el contra-ataque del hollow
            self._log(f"  {self.p_activo_h.nombre} → {danio_h} daño a {self.p_activo_j.nombre}")  # Log del contra-ataque

            if not self.p_activo_j.esta_vivo():                       # Verifica si el personaje del jugador cayó KO
                self._procesar_ko_jugador()                           # Procesa el KO del jugador
                self._actualizar_combate()                            # Redibuja la pantalla
                if self._verificar_fin():                             # Verifica si el combate terminó
                    return                                            # Si terminó, sale

                self._log("  Elige tu próximo personaje.")            # Indica al jugador que debe elegir nuevo personaje
                self.btn_cambiar.config(state="normal")               # Solo activa el cambio (el jugador debe elegir)
                return                                                # Espera a que el jugador elija antes de continuar

        self._actualizar_combate()                                    # Turno completado sin fin: redibuja estado final
        self.btn_atacar.config(state="normal")                        # Reactiva el botón de ataque para el siguiente turno
        self.btn_cambiar.config(state="normal")                       # Reactiva el botón de cambio para el siguiente turno

    def _procesar_ko_hollow(self):
        """
        Procesa el KO de un personaje del hollow: suma puntaje, restaura el personaje,
        lo mueve al equipo del jugador (capturado) y elige el siguiente activo del hollow.
        """
        p = self.p_activo_h                                           # Referencia al personaje del hollow que cayó KO
        self._log(f"  💀 ¡{p.nombre} fue derrotado!")                 # Log del KO del personaje del hollow
        self.puntaje_jugador += 1                                     # Suma 1 punto por capturar un personaje del hollow
        p.restaurar()                                                 # Restaura el HP y limpia el estado KO del personaje
        self.equipo_hollow.remove(p)                                  # Elimina el personaje derrotado del equipo del hollow
        self.equipo_jugador.append(p)                                 # Agrega el personaje capturado al equipo del jugador
        self._log(f"  ★ {p.nombre} se une a tu equipo.")              # Log de captura exitosa del personaje

        vivos_h = filtrar_vivos(self.equipo_hollow)                   # Obtiene lista recursiva de personajes vivos del hollow
        if vivos_h:                                                   # Si quedan personajes vivos en el equipo del hollow
            self.p_activo_h = random.choice(vivos_h)                 # Elige aleatoriamente el siguiente personaje activo
            self._log(f"  Hollow envía: {self.p_activo_h.nombre}")   # Log del nuevo personaje que envía el hollow
        else:                                                         # Si el hollow ya no tiene personajes vivos
            self.p_activo_h = None                                    # Marca que el hollow no tiene personaje activo

    def _procesar_ko_jugador(self):
        """
        Procesa el KO de un personaje del jugador: lo restaura, lo mueve al equipo
        del hollow (perdido) y asigna el siguiente personaje vivo como activo.
        """
        p = self.p_activo_j                                           # Referencia al personaje del jugador que cayó KO
        self._log(f"  💀 {p.nombre} fue derrotado...")                # Log del KO del personaje del jugador
        p.restaurar()                                                 # Restaura el HP y limpia el estado KO
        self.equipo_jugador.remove(p)                                 # Elimina el personaje derrotado del equipo del jugador
        self.equipo_hollow.append(p)                                  # Agrega el personaje perdido al equipo del hollow
        self._log(f"  {p.nombre} pasa al equipo del Hollow.")         # Log de pérdida del personaje

        sig = primer_vivo(self.equipo_jugador)                        # Busca recursivamente el primer personaje vivo
        if sig:                                                       # Si hay al menos un personaje vivo disponible
            self.p_activo_j = sig                                     # Asigna el primer vivo como nuevo personaje activo
            self._log(f"  Enviando a {sig.nombre}")                   # Log del nuevo personaje enviado al combate
        else:                                                         # Si el jugador ya no tiene personajes vivos
            self.p_activo_j = None                                    # Marca que el jugador no tiene personaje activo

    def _verificar_fin(self):
        """
        Verifica si el combate terminó (algún bando sin personajes disponibles).
        Retorna True y llama a _fin_combate si alguno perdió; False si el combate continúa.
        """
        sin_hollow  = (self.p_activo_h is None or contar_vivos(self.equipo_hollow) == 0)   # Sin personajes el hollow perdió
        sin_jugador = (self.p_activo_j is None or contar_vivos(self.equipo_jugador) == 0)  # Sin personajes el jugador perdió

        if sin_hollow:                                                # El jugador venció al hollow eliminando todos sus personajes
            self._fin_combate("jugador")                              # Declara al jugador como ganador del combate
            return True                                               # El combate terminó
        if sin_jugador:                                               # El hollow venció al jugador eliminando todos sus personajes
            self._fin_combate("hollow")                               # Declara al hollow como ganador del combate
            return True                                               # El combate terminó
        return False                                                  # Si ambos tienen personajes el combate continúa

    def _abrir_menu_cambio(self):
        """
        Abre una ventana emergente (Toplevel) con la lista scrollable de personajes vivos del jugador.
        Permite seleccionar uno para reemplazar al personaje activo. Incluye scrollbar y rueda del ratón.
        """
        win = tk.Toplevel(self.root)                                  # Crea ventana secundaria sobre la ventana principal
        win.title("Cambiar personaje")                                # Título de la ventana emergente
        win.configure(bg=COLOR_FONDO)                                 # Aplica el color de fondo del juego
        win.geometry("300x360")                                       # Tamaño fijo de la ventana emergente
        win.grab_set()                                                # Bloquea interacción con la ventana principal

        tk.Label(win, text="Elige un personaje vivo:",               # Instrucción al jugador en la ventana
                 font=F_NORMAL, bg=COLOR_FONDO, fg=COLOR_TEXTO).pack(pady=10)

        canvas = tk.Canvas(win, bg=COLOR_FONDO, highlightthickness=0)  # Canvas desplazable para la lista del menú
        sb = tk.Scrollbar(win, orient="vertical", command=canvas.yview)  # Scrollbar del canvas del menú emergente
        canvas.configure(yscrollcommand=sb.set)                      # Sincroniza canvas y scrollbar del menú
        sb.pack(side="right", fill="y")                               # Scrollbar pegada al borde derecho del menú
        canvas.pack(side="left", fill="both", expand=True, padx=(10, 0))  # Canvas ocupa el resto del espacio

        frame = tk.Frame(canvas, bg=COLOR_FONDO)                      # Frame interior con la lista de personajes del menú
        frame_id = canvas.create_window((0, 0), window=frame, anchor="nw")  # Incrusta el frame en el canvas del menú

        def _on_configure(event):                                     # Actualiza el área desplazable cuando el frame cambia
            canvas.configure(scrollregion=canvas.bbox("all"))         # Recalcula el scrollregion del canvas del menú

        def _on_canvas_resize(event):                                 # Ajusta el ancho del frame al del canvas del menú
            canvas.itemconfig(frame_id, width=event.width)            # Actualiza el ancho del frame interior

        frame.bind("<Configure>", _on_configure)                      # Vincula el reajuste de scroll al frame interior
        canvas.bind("<Configure>", _on_canvas_resize)                 # Vincula el reajuste de ancho al canvas del menú

        def _on_mousewheel(event):                                    # Manejador de rueda del ratón en el menú emergente
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")  # Desplaza según dirección de la rueda

        canvas.bind_all("<MouseWheel>", _on_mousewheel)               # Vincula rueda a nivel global mientras el menú esté abierto

        def _on_close():                                              # Función que se ejecuta al cerrar el menú emergente
            canvas.unbind_all("<MouseWheel>")                         # Desvincula el scroll global al cerrar el menú
            win.destroy()                                             # Destruye la ventana emergente

        win.protocol("WM_DELETE_WINDOW", _on_close)                   # Asigna la función de cierre al botón X de la ventana

        def seleccionar(p):                                           # Función ejecutada al seleccionar un personaje en el menú
            canvas.unbind_all("<MouseWheel>")                         # Desvincula el scroll global antes de cerrar
            win.destroy()                                             # Cierra el menú emergente
            self._cambiar_personaje(p)                                # Efectúa el cambio al personaje seleccionado

        self._lista_equipo(frame, self.equipo_jugador, seleccionar, True, 0)  # Dibuja recursivamente la lista del equipo

    def _cambiar_personaje(self, nuevo):
        """
        Cambia el personaje activo del jugador al indicado.
        Ignora el cambio si es el mismo personaje activo actual o si está KO.
        Reactiva ambos botones, cubriendo el caso de cambio forzado post-KO.
        """
        if nuevo == self.p_activo_j or not nuevo.esta_vivo():         # No hace nada si ya es el activo o si está KO
            return                                                    # Sale sin modificar el estado del combate
        self.p_activo_j = nuevo                                       # Asigna el nuevo personaje seleccionado como activo
        self._log(f"  🔄 Cambias a {nuevo.nombre}")                   # Log del cambio de personaje activo
        self._actualizar_combate()                                    # Redibuja la pantalla con el nuevo personaje activo
        self.btn_atacar.config(state="normal")                        # Reactiva el botón de ataque
        self.btn_cambiar.config(state="normal")                       # Reactiva el botón de cambio

    # ── Fin de combate ───────────────────────────────────────────────────────

    def _fin_combate(self, ganador):
        """
        Gestiona el fin del combate según el ganador.
        Si gana el jugador: registra el hollow, avanza o declara victoria total.
        Si gana el hollow: muestra derrota y reinicia la aplicación.
        En todos los casos detiene la música antes del mensaje final.
        """
        loc = self.loc_actual                                         # Referencia local al diccionario de la ubicación

        if ganador == "jugador":                                      # El jugador derrotó a todos los personajes del hollow
            self.hollows_derrotados.append(loc["hollow"])             # Registra el nombre del hollow vencido en la lista
            self._log(f"\n🏆 ¡Derrotaste a {loc['hollow']}!")         # Log de victoria en este combate

            if len(self.hollows_derrotados) == len(UBICACIONES):      # Si ya se derrotaron todos los hollows del juego
                self._detener_musica()                                # Detiene la música antes del mensaje de victoria total
                messagebox.showinfo(                                  # Muestra el mensaje de victoria total al jugador
                    "¡VICTORIA TOTAL!",
                    f"🎉 {self.nombre_jugador} restauró todas las historias!\n\n"
                    f"Personajes capturados: {self.puntaje_jugador}\n\n"
                    "¡Eres el verdadero Guardián de las Historias!"
                )
                self.__init__(self.root)                              # Reinicia completamente la aplicación desde cero
            else:                                                     # Si aún quedan hollows por vencer
                self._detener_musica()                                # Detiene la música antes del mensaje de victoria parcial
                messagebox.showinfo(                                  # Mensaje de victoria parcial con puntaje actual
                    "¡Victoria!",
                    f"¡Derrotaste a {loc['hollow']}!\n\n"
                    f"Personajes capturados hasta ahora: {self.puntaje_jugador}\n"
                    "Avanza al siguiente Hollow."
                )
                self.ubicacion_actual += 1                            # Incrementa el índice para desbloquear el siguiente nivel
                self.mostrar_mapa()                                   # Vuelve a la pantalla del mapa actualizada

        else:                                                         # El hollow derrotó a todos los personajes del jugador
            self._log(f"\n☠ {loc['hollow']} te venció...")            # Log de derrota en este combate
            self._detener_musica()                                    # Detiene la música antes del mensaje de derrota
            messagebox.showinfo(                                      # Muestra el mensaje de derrota al jugador
                "Derrota",
                f"☠ {loc['hollow']} derrotó a todos tus personajes.\n\n"
                "La aventura ha terminado. ¡Inténtalo de nuevo!"
            )
            self.__init__(self.root)                                  # Reinicia completamente la aplicación desde cero

    # ── Música de fondo ──────────────────────────────────────────────────────

    def _iniciar_musica(self):
        """
        Carga y reproduce en bucle infinito el archivo de música de combate.
        Si pygame no está disponible o el archivo no existe, sale silenciosamente sin error.
        """
        if not PYGAME_DISPONIBLE:                                     # Si pygame no está instalado, sale sin hacer nada
            return                                                    # Sale sin intentar reproducir música
        if not os.path.exists(ARCHIVO_MUSICA):                        # Si el archivo de música no existe en el disco
            return                                                    # Sale sin intentar cargarlo
        pygame.mixer.music.load(ARCHIVO_MUSICA)                       # Carga el archivo MP3 en el mixer de pygame
        pygame.mixer.music.set_volume(0.5)                            # Ajusta el volumen al 50% (rango de 0.0 a 1.0)
        pygame.mixer.music.play(-1)                                   # Reproduce en bucle infinito (-1 = repetir siempre)

    def _detener_musica(self):
        """
        Detiene la reproducción de la música de combate si pygame está disponible.
        Si pygame no está disponible, sale silenciosamente sin generar error.
        """
        if not PYGAME_DISPONIBLE:                                     # Si pygame no está disponible, sale sin hacer nada
            return                                                    # Sale sin intentar detener la música
        pygame.mixer.music.stop()                                     # Detiene completamente la reproducción de la música

    # ══════════════════════════════════════════════════════════════════════════
    #  UTILIDADES INTERNAS
    # ══════════════════════════════════════════════════════════════════════════

    def _limpiar(self):
        """Elimina todos los widgets del contenedor principal para preparar el cambio de pantalla."""
        destruir_widgets(self.contenedor.winfo_children())            # Destruye recursivamente todos los widgets hijos

    def _log(self, msg):
        """Inserta un mensaje de texto en el área de log del combate."""
        insertar_en_log(self.log, [msg])                              # Delega en la función recursiva de inserción

    def _boton(self, parent, texto, cmd, bg):
        """
        Crea y retorna un botón estilizado con la tipografía y colores del juego.
        No lo empaqueta en la pantalla; el código llamador decide cómo posicionarlo.
        """
        return tk.Button(                                             # Crea el botón con el estilo visual del juego
            parent, text=texto, command=cmd,                         # Texto visible y función que se ejecuta al hacer clic
            font=F_NORMAL, bg=bg, fg=COLOR_TEXTO,                    # Tipografía y colores del botón
            relief="flat", padx=14, pady=7,                          # Sin relieve visual, relleno interno horizontal y vertical
            cursor="hand2",                                          # Cursor de mano al pasar el puntero sobre el botón
            activebackground=COLOR_ACENTO,                           # Color de fondo al mantener presionado el botón
            activeforeground=COLOR_TEXTO,                            # Color del texto al mantener presionado el botón
        )


# ─────────────────────────────────────────────────────────────────────────────
#  SECCIÓN 8: FUNCIONES AUXILIARES RECURSIVAS (LIBRES)
# ─────────────────────────────────────────────────────────────────────────────

def _contar_true_dict(valores, i, cuenta):
    """
    Cuenta recursivamente cuántos valores True hay en la lista 'valores'.
    Se usa para verificar cuántos personajes han sido seleccionados en la pantalla de inicio.
    """
    if i >= len(valores):                                            # Caso base: lista completamente recorrida
        return cuenta                                                # Retorna el total de valores True encontrados
    return _contar_true_dict(valores, i + 1,                        # Recursión avanzando al siguiente índice
                             cuenta + (1 if valores[i] else 0))     # Suma 1 si el valor actual es True, 0 si no


def _recolectar_seleccionados(personajes, sel_dict, i, acc):
    """
    Recolecta recursivamente los personajes cuyo nombre está marcado como True en sel_dict.
    Retorna la lista de objetos Personaje que el jugador seleccionó en la pantalla de inicio.
    """
    if i >= len(personajes):                                        # Caso base: todos los personajes fueron evaluados
        return acc                                                  # Retorna la lista acumulada de seleccionados
    p = personajes[i]                                               # Personaje actual a evaluar en esta llamada
    nuevo_acc = acc + [p] if sel_dict.get(p.nombre, False) else acc  # Agrega al acc solo si está seleccionado
    return _recolectar_seleccionados(personajes, sel_dict, i + 1, nuevo_acc)  # Recursión con el acumulado actualizado


def _contar_capturados(equipo, len_original, total_actual):
    """
    Calcula cuántos personajes fueron capturados comparando el tamaño original del equipo
    con el total actual. Retorna 0 si el resultado sería negativo (nunca un número negativo).
    """
    return max(0, total_actual - len_original)                      # Diferencia entre tamaño actual y original (mínimo 0)


# ─────────────────────────────────────────────────────────────────────────────
#  PUNTO DE ENTRADA
# ─────────────────────────────────────────────────────────────────────────────

def main():
    """Función principal: crea la ventana raíz de tkinter, lanza la app y entra al bucle de eventos."""
    root = tk.Tk()                                                   # Crea la ventana principal (raíz) de la aplicación
    EpicAdventureApp(root)                                           # Instancia la aplicación y lanza la pantalla de inicio
    root.mainloop()                                                  # Inicia el bucle de eventos de tkinter (mantiene la ventana)


if __name__ == "__main__":                                           # Solo ejecuta main() si el archivo es el punto de entrada
    main()                                                           # Llama a la función principal para arrancar el juego