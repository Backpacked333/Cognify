#!/bin/bash

# Start development services
docker-compose -f docker-compose.yml -f docker-compose.dev.yml up -d

# Install dependencies
docker-compose exec frontend npm install
docker-compose exec backend poetry install

# Run database migrations
docker-compose exec backend poetry run alembic upgrade head

echo "Development environment is ready!" 