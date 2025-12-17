# AvoidEsse - Smart Health Surveillance System

A full-stack health surveillance system with real-time monitoring, ML-powered outbreak detection, and interactive dashboards.

## 🏗️ Architecture

- **Frontend**: React + Vite + TailwindCSS
- **Backend**: Spring Boot (Java 21)
- **ML Service**: Python Flask + scikit-learn + Prophet
- **Database**: MySQL
- **Real-time**: WebSocket (STOMP) for live updates

## 📋 Prerequisites

Before starting, ensure you have:

- **Java 21+** (JDK)
- **Node.js 18+** and npm
- **Python 3.9+** and pip
- **MySQL 8.0+**
- **Maven 3.8+** (for Spring Boot)

## 🔐 Authentication

The application now includes **full authentication** with login/logout:

- **Register**: Create new user accounts
- **Login**: Secure JWT-based authentication
- **Protected Routes**: Dashboard and all pages require login
- **User Management**: User info displayed in sidebar

**First Time?** Just register a new account when you visit the app!

## 🚀 Quick Start Guide

### Step 1: Database Setup

1. **Install MySQL** (if not already installed)
2. **Create database**:
   ```sql
   CREATE DATABASE avoidesse;
   ```
3. **Update database credentials** in `Avoidesse-backend/src/main/resources/application.properties`:
   ```properties
   spring.datasource.username=root
   spring.datasource.password=YOUR_DB_PASSWORD
   ```

### Step 2: Python ML Service Setup

1. **Navigate to Python directory**:
   ```bash
   cd python
   ```

2. **Create virtual environment** (recommended):
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set environment variables** (create `.env` file in `python/` directory):
   ```env
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=YOUR_DB_PASSWORD
   DB_NAME=avoidesse
   ML_SERVICE_PORT=5000
   ```

5. **Train the ML model** (if not already trained):
   ```bash
   python train.py
   ```
   This will create `outbreak_model.joblib` file.

6. **Fetch COVID-19 Data** (Optional but recommended):
   ```bash
   python covid_data_fetcher.py 30  # Fetch last 30 days of real COVID-19 data
   ```
   This will populate the database with real COVID-19 data from the `disease.sh` API.

7. **Start ML Service**:
   ```bash
   python ml_service.py
   ```
   The service will run on `http://localhost:5000`

### Step 3: Spring Boot Backend Setup

1. **Navigate to backend directory**:
   ```bash
   cd Avoidesse-backend
   ```

2. **Update `application.properties`** with your MySQL password:
   ```properties
   spring.datasource.password=YOUR_DB_PASSWORD
   ```

3. **Build and run**:
   ```bash
   # Using Maven wrapper (Windows)
   mvnw.cmd spring-boot:run
   
   # Using Maven wrapper (Linux/Mac)
   ./mvnw spring-boot:run
   
   # Or using installed Maven
   mvn spring-boot:run
   ```
   The backend will run on `http://localhost:3000`

### Step 4: Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd AvoidEsse
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Start development server**:
   ```bash
   npm run dev
   ```
   The frontend will run on `http://localhost:5173`

## 🎯 Accessing the Application

- **Frontend**: http://localhost:5173 (will redirect to `/login` if not authenticated)
- **Backend API**: http://localhost:3000/api
- **ML Service**: http://localhost:5000
- **WebSocket**: ws://localhost:3000/ws

### First Time Setup

1. **Start all services** (see steps below)
2. **Open** http://localhost:5173
3. **Register** a new account (click "Register" tab)
4. **Login** with your credentials
5. **Access** the dashboard and all features

## 📡 API Endpoints

### Authentication

- `POST /api/auth/register` - Register new user
  ```json
  { "username": "user", "email": "user@example.com", "password": "pass123" }
  ```
- `POST /api/auth/login` - Login
  ```json
  { "username": "user", "password": "pass123" }
  ```
- `POST /api/auth/logout` - Logout

### Backend (Spring Boot) - Protected Routes

- `GET /api/summary` - Get all aggregated summaries
- `GET /api/summary/latest` - Get latest summaries (last 30 days)
- `GET /api/summary/district/{district}` - Get district-specific data
- `GET /api/alerts?threshold=0.4` - Get alerts above threshold
- `GET /api/hospital` - Get hospital records
- `GET /api/pharma` - Get pharma sales
- `GET /api/social` - Get social posts
- `POST /api/ml/predict` - Trigger ML prediction manually
- `GET /api/ml/health` - Check ML service health
- `POST /api/data/fetch-covid?days=30` - Fetch COVID-19 data from API
- `GET /api/data/report` - Generate comprehensive report

### ML Service (Python Flask)

- `GET /health` - Health check
- `POST /predict` - Run prediction (returns results)
- `POST /predict-and-save` - Run prediction and save to database
- `POST /fetch-covid-data` - Fetch COVID-19 data from API and import to database
- `GET /generate-report` - Generate comprehensive report with risk analysis

## 🔄 Real-time Updates

The system uses WebSocket (STOMP) for real-time updates:

- **Topic**: `/topic/new-summary`
- **Event**: New aggregated summaries are broadcast automatically
- **Frequency**: Polls database every 50 seconds

## 🤖 ML Integration

The ML service runs predictions every 5 minutes automatically. You can also trigger manually:

```bash
curl -X POST http://localhost:3000/api/ml/predict
```

The ML pipeline:
1. Fetches data from MySQL
2. Aggregates by district and date
3. Detects anomalies using Isolation Forest
4. Forecasts trends using Prophet
5. Calculates outbreak risk scores
6. Saves results to `aggregated_summary` table

## 📁 Project Structure

```
.
├── AvoidEsse/                    # React Frontend
│   ├── src/
│   │   ├── api/                 # API client & endpoints
│   │   ├── components/          # React components
│   │   ├── pages/               # Page components
│   │   └── services/            # WebSocket service
│   └── package.json
│
├── Avoidesse-backend/            # Spring Boot Backend
│   ├── src/main/java/
│   │   └── com/example/Avoidesse_backend/
│   │       ├── config/          # WebSocket & Security config
│   │       ├── controller/     # REST controllers
│   │       ├── model/          # JPA entities
│   │       ├── repository/     # Data repositories
│   │       ├── service/        # Business logic
│   │       └── webclient/       # ML service client
│   └── pom.xml
│
└── python/                       # Python ML Service
    ├── ml_service.py            # Flask REST API
    ├── covid_data_fetcher.py    # COVID-19 data fetcher & transformer
    ├── generate_report.py       # Report generation
    ├── train.py                 # Model training
    ├── predict.py               # Prediction script (legacy)
    ├── requirements.txt         # Python dependencies
    ├── README_DATA.md           # COVID-19 data integration guide
    └── outbreak_model.joblib    # Trained model (generated)
```

## 🛠️ Development

### Backend Development

- **Hot reload**: Enabled via Spring Boot DevTools
- **Database changes**: JPA auto-updates schema (`ddl-auto=update`)
- **Logging**: SQL queries logged to console

### Frontend Development

- **Hot reload**: Vite HMR enabled
- **API base URL**: Configured in `src/api/client.js`
- **WebSocket**: Auto-reconnects on disconnect

### ML Service Development

- **Debug mode**: Enabled by default (`debug=True`)
- **Model retraining**: Run `python train.py` after data changes
- **Logging**: Check console for prediction results

## 🐛 Troubleshooting

### Database Connection Issues

- Verify MySQL is running: `mysql -u root -p`
- Check credentials in `application.properties`
- Ensure database exists: `CREATE DATABASE avoidesse;`

### ML Service Not Responding

- Check if service is running: `curl http://localhost:5000/health`
- Verify Python dependencies: `pip list`
- Check model file exists: `ls python/outbreak_model.joblib`
- Review database connection in Python service

### WebSocket Connection Failed

- Verify backend is running on port 3000
- Check CORS settings in `WebSocketConfig.java`
- Ensure frontend URL matches allowed origins

### Frontend Build Errors

- Clear node_modules: `rm -rf node_modules && npm install`
- Check Node.js version: `node --version` (should be 18+)
- Verify all dependencies installed: `npm install`

## 📝 Environment Variables

### Backend (`application.properties`)
- `spring.datasource.password` - MySQL password
- `ml.service.url` - ML service URL (default: http://localhost:5000)

### ML Service (`.env` in `python/` directory)
- `DB_HOST` - Database host (default: localhost)
- `DB_PORT` - Database port (default: 3306)
- `DB_USER` - Database user (default: root)
- `DB_PASSWORD` - Database password
- `DB_NAME` - Database name (default: avoidesse)
- `ML_SERVICE_PORT` - ML service port (default: 5000)

## 🚦 Running All Services

### Option 1: Separate Terminals

1. **Terminal 1** - ML Service:
   ```bash
   cd python
   python ml_service.py
   ```

2. **Terminal 2** - Spring Boot:
   ```bash
   cd Avoidesse-backend
   mvnw spring-boot:run
   ```

3. **Terminal 3** - Frontend:
   ```bash
   cd AvoidEsse
   npm run dev
   ```

### Option 2: Using Scripts (Windows)

Create `start-all.bat`:
```batch
@echo off
start "ML Service" cmd /k "cd python && python ml_service.py"
timeout /t 3
start "Spring Boot" cmd /k "cd Avoidesse-backend && mvnw.cmd spring-boot:run"
timeout /t 5
start "Frontend" cmd /k "cd AvoidEsse && npm run dev"
```

## 📊 Data Flow

1. **Data Collection**: 
   - Real COVID-19 data fetched from `disease.sh` API
   - Transformed to match database schema (hospital_record, pharma_sale, social_post)
   - Stored in MySQL database
2. **ML Processing**: Python service aggregates and predicts outbreak risks
3. **Storage**: Results saved to `aggregated_summary` table
4. **Real-time Updates**: Spring Boot polls and broadcasts via WebSocket
5. **Frontend Display**: React dashboard receives updates and displays alerts
6. **Reporting**: Generate comprehensive reports with risk analysis and recommendations

## 🔐 Security Notes

- Security is **disabled** for development (see `SecurityConfig.java`)
- **Enable security** for production deployment
- Update CORS origins in production
- Use environment variables for sensitive data

## 🌐 COVID-19 Data Integration

The system now uses **real COVID-19 data** from the `disease.sh` API for accurate predictions:

### Fetching Data

**Option 1: Python Script**
```bash
cd python
venv\Scripts\activate
python covid_data_fetcher.py 30  # Fetch last 30 days
```

**Option 2: API Endpoint**
```bash
# Via Spring Boot (requires authentication)
POST /api/data/fetch-covid?days=30

# Direct ML service
POST http://localhost:5000/fetch-covid-data
Body: {"days": 30}
```

### Generating Reports

```bash
# Via Spring Boot
GET /api/data/report

# Direct ML service
GET http://localhost:5000/generate-report
```

The report includes:
- **Data Summary**: Total records, districts monitored
- **Risk Analysis**: High/medium/low risk district counts, average risk scores
- **District Insights**: Latest risk scores, case counts, sales, social activity
- **Recommendations**: Priority actions for high-risk areas

**See `python/README_DATA.md` for complete documentation.**

## 📚 Additional Resources

- [Spring Boot Documentation](https://spring.io/projects/spring-boot)
- [React Documentation](https://react.dev/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [WebSocket STOMP Protocol](https://stomp.github.io/)
- [COVID-19 API (disease.sh)](https://disease.sh/)

## 🎉 You're All Set!

Once all services are running:
1. Open http://localhost:5173 in your browser
2. Navigate to Dashboard
3. Watch real-time updates via WebSocket
4. Trigger ML predictions manually via API

Happy coding! 🚀

