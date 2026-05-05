from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3
from typing import Optional, List

app = FastAPI(title="API de Tareas con Base de Datos")

# Modelo de datos (lo que el cliente envía)
class Tarea(BaseModel):
    titulo: str
    descripcion: Optional[str] = None
    completada: bool = False

# Modelo para respuesta (lo que el servidor devuelve)
class TareaResponse(BaseModel):
    id: int
    titulo: str
    descripcion: Optional[str] = None
    completada: bool

# ----- CONEXIÓN A LA BASE DE DATOS -----
def get_db():
    """Crea y retorna una conexión a la BD"""
    conn = sqlite3.connect("tareas.db")
    conn.row_factory = sqlite3.Row  # Permite acceder por nombre de columna
    return conn

# Crear la tabla al iniciar
conn = get_db()
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS tareas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo TEXT NOT NULL,
        descripcion TEXT,
        completada BOOLEAN DEFAULT 0
    )
""")
conn.commit()
conn.close()

# ----- ENDPOINTS -----

@app.get("/")
def inicio():
    return {"mensaje": "API de Tareas con BD - Tus tareas ya no se pierden"}

@app.get("/tareas", response_model=List[TareaResponse])
def obtener_todas():
    """Obtiene todas las tareas guardadas"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, titulo, descripcion, completada FROM tareas")
    tareas = cursor.fetchall()
    conn.close()
    
    return [{"id": t["id"], "titulo": t["titulo"], 
             "descripcion": t["descripcion"], "completada": bool(t["completada"])} 
            for t in tareas]

@app.get("/tareas/{tarea_id}", response_model=TareaResponse)
def obtener_una(tarea_id: int):
    """Obtiene una tarea específica por su ID"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, titulo, descripcion, completada FROM tareas WHERE id = ?", (tarea_id,))
    tarea = cursor.fetchone()
    conn.close()
    
    if not tarea:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    
    return {"id": tarea["id"], "titulo": tarea["titulo"], 
            "descripcion": tarea["descripcion"], 
            "completada": bool(tarea["completada"])}

@app.post("/tareas", status_code=201)
def crear_tarea(tarea: Tarea):
    """Crea una nueva tarea"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO tareas (titulo, descripcion, completada) VALUES (?, ?, ?)",
        (tarea.titulo, tarea.descripcion, tarea.completada)
    )
    conn.commit()
    nuevo_id = cursor.lastrowid
    conn.close()
    
    return {"mensaje": "Tarea creada exitosamente", "id": nuevo_id}

@app.put("/tareas/{tarea_id}")
def actualizar_tarea(tarea_id: int, tarea: Tarea):
    """Actualiza una tarea completa"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE tareas SET titulo = ?, descripcion = ?, completada = ? WHERE id = ?",
        (tarea.titulo, tarea.descripcion, tarea.completada, tarea_id)
    )
    conn.commit()
    filas_afectadas = cursor.rowcount
    conn.close()
    
    if filas_afectadas == 0:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    
    return {"mensaje": "Tarea actualizada"}

@app.patch("/tareas/{tarea_id}/completar")
def completar_tarea(tarea_id: int):
    """Marca una tarea como completada"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE tareas SET completada = 1 WHERE id = ?", (tarea_id,))
    conn.commit()
    filas_afectadas = cursor.rowcount
    conn.close()
    
    if filas_afectadas == 0:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    
    return {"mensaje": f"Tarea {tarea_id} marcada como completada"}

@app.delete("/tareas/{tarea_id}")
def eliminar_tarea(tarea_id: int):
    """Elimina una tarea"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tareas WHERE id = ?", (tarea_id,))
    conn.commit()
    filas_afectadas = cursor.rowcount
    conn.close()
    
    if filas_afectadas == 0:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    
    return {"mensaje": f"Tarea {tarea_id} eliminada"}