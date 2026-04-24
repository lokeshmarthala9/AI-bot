import json
import urllib.request

print("This script is a placeholder to show how you would fetch thousands of movies using TMDB API.")
print("To use this script, you must replace 'YOUR_TMDB_API_KEY' with a valid API key.")
print("Since getting 'all movies' requires downloading a large dataset, TMDB Daily File Exports or a Kaggle Dataset is generally required.")

API_KEY = "YOUR_TMDB_API_KEY"

def fetch_movies():
    if API_KEY == "YOUR_TMDB_API_KEY":
        print("Please set your TMDB API key to use this script.")
        return

    # Basic example of fetching popular movies from TMDB
    url = f"https://api.themoviedb.org/3/movie/popular?api_key={API_KEY}&language=en-US&page=1"
    
    try:
        response = urllib.request.urlopen(url)
        data = json.loads(response.read())
        
        movies = []
        for item in data.get("results", []):
            movies.append({
                "movie_name": item.get("title"),
                "genre": "Mixed", # You'd map genre_ids to actual genres
                "release_year": int(item.get("release_date", "0")[:4]) if item.get("release_date") else None,
                "director": "Unknown", # Requires a separate credits API call
                "cast": [],
                "summary": item.get("overview"),
                "rating": item.get("vote_average"),
                "language": item.get("original_language"),
                "available_on": "Unknown"
            })
            
        with open("movies.json", "w", encoding="utf-8") as f:
            json.dump(movies, f, indent=4)
        print("Successfully grabbed movies from TMDB.")
    except Exception as e:
        print(f"Error fetching movies: {e}")

if __name__ == "__main__":
    fetch_movies()
