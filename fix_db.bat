@echo off
echo Applying Database Migrations...
echo (This will fix the 500 Internal Server Error by creating the missing database tables)

docker-compose run backend python manage.py makemigrations users categories transactions budgets analytics alerts ml_management
docker-compose run backend python manage.py migrate

echo.
echo Migrations complete! You should now be able to register and log in on http://localhost:5173
pause
