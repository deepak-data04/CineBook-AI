# 🎬 CineBook AI – AI-Powered Movie Ticket Booking System

CineBook AI is a movie ticket booking application built using Python, Streamlit, and MySQL. It provides an interactive platform to explore movies, discover recommendations, book movie tickets, and view booking details.

## 🚀 Features

- **Movie Browsing:** Explore available movies with posters and details.
- **Movie Recommendations:** Discover movies using genre, language, and release-year filters.
- **Natural Language Movie Search:** Search movies using simple text queries.
- **AI Movie Assistant:** Get movie-related assistance.
- **Online Ticket Booking:** Select theatres, showtimes, and seats.
- **Seat Availability:** Prevent double booking of already-booked seats.
- **My Bookings:** View booking history and booking details.
- **Analytics Dashboard:** View total booking statistics.
- **Movie Posters:** Display movie posters using TMDB integration.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Streamlit | Web application interface |
| MySQL | Database management |
| Pandas | Data processing |
| TMDB API | Movie poster integration |
| Git & GitHub | Version control |

## 📁 Project Structure

```text
CineBook_AI/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── data/
│   └── movies.csv
│
├── src/
│   ├── analytics/
│   ├── booking/
│   ├── database/
│   ├── genai/
│   └── utils/
│
├── sql/
└── test_tmdb.py
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/deepak-data04/CineBook-AI.git
```

### 2. Navigate to the project folder

```bash
cd CineBook-AI
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

Windows:

```bash
.venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure the database

- Install and start MySQL.
- Configure your database connection using your local environment settings.
- Create the required database and tables using the project's SQL setup.
- Keep database credentials and API keys private.

### 7. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 📊 Application Modules

1. Home
2. Movies
3. Book Tickets
4. My Bookings
5. AI Recommendations
6. AI Movie Assistant
7. Analytics Dashboard

## 🔒 Security

- Database credentials should not be committed to GitHub.
- Keep `.env` and Streamlit secrets files private.
- Store API keys securely.

## 👨‍💻 Developer

**Deepak**

GitHub: [deepak-data04](https://github.com/deepak-data04)

## 📌 Project Status

Developed as a Python-based AI-powered movie ticket booking project. Further improvements and features are planned.