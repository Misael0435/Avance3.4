import streamlit as st
from collections import deque
import heapq
import time

st.set_page_config(page_title="Buscador de Laberinto", layout="wide")

st.markdown("""
<style>
.grid {
    display: inline-grid;
    gap: 4px;
    padding: 10px;
}
.celda {
    width: 30px;
    height: 30px;
    border-radius: 6px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 15px;
    font-weight: bold;
}
.pared    { background-color: #3d3f4e; }
.libre    { background-color: #9395b5; opacity: 0.5; }
.visitado { background-color: #9395b5; opacity: 0.85; }
.camino   { background-color: #4dabf7; color: white; font-size: 13px; }
</style>
""", unsafe_allow_html=True)


# ── Algoritmos ────────────────────────────────────────────────────────────────

def bfs(maze, inicio, fin, filas, cols):
    cola = deque([inicio])
    visitado = {inicio}
    padre = {inicio: None}
    while cola:
        actual = cola.popleft()
        if actual == fin:
            camino, nodo = [], actual
            while nodo:
                camino.append(nodo)
                nodo = padre[nodo]
            return list(reversed(camino)), visitado
        r, c = actual
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc
            if 0<=nr<filas and 0<=nc<cols and (nr,nc) not in visitado and maze[nr][nc] != 1:
                visitado.add((nr,nc))
                padre[(nr,nc)] = actual
                cola.append((nr,nc))
    return None, visitado


def dfs(maze, inicio, fin, filas, cols):
    pila = [inicio]
    visitado = {inicio}
    padre = {inicio: None}
    while pila:
        actual = pila.pop()
        if actual == fin:
            camino, nodo = [], actual
            while nodo:
                camino.append(nodo)
                nodo = padre[nodo]
            return list(reversed(camino)), visitado
        r, c = actual
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc
            if 0<=nr<filas and 0<=nc<cols and (nr,nc) not in visitado and maze[nr][nc] != 1:
                visitado.add((nr,nc))
                padre[(nr,nc)] = actual
                pila.append((nr,nc))
    return None, visitado


def astar(maze, inicio, fin, filas, cols):
    def heuristica(a, b):
        return abs(a[0]-b[0]) + abs(a[1]-b[1])  # distancia Manhattan

    abierto = [(heuristica(inicio, fin), 0, inicio)]
    visitado = set()
    padre = {inicio: None}
    g = {inicio: 0}

    while abierto:
        f, costo, actual = heapq.heappop(abierto)
        if actual in visitado:
            continue
        visitado.add(actual)
        if actual == fin:
            camino, nodo = [], actual
            while nodo:
                camino.append(nodo)
                nodo = padre[nodo]
            return list(reversed(camino)), visitado
        r, c = actual
        for dr, dc in [(-1,0),(1,0),(0,-1),(0,1)]:
            nr, nc = r+dr, c+dc
            if 0<=nr<filas and 0<=nc<cols and (nr,nc) not in visitado and maze[nr][nc] != 1:
                nuevo_g = costo + 1
                if nuevo_g < g.get((nr,nc), 9999):
                    g[(nr,nc)] = nuevo_g
                    padre[(nr,nc)] = actual
                    heapq.heappush(abierto, (nuevo_g + heuristica((nr,nc), fin), nuevo_g, (nr,nc)))
    return None, visitado


# ── Cargar laberinto ──────────────────────────────────────────────────────────

def cargar_laberinto(contenido):
    lineas = [l.strip() for l in contenido.strip().splitlines() if l.strip()]
    maze = [[int(c) for c in fila] for fila in lineas]
    filas, cols = len(maze), len(maze[0])
    inicio = fin = None
    for r in range(filas):
        for c in range(cols):
            if maze[r][c] == 2: inicio = (r, c)
            if maze[r][c] == 3: fin = (r, c)
    return maze, filas, cols, inicio, fin


# ── Dibujar laberinto ─────────────────────────────────────────────────────────

def dibujar(maze, filas, cols, camino, visitado, inicio, fin):
    camino_set = set(camino)
    html = f'<div class="grid" style="grid-template-columns: repeat({cols}, 30px);">'
    for r in range(filas):
        for c in range(cols):
            pos = (r, c)
            if pos == inicio:
                html += '<div class="celda">🚀</div>'
            elif pos == fin:
                html += '<div class="celda">🏁</div>'
            elif pos in camino_set:
                html += '<div class="celda camino">◆</div>'
            elif pos in visitado and maze[r][c] != 1:
                html += '<div class="celda visitado"></div>'
            elif maze[r][c] == 1:
                html += '<div class="celda pared"></div>'
            else:
                html += '<div class="celda libre"></div>'
    html += '</div>'
    return html


# ── Sidebar ───────────────────────────────────────────────────────────────────

with st.sidebar:
    st.header("Opciones")
    archivo   = st.file_uploader("Subir laberinto (.txt)", type=["txt"])
    algoritmo = st.selectbox("Selecciona el algoritmo", ["BFS", "DFS", "A*"])
    resolver  = st.button("Resolver Laberinto", use_container_width=True)
    reiniciar = st.button("Reiniciar",          use_container_width=True)


# ── Estado ────────────────────────────────────────────────────────────────────

if "camino"   not in st.session_state: st.session_state.camino   = []
if "visitado" not in st.session_state: st.session_state.visitado = set()
if "resuelto" not in st.session_state: st.session_state.resuelto = False
if "tiempo"   not in st.session_state: st.session_state.tiempo   = 0.0
if "algo"     not in st.session_state: st.session_state.algo     = ""

if reiniciar:
    st.session_state.camino   = []
    st.session_state.visitado = set()
    st.session_state.resuelto = False
    st.rerun()


# ── Cargar maze ───────────────────────────────────────────────────────────────

maze = filas = cols = inicio = fin = None

if archivo:
    try:
        contenido = archivo.read().decode("utf-8")
        maze, filas, cols, inicio, fin = cargar_laberinto(contenido)
        if inicio is None or fin is None:
            st.error("No se encontró inicio (2) o meta (3) en el archivo.")
            maze = None
        else:
            st.sidebar.caption(f"Laberinto {filas}×{cols}  |  Inicio {inicio}  |  Meta {fin}")
    except Exception as e:
        st.error(f"Error al leer el archivo: {e}")
else:
    st.info("👈 Sube un archivo .txt desde el panel izquierdo para comenzar.")


# ── Resolver ──────────────────────────────────────────────────────────────────

if resolver and maze:
    fns = {"BFS": bfs, "DFS": dfs, "A*": astar}
    t0 = time.time()
    camino, visitado = fns[algoritmo](maze, inicio, fin, filas, cols)
    elapsed = time.time() - t0

    st.session_state.camino   = camino or []
    st.session_state.visitado = visitado
    st.session_state.resuelto = camino is not None
    st.session_state.tiempo   = elapsed
    st.session_state.algo     = algoritmo


# ── Mostrar ───────────────────────────────────────────────────────────────────

if maze:
    if st.session_state.resuelto:
        pasos = len(st.session_state.camino)
        t     = st.session_state.tiempo
        algo  = st.session_state.algo

        colores = {"BFS": "#51cf66", "DFS": "#4dabf7", "A*": "#f59f00"}
        color   = colores.get(algo, "#888")

        # Encabezado igual al screenshot
        st.markdown(
            f'<div style="background:{color};color:white;font-weight:bold;'
            f'padding:10px 18px;border-radius:8px;font-size:1rem;'
            f'display:inline-block;margin-bottom:14px">'
            f'{algo} resuelto en {t:.6f} s | Pasos: {pasos}</div>',
            unsafe_allow_html=True
        )

    st.markdown(
        dibujar(maze, filas, cols,
                st.session_state.camino,
                st.session_state.visitado,
                inicio, fin),
        unsafe_allow_html=True
    )

    if st.session_state.resuelto:
        st.success(f"¡Camino encontrado con {st.session_state.algo}!")