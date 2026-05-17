from pydantic import BaseModel


class BookBase(BaseModel):
    titulo: str
    autor: str
    editorial: str
    publicadoEn: int
    categoria: str

class BookCreate(BookBase):
    pass

class BookResponse(BookBase):
    id: int

#Modificación

class LoanCreate(BaseModel):
    idUsuario: int
    numeroInventario: str

class LoanResponse(BaseModel):
    message: str