#!/bin/bash

echo "=================================="
echo "RAG PDF Assistant Setup Script"
echo "=================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python3 found: $(python3 --version)"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "⚠️  Docker is not installed. You'll need Docker to run Milvus and Neo4j."
    echo "   Install Docker from: https://docs.docker.com/get-docker/"
else
    echo "✓ Docker found: $(docker --version)"
fi

# Create virtual environment
echo ""
echo "Creating Python virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo ""
echo "Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo ""
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file and add your OpenAI API key and Neo4j password!"
else
    echo "✓ .env file already exists"
fi

# Create urls.txt if it doesn't exist
if [ ! -f urls.txt ]; then
    echo ""
    echo "Creating urls.txt file..."
    echo "# Add PDF URLs here, one per line" > urls.txt
    echo "✓ urls.txt created"
else
    echo "✓ urls.txt already exists"
fi

# Start Docker services
echo ""
read -p "Do you want to start Milvus and Neo4j using Docker Compose? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Starting Docker services..."
    docker-compose up -d
    echo ""
    echo "✓ Docker services started!"
    echo "  - Milvus: localhost:19530"
    echo "  - Neo4j Browser: http://localhost:7474"
    echo "  - Neo4j Bolt: bolt://localhost:7687"
fi

echo ""
echo "=================================="
echo "Setup Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file and add your OpenAI API key"
echo "2. Update Neo4j password in .env (default: password123)"
echo "3. Activate virtual environment: source venv/bin/activate"
echo "4. Run the app: streamlit run app.py"
echo ""
echo "Optional:"
echo "- Add PDF URLs to urls.txt"
echo "- Run: python process_urls.py to process URLs"
echo ""
