# Movie Ticket Booking System API

A complete movie ticket booking system built with FastAPI and SQLite. Features multiple theaters, configurable movie halls, show scheduling, smart seat booking with group recommendations, and booking analytics.

## Features

- **Theater & Hall Management**: Register theaters with multiple halls, customizable seating
- **Movie Management**: Add movies with pricing, genre, duration details  
- **Show Scheduling**: Multiple shows per day across different halls
- **Smart Seat Booking**: Real-time availability, group booking suggestions
- **Concurrent Protection**: Thread-safe booking prevents double bookings
- **Analytics Dashboard**: Revenue tracking and booking statistics
- **Flexible Configuration**: Variable rows and seats per hall (minimum 6 seats per row)

## Quick Start

**Prerequisites**: Python 3.8+

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the server
uvicorn main:app --reload

# 3. Add sample data (optional)
python sample_data.py

# 4. Access API documentation
# Visit: http://localhost:8000/docs
```

## Core API Endpoints

**Theaters**: POST/GET `/theaters/` - Create and manage theaters  
**Halls**: POST/GET `/halls/` - Add halls to theaters with seating configuration  
**Movies**: POST/GET `/movies/` - Movie management with pricing  
**Shows**: POST/GET `/shows/` - Schedule shows, filter by date/movie/hall  
**Bookings**: POST/GET `/bookings/` - Book seats, view booking history  
**Seat Layout**: GET `/shows/{id}/seats` - Live seat availability  
**Group Booking**: GET `/shows/{id}/group-booking-suggestions` - Smart recommendations  
**Analytics**: GET `/analytics/movie-bookings` - Revenue and booking stats  

**Interactive Documentation**: Visit `/docs` for complete API testing interface

## Sample Usage

### Create Theater & Hall
```bash
curl -X POST "http://localhost:8000/theaters/" \
-H "Content-Type: application/json" \
-d '{"name": "PVR Cinemas", "location": "Phoenix Mall", "total_halls": 3}'

curl -X POST "http://localhost:8000/halls/" \
-H "Content-Type: application/json" \
-d '{"hall_number": 1, "theater_id": 1, "total_rows": 10, "seats_per_row": 8}'
```

### Add Movie & Show
```bash
curl -X POST "http://localhost:8000/movies/" \
-H "Content-Type: application/json" \
-d '{"title": "Avatar 3", "duration": 180, "genre": "Sci-Fi", "rating": "PG-13", "price": 250.0}'

curl -X POST "http://localhost:8000/shows/" \
-H "Content-Type: application/json" \
-d '{"movie_id": 1, "hall_id": 1, "show_time": "2025-08-30T20:00:00"}'
```

### Book Tickets
```bash
curl -X POST "http://localhost:8000/bookings/" \
-H "Content-Type: application/json" \
-d '{"show_id": 1, "customer_name": "John Doe", "customer_email": "john@example.com", "seats": [{"row": 1, "seat": 1}, {"row": 1, "seat": 2}]}'
```

## Database Schema & Business Logic

```
Theaters -> Halls -> Shows <- Movies
                |
                v
            Bookings (with seat details)
```

**Key Rules**:
- Minimum 6 seats per row (assignment requirement)
- Thread-safe concurrent booking protection
- Smart group booking finds consecutive seats
- Real-time seat availability updates
- Comprehensive input validation

## Deployment Instructions

### Deploy on Railway (Recommended - Free Tier)

1. **Create Railway account**: Visit [railway.app](https://railway.app)

2. **Deploy from GitHub**:
```bash
# Push your code to GitHub first
git init
git add .
git commit -m "Movie booking system"
git branch -M main
git remote add origin https://github.com/yourusername/movie-booking-system.git
git push -u origin main
```

3. **Connect to Railway**:
   - Create new project on Railway
   - Connect your GitHub repository
   - Railway will auto-deploy your FastAPI app
   - Your API will be live at: `https://your-app-name.railway.app`

### Alternative: Deploy on Render

```bash
# Create account at render.com
# Create new Web Service
# Connect GitHub repo
# Build command: pip install -r requirements.txt
# Start command: uvicorn main:app --host 0.0.0.0 --port $PORT
```

## Project Structure

```
movie-booking-system/
├── main.py              # Complete FastAPI backend with all APIs
├── requirements.txt     # Python dependencies
├── sample_data.py       # Test data population script
└── README.md           # This documentation
```

## Key Features Implemented

-> **Thread-safe concurrent booking** - Prevents double bookings
-> **Smart group booking** - Finds consecutive seats automatically  
-> **Real-time seat availability** - Live updates as bookings happen
-> **Comprehensive analytics** - Revenue tracking by movie/time period
-> **Production-ready code** - Error handling, validation, documentation
-> **Interactive API docs** - Auto-generated Swagger UI at `/docs`
-> **Flexible seating** - Configurable rows and seats per hall
-> **Alternative recommendations** - Suggests other shows when seats unavailable

**Built with FastAPI + SQLAlchemy + SQLite for optimal performance and simplicity.**