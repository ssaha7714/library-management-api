from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional
from sqlalchemy.orm import Session
from database import engine, Base, get_db, DBBook

# Create the database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Library Management API",
    description="Sample APIs for a library management system giving current available book stocks.",
    version="1.0.0"
)

class Book(BaseModel):
    id: Optional[int] = None
    title: str
    author: str
    published_year: Optional[str] = None
    available_stock: int
    total_stock: int
    isbn: Optional[str] = None

    class Config:
        from_attributes = True

@app.get("/books", response_model=List[Book], response_model_exclude_none=True)
def get_all_books(db: Session = Depends(get_db)):
    """Retrieve a list of all books in the library."""
    return db.query(DBBook).all()

@app.get("/books/available", response_model=List[Book], response_model_exclude_none=True)
def get_available_books(db: Session = Depends(get_db)):
    """Retrieve only the books that currently have stock > 0."""
    return db.query(DBBook).filter(DBBook.available_stock > 0).all()

@app.get("/books/{book_id}", response_model=Book, response_model_exclude_none=True)
def get_book(book_id: int, db: Session = Depends(get_db)):
    """Retrieve details for a specific book by ID."""
    book = db.query(DBBook).filter(DBBook.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@app.post("/books", response_model=Book, status_code=201, response_model_exclude_none=True)
def add_book(book: Book, db: Session = Depends(get_db)):
    """Add a new book to the library."""
    if book.id is not None:
        existing = db.query(DBBook).filter(DBBook.id == book.id).first()
        if existing:
            raise HTTPException(status_code=400, detail="Book already exists with this ID. Use PUT to update.")
    
    db_book = DBBook(**book.model_dump(exclude={"id"} if book.id is None else {}))
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

@app.put("/books/{book_id}", response_model=Book, response_model_exclude_none=True)
def update_book(book_id: int, updated_book: Book, db: Session = Depends(get_db)):
    """Update details of an existing book."""
    db_book = db.query(DBBook).filter(DBBook.id == book_id).first()
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    if updated_book.id is None:
        updated_book.id = book_id
    elif book_id != updated_book.id:
        raise HTTPException(status_code=400, detail="Path ID and body ID must match")
        
    for key, value in updated_book.model_dump().items():
        setattr(db_book, key, value)
        
    db.commit()
    db.refresh(db_book)
    return db_book

@app.delete("/books/{book_id}", status_code=204)
def delete_book(book_id: int, db: Session = Depends(get_db)):
    """Delete a book from the library."""
    db_book = db.query(DBBook).filter(DBBook.id == book_id).first()
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    db.delete(db_book)
    db.commit()
    return None

@app.post("/books/{book_id}/borrow")
def borrow_book(book_id: int, db: Session = Depends(get_db)):
    """Borrow a book, decreasing its available stock by 1."""
    db_book = db.query(DBBook).filter(DBBook.id == book_id).first()
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    if db_book.available_stock <= 0:
        raise HTTPException(status_code=400, detail="Book currently out of stock")
        
    db_book.available_stock -= 1
    db.commit()
    db.refresh(db_book)
    return {"message": f"Successfully borrowed '{db_book.title}'", "available_stock": db_book.available_stock}

@app.post("/books/{book_id}/return")
def return_book(book_id: int, db: Session = Depends(get_db)):
    """Return a book, increasing its available stock by 1."""
    db_book = db.query(DBBook).filter(DBBook.id == book_id).first()
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    if db_book.available_stock >= db_book.total_stock:
        raise HTTPException(status_code=400, detail="Cannot return more books than total stock")
        
    db_book.available_stock += 1
    db.commit()
    db.refresh(db_book)
    return {"message": f"Successfully returned '{db_book.title}'", "available_stock": db_book.available_stock}
