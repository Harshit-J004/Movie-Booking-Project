from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Table
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session, relationship
from pydantic import BaseModel
from datetime import datetime, timedelta
from typing import List, Optional
import threading
from collections import defaultdict

SQLALCHEMY_DATABASE_URL = "sqlite:///./movie_booking.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Theater(Base):
    __tablename__ = "theaters"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    location = Column(String)
    total_halls = Column(Integer)
    
    halls = relationship("Hall", back_populates="theater")

class Hall(Base):
    __tablename__ = "halls"
    
    id = Column(Integer, primary_key=True, index=True)
    hall_number = Column(Integer)
    theater_id = Column(Integer, ForeignKey("theaters.id"))
    total_rows = Column(Integer)
    seats_per_row = Column(Integer, default=6)
    
    theater = relationship("Theater", back_populates="halls")
    shows = relationship("Show", back_populates="hall")

class Movie(Base):
    __tablename__ = "movies"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    duration = Column(Integer) 
    genre = Column(String)
    rating = Column(String)
    price = Column(Float)
    
    shows = relationship("Show", back_populates="movie")

class Show(Base):
    __tablename__ = "shows"
    
    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(Integer, ForeignKey("movies.id"))
    hall_id = Column(Integer, ForeignKey("halls.id"))
    show_time = Column(DateTime)
    
    movie = relationship("Movie", back_populates="shows")
    hall = relationship("Hall", back_populates="shows")
    bookings = relationship("Booking", back_populates="show")

class Booking(Base):
    __tablename__ = "bookings"
    
    id = Column(Integer, primary_key=True, index=True)
    show_id = Column(Integer, ForeignKey("shows.id"))
    customer_name = Column(String)
    customer_email = Column(String)
    seats_booked = Column(String)  
    booking_time = Column(DateTime, default=datetime.utcnow)
    total_amount = Column(Float)
    
    show = relationship("Show", back_populates="bookings")

Base.metadata.create_all(bind=engine)

class TheaterCreate(BaseModel):
    name: str
    location: str
    total_halls: int

class TheaterResponse(BaseModel):
    id: int
    name: str
    location: str
    total_halls: int
    
    class Config:
        from_attributes = True

class HallCreate(BaseModel):
    hall_number: int
    theater_id: int
    total_rows: int
    seats_per_row: int = 6

class HallResponse(BaseModel):
    id: int
    hall_number: int
    theater_id: int
    total_rows: int
    seats_per_row: int
    
    class Config:
        from_attributes = True

class MovieCreate(BaseModel):
    title: str
    duration: int
    genre: str
    rating: str
    price: float

class MovieResponse(BaseModel):
    id: int
    title: str
    duration: int
    genre: str
    rating: str
    price: float
    
    class Config:
        from_attributes = True

class ShowCreate(BaseModel):
    movie_id: int
    hall_id: int
    show_time: datetime

class ShowResponse(BaseModel):
    id: int
    movie_id: int
    hall_id: int
    show_time: datetime
    movie: MovieResponse
    hall: HallResponse
    
    class Config:
        from_attributes = True

class SeatLayout(BaseModel):
    row: int
    seat: int
    is_booked: bool

class BookingCreate(BaseModel):
    show_id: int
    customer_name: str
    customer_email: str
    seats: List[dict] 

class BookingResponse(BaseModel):
    id: int
    show_id: int
    customer_name: str
    customer_email: str
    seats_booked: str
    booking_time: datetime
    total_amount: float
    
    class Config:
        from_attributes = True

class BookingRecommendation(BaseModel):
    show_id: int
    movie_title: str
    show_time: datetime
    available_seats: int

app = FastAPI(title="Movie Ticket Booking System", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

booking_lock = threading.Lock()
booking_cache = defaultdict(set)  

@app.post("/theaters/", response_model=TheaterResponse)
def create_theater(theater: TheaterCreate, db: Session = Depends(get_db)):
    db_theater = Theater(**theater.dict())
    db.add(db_theater)
    db.commit()
    db.refresh(db_theater)
    return db_theater

@app.get("/theaters/", response_model=List[TheaterResponse])
def get_theaters(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    theaters = db.query(Theater).offset(skip).limit(limit).all()
    return theaters

@app.get("/theaters/{theater_id}", response_model=TheaterResponse)
def get_theater(theater_id: int, db: Session = Depends(get_db)):
    theater = db.query(Theater).filter(Theater.id == theater_id).first()
    if theater is None:
        raise HTTPException(status_code=404, detail="Theater not found")
    return theater

@app.post("/halls/", response_model=HallResponse)
def create_hall(hall: HallCreate, db: Session = Depends(get_db)):
    theater = db.query(Theater).filter(Theater.id == hall.theater_id).first()
    if not theater:
        raise HTTPException(status_code=404, detail="Theater not found")
    
    if hall.seats_per_row < 6:
        raise HTTPException(status_code=400, detail="Each row must have at least 6 seats")
    
    db_hall = Hall(**hall.dict())
    db.add(db_hall)
    db.commit()
    db.refresh(db_hall)
    return db_hall

@app.get("/halls/", response_model=List[HallResponse])
def get_halls(theater_id: Optional[int] = None, db: Session = Depends(get_db)):
    query = db.query(Hall)
    if theater_id:
        query = query.filter(Hall.theater_id == theater_id)
    return query.all()

@app.post("/movies/", response_model=MovieResponse)
def create_movie(movie: MovieCreate, db: Session = Depends(get_db)):
    db_movie = Movie(**movie.dict())
    db.add(db_movie)
    db.commit()
    db.refresh(db_movie)
    return db_movie

@app.get("/movies/", response_model=List[MovieResponse])
def get_movies(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    movies = db.query(Movie).offset(skip).limit(limit).all()
    return movies

@app.get("/movies/{movie_id}", response_model=MovieResponse)
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if movie is None:
        raise HTTPException(status_code=404, detail="Movie not found")
    return movie

@app.post("/shows/", response_model=ShowResponse)
def create_show(show: ShowCreate, db: Session = Depends(get_db)):
    # Validate movie and hall exist
    movie = db.query(Movie).filter(Movie.id == show.movie_id).first()
    hall = db.query(Hall).filter(Hall.id == show.hall_id).first()
    
    if not movie:
        raise HTTPException(status_code=404, detail="Movie not found")
    if not hall:
        raise HTTPException(status_code=404, detail="Hall not found")
    
    db_show = Show(**show.dict())
    db.add(db_show)
    db.commit()
    db.refresh(db_show)
    return db_show

@app.get("/shows/", response_model=List[ShowResponse])
def get_shows(movie_id: Optional[int] = None, hall_id: Optional[int] = None, 
              date: Optional[str] = None, db: Session = Depends(get_db)):
    query = db.query(Show)
    
    if movie_id:
        query = query.filter(Show.movie_id == movie_id)
    if hall_id:
        query = query.filter(Show.hall_id == hall_id)
    if date:
        try:
            target_date = datetime.strptime(date, "%Y-%m-%d").date()
            query = query.filter(Show.show_time >= target_date, 
                               Show.show_time < target_date + timedelta(days=1))
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    
    return query.all()

@app.get("/shows/{show_id}/seats")
def get_seat_layout(show_id: int, db: Session = Depends(get_db)):
    show = db.query(Show).filter(Show.id == show_id).first()
    if not show:
        raise HTTPException(status_code=404, detail="Show not found")
    
    hall = show.hall
    
    booked_seats = set()
    bookings = db.query(Booking).filter(Booking.show_id == show_id).all()
    
    for booking in bookings:
        seats = eval(booking.seats_booked) 
        for seat in seats:
            booked_seats.add(f"{seat['row']}-{seat['seat']}")
    
    layout = []
    for row in range(1, hall.total_rows + 1):
        for seat in range(1, hall.seats_per_row + 1):
            seat_id = f"{row}-{seat}"
            layout.append({
                "row": row,
                "seat": seat,
                "is_booked": seat_id in booked_seats
            })
    
    return {
        "show_id": show_id,
        "hall_layout": {
            "total_rows": hall.total_rows,
            "seats_per_row": hall.seats_per_row
        },
        "seats": layout,
        "movie": show.movie,
        "show_time": show.show_time
    }

@app.post("/bookings/", response_model=BookingResponse)
def create_booking(booking: BookingCreate, db: Session = Depends(get_db)):
    with booking_lock:
        show = db.query(Show).filter(Show.id == booking.show_id).first()
        if not show:
            raise HTTPException(status_code=404, detail="Show not found")
        
        booked_seats = set()
        existing_bookings = db.query(Booking).filter(Booking.show_id == booking.show_id).all()
        
        for existing_booking in existing_bookings:
            seats = eval(existing_booking.seats_booked)
            for seat in seats:
                booked_seats.add(f"{seat['row']}-{seat['seat']}")
        
        for seat in booking.seats:
            seat_id = f"{seat['row']}-{seat['seat']}"
            if seat_id in booked_seats:
                raise HTTPException(status_code=400, 
                                  detail=f"Seat Row {seat['row']}, Seat {seat['seat']} is already booked")
            
            if seat['row'] > show.hall.total_rows or seat['seat'] > show.hall.seats_per_row:
                raise HTTPException(status_code=400, 
                                  detail=f"Invalid seat: Row {seat['row']}, Seat {seat['seat']}")
        
        total_amount = len(booking.seats) * show.movie.price
        
        db_booking = Booking(
            show_id=booking.show_id,
            customer_name=booking.customer_name,
            customer_email=booking.customer_email,
            seats_booked=str(booking.seats),
            total_amount=total_amount
        )
        
        db.add(db_booking)
        db.commit()
        db.refresh(db_booking)
        
        return db_booking

@app.get("/bookings/", response_model=List[BookingResponse])
def get_bookings(customer_email: Optional[str] = None, show_id: Optional[int] = None, 
                db: Session = Depends(get_db)):
    query = db.query(Booking)
    
    if customer_email:
        query = query.filter(Booking.customer_email == customer_email)
    if show_id:
        query = query.filter(Booking.show_id == show_id)
    
    return query.all()

@app.get("/shows/{show_id}/group-booking-suggestions")
def get_group_booking_suggestions(show_id: int, group_size: int, db: Session = Depends(get_db)):
    show = db.query(Show).filter(Show.id == show_id).first()
    if not show:
        raise HTTPException(status_code=404, detail="Show not found")
    
    booked_seats = set()
    bookings = db.query(Booking).filter(Booking.show_id == show_id).all()
    
    for booking in bookings:
        seats = eval(booking.seats_booked)
        for seat in seats:
            booked_seats.add(f"{seat['row']}-{seat['seat']}")
    
    suggestions = []
    hall = show.hall
    
    for row in range(1, hall.total_rows + 1):
        consecutive_count = 0
        start_seat = None
        
        for seat in range(1, hall.seats_per_row + 1):
            seat_id = f"{row}-{seat}"
            
            if seat_id not in booked_seats:
                if consecutive_count == 0:
                    start_seat = seat
                consecutive_count += 1
                
                if consecutive_count >= group_size:
                    suggestions.append({
                        "row": row,
                        "start_seat": start_seat,
                        "end_seat": seat,
                        "seats": [{"row": row, "seat": s} for s in range(start_seat, seat + 1)]
                    })
                    break
            else:
                consecutive_count = 0
                start_seat = None
    
    return {
        "show_id": show_id,
        "group_size": group_size,
        "suggestions": suggestions,
        "alternative_shows": get_alternative_shows(show.movie_id, show_id, group_size, db)
    }

def get_alternative_shows(movie_id: int, current_show_id: int, group_size: int, db: Session):
    """Get alternative shows for the same movie with better availability"""
    alternative_shows = db.query(Show).filter(
        Show.movie_id == movie_id,
        Show.id != current_show_id,
        Show.show_time > datetime.utcnow()
    ).limit(5).all()
    
    recommendations = []
    for show in alternative_shows:
        booked_seats = set()
        bookings = db.query(Booking).filter(Booking.show_id == show.id).all()
        
        for booking in bookings:
            seats = eval(booking.seats_booked)
            for seat in seats:
                booked_seats.add(f"{seat['row']}-{seat['seat']}")
        
        total_seats = show.hall.total_rows * show.hall.seats_per_row
        available_seats = total_seats - len(booked_seats)
        
        if available_seats >= group_size:
            recommendations.append(BookingRecommendation(
                show_id=show.id,
                movie_title=show.movie.title,
                show_time=show.show_time,
                available_seats=available_seats
            ))
    
    return recommendations

@app.get("/analytics/movie-bookings")
def get_movie_booking_analytics(movie_id: Optional[int] = None, 
                               start_date: Optional[str] = None,
                               end_date: Optional[str] = None,
                               db: Session = Depends(get_db)):
    
    query = db.query(Booking).join(Show).join(Movie)
    
    if movie_id:
        query = query.filter(Movie.id == movie_id)
    
    if start_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            query = query.filter(Booking.booking_time >= start)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid start_date format. Use YYYY-MM-DD")
    
    if end_date:
        try:
            end = datetime.strptime(end_date, "%Y-%m-%d") + timedelta(days=1)
            query = query.filter(Booking.booking_time < end)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid end_date format. Use YYYY-MM-DD")
    
    bookings = query.all()
    
    total_bookings = len(bookings)
    total_revenue = sum(booking.total_amount for booking in bookings)
    total_tickets = sum(len(eval(booking.seats_booked)) for booking in bookings)
    
    movie_stats = defaultdict(lambda: {"bookings": 0, "revenue": 0, "tickets": 0})
    
    for booking in bookings:
        movie_title = booking.show.movie.title
        movie_stats[movie_title]["bookings"] += 1
        movie_stats[movie_title]["revenue"] += booking.total_amount
        movie_stats[movie_title]["tickets"] += len(eval(booking.seats_booked))
    
    return {
        "total_bookings": total_bookings,
        "total_revenue": total_revenue,
        "total_tickets": total_tickets,
        "average_revenue_per_booking": total_revenue / total_bookings if total_bookings > 0 else 0,
        "movie_wise_stats": dict(movie_stats)
    }

@app.get("/")
def read_root():
    return {"message": "Movie Ticket Booking System API is running!"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)