#!/bin/bash
# Study Assistant App - Installation Guide

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}"
echo "╔═══════════════════════════════════════════════════════════╗"
echo "║                                                           ║"
echo "║       📚 STUDY ASSISTANT APP - INSTALLATION GUIDE 📚      ║"
echo "║                                                           ║"
echo "║            Smart Study Management System                 ║"
echo "║                                                           ║"
echo "╚═══════════════════════════════════════════════════════════╝"
echo -e "${NC}"

echo -e "${YELLOW}Starting setup...${NC}\n"

# Check Python
echo -e "${BLUE}[1/5]${NC} Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python 3 is required but not installed.${NC}"
    echo "  Please install Python 3.8 or higher from https://www.python.org"
    exit 1
fi
echo -e "${GREEN}✓ Python $(python3 --version | cut -d' ' -f2) found${NC}\n"

# Install dependencies
echo -e "${BLUE}[2/5]${NC} Installing Python dependencies..."
if pip install -r requirements.txt > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Dependencies installed successfully${NC}\n"
else
    echo -e "${RED}✗ Failed to install dependencies${NC}"
    exit 1
fi

# Create directories
echo -e "${BLUE}[3/5]${NC} Creating project structure..."
python3 setup.py
echo ""

# Create database
echo -e "${BLUE}[4/5]${NC} Initializing database..."
python3 -c "from app import app, db; app.app_context().push(); db.create_all(); print('✓ Database initialized')"
echo ""

# Success
echo -e "${BLUE}[5/5]${NC} Setup complete!"
echo ""

echo -e "${GREEN}╔═══════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║                                                           ║${NC}"
echo -e "${GREEN}║            ✨ Setup Complete! Ready to Go! ✨             ║${NC}"
echo -e "${GREEN}║                                                           ║${NC}"
echo -e "${GREEN}╚═══════════════════════════════════════════════════════════╝${NC}"
echo ""

echo -e "${YELLOW}Next steps:${NC}"
echo ""
echo -e "  1. Start the application:"
echo -e "     ${BLUE}python3 app.py${NC}"
echo ""
echo -e "  2. Open your browser:"
echo -e "     ${BLUE}http://localhost:5000${NC}"
echo ""
echo -e "  3. Login or create account:"
echo -e "     Demo: admin@studyassistant.com / admin123"
echo ""
echo -e "${YELLOW}For more information:${NC}"
echo -e "  • Quick Start: ${BLUE}QUICKSTART.md${NC}"
echo -e "  • Features: ${BLUE}README.md${NC}"
echo -e "  • Technical: ${BLUE}DOCS.md${NC}"
echo -e "  • Documentation: ${BLUE}INDEX.md${NC}"
echo ""
echo -e "${GREEN}Happy studying! 📚✨${NC}"
