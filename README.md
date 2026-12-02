# AI Travel & Tourism Planner

An AI-powered travel planning application focused on destinations across India.

## Features
- AI Travel Assistant powered by Google Gemini
- Travel planning and itinerary generation
- Nearby hotels and restaurants using Geoapify
- Route suggestions
- Weather forecasts using Open-Meteo
- Place photos and travel essentials

## Technologies
- Python and Flask
- HTML, CSS and JavaScript
- Google Gemini API
- Geoapify API
- Open-Meteo API

## Local Setup
1. Install dependencies: `pip install -r requirements.txt`
2. Create a `.env` file with `GEMINI_API_KEY` and `GEOAPIFY_API_KEY`.
3. Run: `python app.py`
4. Open: `http://127.0.0.1:5000`

## Deployment
The application uses Gunicorn. Configure API keys as environment variables on your hosting platform.

## License
Educational project.
