FROM python:3.9-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    postgresql-client gcc python3-dev libpq-dev \
    && rm -rf /var/lib/apt/lists/*


COPY requirements.txt .

# Install Python packages
RUN pip install -r requirements.txt

# Copy entire project
COPY . .

# Change to the Django project directory where manage.py is
WORKDIR /app/elearning

# Collect static files
#RUN python manage.py collectstatic --noinput

# Open port 8000
EXPOSE 8000

# Start Django
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
