#!/bin/bash

# EduRAG Startup Script

echo "🚀 Starting EduRAG Deployment..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "❌ .env file not found. Creating from .env.example..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your OpenAI API key before proceeding."
    echo "   OPENAI_API_KEY=your_actual_api_key_here"
    exit 1
fi

# Check if OPENAI_API_KEY is set
if ! grep -q "OPENAI_API_KEY=sk-" .env 2>/dev/null; then
    echo "⚠️  OpenAI API key not properly set in .env file."
    echo "   Please set: OPENAI_API_KEY=your_actual_api_key_here"
    exit 1
fi

echo "✅ Environment file validated"

# Clean up any existing containers and volumes
echo "🧹 Cleaning up existing containers and volumes..."
docker-compose down -v 2>/dev/null || true
docker volume prune -f 2>/dev/null || true

# Build and start services
echo "🔨 Building and starting services..."
docker-compose up --build -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check if services are running
echo "🔍 Checking service status..."
if docker-compose ps | grep -q "Up"; then
    echo "✅ Services are running!"
    echo ""
    echo "🌟 EduRAG is ready!"
    echo "   • API: http://localhost"
    echo "   • Documentation: http://localhost/docs"
    echo "   • Health check: http://localhost/health"
    echo ""
    echo "📋 To view logs: docker-compose logs -f"
    echo "🛑 To stop: docker-compose down"
else
    echo "❌ Services failed to start. Checking logs..."
    docker-compose logs
fi