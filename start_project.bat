@echo off
echo Starting AI Finance Tracker...

echo Building containers...
docker-compose build

echo Training ML model...
docker-compose run backend python ml/train.py

echo Running database migrations...
docker-compose run backend python manage.py makemigrations
docker-compose run backend python manage.py migrate

echo Starting all services...
docker-compose up -d

echo.
echo ========================================================
echo Services should now be starting in the background!
echo Frontend: http://localhost:5173
echo Backend API: http://localhost:8000/api/docs/
echo ========================================================
pause
