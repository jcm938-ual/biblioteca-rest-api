import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from mysql.connector.abstracts import MySQLConnectionAbstract
from database import get_db
from models import BookCreate, BookResponse, LoanCreate, LoanResponse

# Creamos un router. Sirve para agrupar endpoints.
# En main.py se conecta este router con /books.
router = APIRouter()
# Logger para mostrar mensajes en los logs de Docker/Uvicorn.
logger = logging.getLogger("uvicorn")

# Valores por defecto para la paginación.
DEFAULT_PAGE_SIZE = 5
MAX_PAGE_SIZE = 100


# ---------------------------------------------------------
# GET /books
# Devuelve una lista de libros.
# Puede filtrar por título, autor o categoría.
# También permite paginación.
# ---------------------------------------------------------
@router.get("/", response_model=list[BookResponse])
async def list_books(
    titulo: Optional[str] = Query(default=None, description="Filtrar por título (coincidencia parcial)"),
    autor: Optional[str] = Query(default=None, description="Filtrar por autor (coincidencia parcial)"),
    categoria: Optional[str] = Query(default=None, description="Filtrar por categoría"),
    page: int = Query(default=1, ge=1, description="Número de página (base 1)"),
    pageSize: int = Query(default=DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE, description="Resultados por página"),
    conn: MySQLConnectionAbstract = Depends(get_db),
):
    # Mensaje para logs
    logger.info("GET /books - titulo=%r autor=%r categoria=%r page=%d pageSize=%d", titulo, autor, categoria, page, pageSize)

    # Consulta base. WHERE 1=1 permite añadir filtros después fácilmente.
    query = "SELECT id, titulo, autor, editorial, publicadoEn, categoria FROM Libro WHERE 1=1"

    # Lista donde se guardan los parámetros SQL
    params = []

    # Filtrar por título
    if titulo:
        query += " AND titulo LIKE %s"
        params.append(f"%{titulo}%")
    # Filtrar por autor
    if autor:
        query += " AND autor LIKE %s"
        params.append(f"%{autor}%")
    # Filtrar por categoría
    if categoria:
        query += " AND categoria = %s"
        params.append(categoria)

    # Calcular desde qué fila empezar
    offset = (page - 1) * pageSize
    # Añadir paginación
    query += " LIMIT %s OFFSET %s"
    params.extend([pageSize, offset])

    # Crear cursor
    cursor = conn.cursor(dictionary=True)

    # Ejecutar consulta SQL
    cursor.execute(query, tuple(params))

    # Obtener todos los libros
    rows = cursor.fetchall()

    # Cerrar cursor
    cursor.close()

    # Devolver resultado
    return rows

# ---------------------------------------------------------
# GET /books/{book_id}
# Devuelve un libro concreto por su ID.
# ---------------------------------------------------------
@router.get("/{book_id}", response_model=BookResponse)
async def get_book(book_id: int, conn: MySQLConnectionAbstract = Depends(get_db)):

     # Mensaje para logs
    logger.info("GET /books/%d", book_id)
    
    # Creamos cursor para ejecutar SQL
    cursor = conn.cursor(dictionary=True)

    # Consulta SQL
    cursor.execute(
        "SELECT id, titulo, autor, editorial, publicadoEn, categoria FROM Libro WHERE id = %s",
        (book_id,),
    )

    # Obtenemos una fila
    row = cursor.fetchone()

    # Si no existe el libro -> error 404
    if row is None:
        logger.warning("GET /books/%d - not found", book_id)
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Libro no encontrado. ")
    return row

# ---------------------------------------------------------
# POST /books
# Crea un nuevo libro en la base de datos.
# Recibe los datos del libro en formato JSON.
# ---------------------------------------------------------
@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def create_book(book: BookCreate, conn: MySQLConnectionAbstract = Depends(get_db)):

    # Mensaje para logs
    logger.info("POST /books - creating new book")
    # Creamos cursor para ejecutar SQL
    cursor = conn.cursor(dictionary=True)
    # Consulta SQL para insertar un nuevo libro
    query = "INSERT INTO Libro (titulo, autor, editorial, publicadoEn, categoria) VALUES (%s, %s, %s, %s, %s)"

    # Valores que se van a insertar
    values = (book.titulo, book.autor, book.editorial, book.publicadoEn, book.categoria)
    # Ejecutamos la consulta
    cursor.execute(query, values)
    # Guardamos cambios en la base de datos 
    conn.commit()
    # Obtenemos el ID generado automáticamente
    new_id = cursor.lastrowid

    # Buscamos el libro recién creado
    cursor.execute(
        "SELECT id, titulo, autor, editorial, publicadoEn, categoria FROM Libro WHERE id = %s",
        (new_id,)
    )
    # Obtenemos el libro creado
    new_book = cursor.fetchone()
    # Cerramos cursor
    cursor.close()
    # Devolvemos el libro creado
    return new_book

# ---------------------------------------------------------
# PUT /books/{book_id}
# Actualiza un libro existente usando su ID.
# Recibe los nuevos datos del libro en formato JSON.
# ---------------------------------------------------------
@router.put("/{book_id}", response_model=BookResponse)
async def update_book(book_id: int, book: BookCreate, conn: MySQLConnectionAbstract = Depends(get_db)):
    # Mensaje para logs
    logger.info("PUT /books/%d", book_id)
    # Creamos cursor para ejecutar SQL
    cursor = conn.cursor(dictionary=True)
    # Consulta SQL para actualizar el libro
    query = """
        UPDATE Libro
        SET titulo = %s,
            autor = %s,
            editorial = %s,
            publicadoEn = %s,
            categoria = %s
        WHERE id = %s
    """
    # Valores nuevos que se van a guardar
    values = (
        book.titulo,
        book.autor,
        book.editorial,
        book.publicadoEn,
        book.categoria,
        book_id
    )
    # Ejecutamos la consulta
    cursor.execute(query, values)
    # Guardamos cambios en la base de datos
    conn.commit()
    # Buscamos el libro actualizado
    cursor.execute(
        "SELECT id, titulo, autor, editorial, publicadoEn, categoria FROM Libro WHERE id = %s",
        (book_id,)
    )
    # Obtenemos el libro actualizado
    updated_book = cursor.fetchone()
    # Cerramos cursor
    cursor.close()
    # Si no existe el libro -> error 404
    if updated_book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Libro no encontrado. "
        )

    return updated_book

# ---------------------------------------------------------
# DELETE /books/{book_id}
# Elimina un libro de la base de datos usando su ID.
# ---------------------------------------------------------
@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: int, conn: MySQLConnectionAbstract = Depends(get_db)):
    # Mensaje para logs
    logger.info("DELETE /books/%d", book_id)
    # Creamos cursor para ejecutar SQL
    cursor = conn.cursor()
    # Consulta SQL para eliminar el libro
    cursor.execute(
        "DELETE FROM Libro WHERE id = %s",
        (book_id,)
    )
    # Guardamos cambios en la base de datos
    conn.commit()

    # rowcount indica cuántas filas se han eliminado
    # Si es 0 -> el libro no existía
    if cursor.rowcount == 0:
        cursor.close()

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Libro no encontrado. "
        )
    # Cerramos cursor
    cursor.close()
    
    # Código 204 -> operación correcta sin devolver contenido
    return

# ---------------------------------------------------------
# POST /loans
# Crea un nuevo préstamo.   MODIFICACIÓN -> models.py
# Recibe el ID del usuario y el número de inventario.
# ---------------------------------------------------------
@router.post("/loans", response_model=LoanResponse)
async def create_loan(loan: LoanCreate, conn: MySQLConnectionAbstract = Depends(get_db)):
    # Mensaje para logs
    logger.info("POST /loans")
    # Creamos cursor para ejecutar SQL
    cursor = conn.cursor()
    # Consulta SQL para crear un préstamo
    query = """
        INSERT INTO Prestamo (
            numeroInventario,
            idUsuario,
            fechaPrestamo,
            fechaLimite,
            fechaDevolucion
        )
        VALUES (
            %s,
            %s,
            NOW(),
            DATE_ADD(NOW(), INTERVAL 14 DAY),
            NULL
        )
    """
    # Valores que se van a insertar
    values = (
        loan.numeroInventario,
        loan.idUsuario
    )
    # Ejecutamos la consulta
    cursor.execute(query, values)
    # Guardamos cambios en la base de datos
    conn.commit()
    # Cerramos cursor
    cursor.close()
    # Devolvemos mensaje de éxito
    return {
        "message": "Préstamo creado correctamente. "
    }

# ---------------------------------------------------------
# POST /loans/return
# Registra la devolución de un préstamo.
# Recibe el ID del usuario y el número de inventario.
# ---------------------------------------------------------
@router.post("/loans/return", response_model=LoanResponse)
async def return_loan(loan: LoanCreate, conn: MySQLConnectionAbstract = Depends(get_db)):
    # Mensaje para logs
    logger.info("POST /loans/return")
    # Creamos cursor para ejecutar SQL
    cursor = conn.cursor()
    # Consulta SQL para actualizar la devolución
    query = """
        UPDATE Prestamo
        SET fechaDevolucion = NOW()
        WHERE numeroInventario = %s
        AND idUsuario = %s
        AND fechaDevolucion IS NULL
    """
    # Valores que se usarán en la consulta
    values = (
    loan.numeroInventario,
    loan.idUsuario
    )
    # Ejecutamos la consulta
    cursor.execute(query, values)
    # Guardamos cambios en la base de datos
    conn.commit()
    # rowcount indica cuántas filas se han actualizado
    # Si es 0 -> no existía un préstamo activo
    if cursor.rowcount == 0:
        cursor.close()

        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Préstamo no encontrado. "
        )
    # Cerramos cursor
    cursor.close()
    # Devolvemos mensaje de éxito
    return {
        "message": "Libro devuelto correctamente. "
    }