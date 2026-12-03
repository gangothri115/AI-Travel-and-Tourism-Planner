# 🌍 AI-Powered Travel and Tourism Planner

### An Intelligent Travel Companion | Explore • Discover • Plan • Travel

An AI-powered travel planning web application that helps users discover destinations, explore tourist attractions, find hotels and restaurants, check weather conditions, and organize personalized trips across India.

The platform integrates Artificial Intelligence, location-based services, geographical data, weather APIs, and modern web technologies to provide a centralized travel planning experience.

Unlike traditional travel websites, this application combines an interactive AI Travel Assistant with dynamic destination discovery and structured travel planning.

---

# 📌 1. Project Overview

Planning a trip involves searching across multiple platforms for destinations, hotels, restaurants, transportation, weather conditions, and travel routes.

The AI-Powered Travel and Tourism Planner aims to simplify this process through a centralized intelligent platform.

Users can interact with an AI-powered chatbot, enter their travel requirements, discover destinations, explore nearby facilities, and obtain useful travel information.

The application primarily focuses on travel destinations within India.

### Main Objectives

- Simplify travel planning using Artificial Intelligence.
- Provide personalized travel recommendations.
- Discover tourist attractions dynamically.
- Find nearby hotels and restaurants.
- Provide location-based travel information.
- Display weather information for destinations.
- Support budget-conscious travel planning.
- Create a responsive and interactive user experience.

---

# ✨ 2. Key Features

## 🤖 2.1 AI Travel Assistant

An interactive chatbot that helps users with travel-related requirements.

Features:
- Natural language interaction.
- AI-powered travel assistance.
- Understands travel requirements.
- Collects starting location and destination.
- Considers budget and trip duration.
- Understands transportation preferences.
- Provides destination-related assistance.

**Technology:** Python, Flask, Google Gemini API, Natural Language Processing.

## 🗺️ 2.2 Smart Travel Planning

- Personalized travel planning.
- Destination-based information.
- Budget-oriented travel exploration.
- Structured travel requirements.
- Dedicated travel planning interface.
- Organized travel information through cards.

## 📍 2.3 Tourist Places Discovery

Discover tourist attractions and interesting destinations.

Features:
- Dynamic tourist-place discovery.
- Location-based place searching.
- Place descriptions and information.
- Geographical coordinates.
- Tourist attraction details.
- Place photographs.

**Technology:** Geoapify Places API, OpenStreetMap-based geographical data, Wikipedia API, Wikimedia Commons API.

## 🏨 2.4 Hotels and Restaurants Discovery

Explore accommodation and food options around travel destinations.

Features:
- Nearby hotel discovery.
- Restaurant discovery.
- Location-based searching.
- Place details and available information.
- Budget-oriented exploration.

**Technology:** Geoapify Places API and geographical place data.

## 🌦️ 2.5 Weather Information

Weather information helps users understand the climatic conditions of their selected destinations.

Features:
- Destination-based weather information.
- Temperature details.
- Weather conditions.
- Weather forecasts.

**Technology:** Open-Meteo API.

## 🧭 2.6 Location and Navigation

Location-related functionality supports destination discovery and travel assistance.

Features:
- Geographical location searching.
- Latitude and longitude retrieval.
- Location-based place discovery.
- Navigation-related interface components.
- Travel location assistance.

**Technology:** Geoapify Geocoding API and OpenStreetMap-based geographical data.

## 🚗 2.7 Route and Transportation Assistance

- Starting location and destination selection.
- Transportation preference collection.
- Route-related travel information.
- Travel planning support.

## 💰 2.8 Budget-Based Travel Planning

- Budget-oriented travel requirements.
- Trip-duration consideration.
- Transportation preference consideration.
- Organized travel options.

## 📱 2.9 Responsive User Interface

- Responsive layouts.
- Modern interface design.
- Interactive components.
- Light and dark themes.
- Dynamic content rendering.
- Mobile and desktop compatibility.

---

# 🛠️ 3. Complete Technology Stack

The project combines frontend technologies, backend development, Artificial Intelligence, external APIs, geographical services, and database management.

## 3.1 Frontend Technologies

| Technology | Purpose |
|---|---|
| HTML5 | Webpage structure |
| CSS3 | Styling and responsive layouts |
| JavaScript (ES6+) | Dynamic functionality and interactivity |
| Jinja2 | Dynamic HTML rendering through Flask |
| LocalStorage | Browser-side data persistence |
| SessionStorage | Temporary browser-side session data |

## 3.2 Backend Technologies

| Technology | Purpose |
|---|---|
| Python | Core application programming |
| Flask | Backend web framework |
| Flask Routing | Application endpoint management |
| REST API | Frontend and backend communication |
| Requests | Sending HTTP requests to external APIs |
| JSON | API request and response data exchange |

## 3.3 Artificial Intelligence Technologies

| Technology | Purpose |
|---|---|
| Google Gemini API | AI-powered travel assistance |
| Natural Language Processing | Understanding travel requirements |
| Prompt Engineering | Guiding AI-generated responses |
| Python | AI integration with backend services |

## 3.4 Database Technologies

| Technology | Purpose |
|---|---|
| MySQL | Relational database management |
| SQL | Database queries and operations |

**Database Name:** `ai_travel_tourism`

Browser storage is also used for client-side persistence of selected application data.

---

# 🌐 4. External APIs and Third-Party Integrations

One of the important aspects of this project is the integration of external APIs to retrieve dynamic travel-related information instead of depending entirely on manually entered records.

## 4.1 Geoapify Places API

**Purpose:** Dynamic place discovery.

Geoapify Places API retrieves geographical points of interest using location-based queries.

Used for discovering:
- Tourist attractions.
- Hotels.
- Restaurants.
- Other nearby facilities.
- Location-based points of interest.

API:

`https://api.geoapify.com/v2/places`

## 4.2 Geoapify Geocoding API

**Purpose:** Address and location conversion.

Converts location names and addresses into geographical coordinates.

Features:
- Location name searching.
- Address resolution.
- Latitude retrieval.
- Longitude retrieval.
- Location-based service support.

API:

`https://api.geoapify.com/v1/geocode/search`

## 4.3 OpenStreetMap (OSM)

**Purpose:** Open geographical data.

OpenStreetMap provides geographical information used by location-based services.

It supports geographical information such as:
- Roads.
- Buildings.
- Places.
- Points of interest.
- Location information.

Geoapify Places uses OpenStreetMap-based geographical data.

## 4.4 Wikipedia API

**Purpose:** Destination information.

Used to retrieve descriptive information about tourist destinations and geographical locations.

Features:
- Place descriptions.
- Destination information.
- Historical and geographical context.

## 4.5 Wikimedia Commons API

**Purpose:** Destination photographs.

Used to retrieve publicly available media information and photographs associated with destinations.

Features:
- Destination-related images.
- Image discovery.
- Visual information for tourist places.

## 4.6 Open-Meteo API

**Purpose:** Weather forecasting.

Provides weather information based on geographical coordinates.

Features:
- Temperature information.
- Weather conditions.
- Weather forecasts.
- Destination-based weather information.

## 4.7 Google Gemini API

**Purpose:** Artificial Intelligence integration.

Powers the AI Travel Assistant.

Features:
- Natural language understanding.
- Travel-related assistance.
- Processing travel requirements.
- AI-generated responses.

---

# 🔗 5. API Integration Summary

| API / Technology | Application |
|---|---|
| Google Gemini API | AI Travel Assistant |
| Geoapify Places API | Tourist places and nearby facilities |
| Geoapify Geocoding API | Location name to coordinates |
| OpenStreetMap | Geographical data |
| Wikipedia API | Destination descriptions |
| Wikimedia Commons API | Destination photographs |
| Open-Meteo API | Weather information |
| MySQL | Structured application data |
| LocalStorage | Browser-side persistence |
| SessionStorage | Temporary session data |



## 6.Application Workflow

1. The user opens the travel planning application.
2. The user interacts with the AI Travel Assistant.
3. The application collects travel requirements.
4. Flask processes the user request.
5. AI services assist with natural language understanding.
6. Location services retrieve geographical coordinates.
7. Place discovery services retrieve relevant tourist information.
8. Weather services provide destination weather information.
9. Database services manage structured application data.
10. The frontend displays the information in an organized interface.




# ⚙️ 8. Installation and Setup

Follow these instructions to run the application locally.

## Prerequisites

Install:

- Python 3.10 or later.
- MySQL Server.
- Git.
- pip.
- Google Gemini API key.
- Geoapify API key.

## Step 1: Clone the Repository

```bash
git clone https://github.com/gangothri115/AI-Travel-and-Tourism-Planner.git
```

## Step 2: Navigate to the Project

```bash
cd AI-Travel-and-Tourism-Planner
```

## Step 3: Create a Virtual Environment

```bash
python3 -m venv venv
```

## Step 4: Activate the Environment

For Ubuntu/Linux:

```bash
source venv/bin/activate
```

## Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 6: Configure Environment Variables

Create a `.env` file in the root directory.

Example:

```env
GEMINI_API_KEY=your_gemini_api_key
GEOAPIFY_API_KEY=your_geoapify_api_key

DB_HOST=localhost
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_NAME=ai_travel_tourism
```

Use the exact environment variable names expected by your application.

Never upload API keys or database credentials to GitHub.

## Step 7: Configure MySQL

Start MySQL and create the database:

```sql
CREATE DATABASE ai_travel_tourism;
```

Import the project's database schema or execute its SQL initialization scripts if provided.

Configure the database connection using your environment variables.

## Step 8: Run the Application

```bash
python3 app.py
```

Open the browser:

`http://127.0.0.1:5000`

---

# 🔐 9. Security Considerations

- API keys are stored in environment variables.
- Database credentials should not be hardcoded.
- Sensitive configuration files are excluded from version control.
- User input should be validated.
- Database queries should use parameterized statements.
- External API responses should be validated before processing.

---

# 🎯 10. Project Uniqueness

The main uniqueness of this project is the integration of AI-powered conversational assistance with dynamic travel information retrieval.

Unlike conventional travel planning applications, the platform aims to combine:

1. AI-powered travel assistance.
2. Natural language travel requirement understanding.
3. Dynamic tourist-place discovery.
4. Location-based hotel and restaurant searching.
5. Destination information retrieval.
6. Weather information integration.
7. Budget-oriented travel planning.
8. A centralized travel planning interface.

The combination of these technologies creates an expandable platform for intelligent tourism assistance.

---

# 🚀 11. Future Enhancements

The project can be extended with:

- Advanced real-time GPS navigation.
- Live traffic information.
- AI-based personalized recommendations.
- Online hotel and transportation booking.
- Voice-enabled travel assistant.
- Multilingual support for Indian languages.
- Real-time travel expense tracking.
- Advanced weather alerts.
- IoT-based tourism assistance.
- Personalized travel history and analytics.

---



# 👩‍💻 12. Repository

**GitHub Repository:**

https://github.com/gangothri115/AI-Travel-and-Tourism-Planner

Contributions, suggestions, and feedback are welcome.

---

# ⭐ Support

If you find this project interesting, consider giving the repository a star!

**Explore India. Discover More. Travel Smarter with AI!** 🌍