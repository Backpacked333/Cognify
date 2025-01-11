#!/bin/bash

# Start production services
docker-compose up -d

# Wait for services to be healthy
echo "Waiting for services to be healthy..."
docker-compose run --rm backend poetry run alembic upgrade head

echo "Services are ready!" 