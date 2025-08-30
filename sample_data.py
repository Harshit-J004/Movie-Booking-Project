import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000"

def populate_sample_data():
    """Populate the database with sample data for testing purpse"""
    
    theaters = [
        {"name": "PVR Cinemas", "location": "Phoenix Mall", "total_halls": 3},
        {"name": "INOX", "location": "Sahara Mall", "total_halls": 4},
        {"name": "Cinepolis", "location": "Lulu Mall", "total_halls": 2}
    ]
    
    theater_ids = []
    for theater in theaters:
        response = requests.post(f"{BASE_URL}/theaters/", json=theater)
        if response.status_code == 200:
            theater_ids.append(response.json()["id"])
            print(f"Created theater: {theater['name']}")
    
    hall_ids = []
    for i, theater_id in enumerate(theater_ids):
        halls_count = theaters[i]["total_halls"]
        for hall_num in range(1, halls_count + 1):
            hall_data = {
                "hall_number": hall_num,
                "theater_id": theater_id,
                "total_rows": 10 + (hall_num % 3),  
                "seats_per_row": 8 if hall_num % 2 == 0 else 6 
            }
            response = requests.post(f"{BASE_URL}/halls/", json=hall_data)
            if response.status_code == 200:
                hall_ids.append(response.json()["id"])
                print(f"Created Hall {hall_num} for Theater {theater_id}")
    
    movies = [
        {"title": "Avatar 3", "duration": 180, "genre": "Sci-Fi", "rating": "PG-13", "price": 250.0},
        {"title": "Spider-Man: New Universe", "duration": 140, "genre": "Action", "rating": "PG-13", "price": 200.0},
        {"title": "The Dark Knight Returns", "duration": 165, "genre": "Action", "rating": "PG-13", "price": 220.0},
        {"title": "Inception Reloaded", "duration": 150, "genre": "Thriller", "rating": "PG-13", "price": 230.0},
        {"title": "Dilwale", "duration": 160, "genre": "Drama", "rating": "U", "price": 180.0}
    ]
    
    movie_ids = []
    for movie in movies:
        response = requests.post(f"{BASE_URL}/movies/", json=movie)
        if response.status_code == 200:
            movie_ids.append(response.json()["id"])
            print(f"Created movie: {movie['title']}")
    
    today = datetime.now()
    show_times = [
        today.replace(hour=10, minute=0, second=0, microsecond=0),
        today.replace(hour=13, minute=30, second=0, microsecond=0),
        today.replace(hour=17, minute=0, second=0, microsecond=0),
        today.replace(hour=20, minute=30, second=0, microsecond=0)
    ]
    
    for day_offset in range(3):
        current_date = today + timedelta(days=day_offset)
        for hall_id in hall_ids[:5]:  
            for i, show_time in enumerate(show_times):
                show_datetime = current_date.replace(
                    hour=show_time.hour, 
                    minute=show_time.minute, 
                    second=0, 
                    microsecond=0
                )
                
                movie_id = movie_ids[i % len(movie_ids)]
                
                show_data = {
                    "movie_id": movie_id,
                    "hall_id": hall_id,
                    "show_time": show_datetime.isoformat()
                }
                
                response = requests.post(f"{BASE_URL}/shows/", json=show_data)
                if response.status_code == 200:
                    print(f"Created show for Movie {movie_id} in Hall {hall_id} at {show_datetime}")
    
    print("\nSample data population completed!")
    print(f"Created {len(theater_ids)} theaters, {len(hall_ids)} halls, {len(movie_ids)} movies")
    print("\nYou can now test the APIs:")
    print(f"API Documentation: {BASE_URL}/docs")
    print(f"Get all movies: {BASE_URL}/movies/")
    print(f"Get all theaters: {BASE_URL}/theaters/")
    print(f"Get all shows: {BASE_URL}/shows/")

def test_booking_flow():
    """Testing the complete booking flow"""
    print("\nTesting booking flow...")
    
    # Get first show
    response = requests.get(f"{BASE_URL}/shows/")
    shows = response.json()
    
    if not shows:
        print("No shows available. Run populate_sample_data() first...")
        return
    
    show_id = shows[0]["id"]
    print(f"Testing with Show ID: {show_id}")
    
    response = requests.get(f"{BASE_URL}/shows/{show_id}/seats")
    if response.status_code == 200:
        seat_layout = response.json()
        available_seats = len([s for s in seat_layout['seats'] if not s['is_booked']])
        print(f"Available seats in show: {available_seats}")
    
    response = requests.get(f"{BASE_URL}/shows/{show_id}/group-booking-suggestions?group_size=4")
    if response.status_code == 200:
        suggestions = response.json()
        print(f"Group booking suggestions: {len(suggestions['suggestions'])}")
    
    booking_data = {
        "show_id": show_id,
        "customer_name": "Harshit Joshi",
        "customer_email": "heerj4477@gmail.com",
        "seats": [
            {"row": 1, "seat": 1},
            {"row": 1, "seat": 2}
        ]
    }
    
    response = requests.post(f"{BASE_URL}/bookings/", json=booking_data)
    if response.status_code == 200:
        booking = response.json()
        print(f"Booking successful! Booking ID: {booking['id']}, Amount: Rs.{booking['total_amount']}")
    else:
        print(f"Booking failed: {response.text}")

if __name__ == "__main__":
    print("Movie Ticket Booking System - Sample Data Setup")
    print("=" * 50)
    
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print("API is running!")
            populate_sample_data()
            test_booking_flow()   
        else:
            print("API is not responding. Make sure the server is running.")
            
    except requests.exceptions.ConnectionError:
        print("Cannot connect to API. Please start the server first:")
        print("   uvicorn main:app --reload")
        print(f"   Then visit: {BASE_URL}/docs")