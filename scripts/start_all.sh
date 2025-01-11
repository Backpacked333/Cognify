#!/bin/bash

# 1. Start the development services
echo "Starting development services..."
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d

# 2. Install dependencies
echo "Installing frontend dependencies..."
docker-compose exec frontend npm install
echo "Installing backend dependencies..."
docker-compose exec backend poetry install

# 3. Run database migrations
echo "Running database migrations..."
docker-compose exec backend poetry run alembic upgrade head

# 4. Run tests (if needed)
echo "Running tests..."
docker-compose exec backend pytest /path/to/test_folder  # Make sure to adjust the path

# 5. Start production environment
echo "Starting production services..."
docker-compose up -d

# 6. Wait for the services to be ready
echo "Waiting for services to be healthy..."
docker-compose run --rm backend poetry run alembic upgrade head

echo "Environment ready and services running!"
