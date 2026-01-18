# FamilyMeal Orchestrator

## Overview
A self-hosted, privacy-focused web application for recipe management, meal planning, and shopping list generation. Designed to run on a Raspberry Pi 3B+ (1GB RAM) and accessible from any device on the home WiFi network.

## Key Features
- **Recipe Management**: Full CRUD operations with search, favorites, and AI-powered URL import
- **Meal Planning**: Weekly calendar view with drag-and-drop meal assignment
- **Shopping Lists**: Auto-generated from meal plans with ingredient aggregation by category
- **Document RAG**: Upload PDF manuals and ask questions answered by AI
- **API Cost Tracking**: Monthly budget monitoring (€5/month limit)

## Tech Stack
- **Backend**: FastAPI + Uvicorn (Python 3.11)
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: Jinja2 templates + HTMX + Tailwind CSS
- **AI**: Anthropic Claude API (direct SDK, no CrewAI overhead)

## Project Structure
```
/app
  /main.py           - FastAPI application entry point
  /models/           - SQLAlchemy database models
  /services/         - AI service and business logic
  /templates/        - Jinja2 HTML templates
    /recipes/        - Recipe-related templates
    /meal_plan/      - Meal planning templates
    /shopping/       - Shopping list templates
    /documents/      - Document/RAG templates
  /static/           - CSS, JS, images
/data
  /familymeal.db     - SQLite database
  /uploads/          - Uploaded PDF documents
/scripts
  /backup.sh         - Database backup script
```

## Running the Application
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 5000 --reload
```

## Environment Variables
- `ANTHROPIC_API_KEY`: Required for AI features (recipe import, document Q&A)

## Recent Changes
- January 2026: Initial implementation with all core features
- Using direct Anthropic SDK instead of CrewAI for memory efficiency

## User Preferences
- Privacy-first: All data stays on local network
- Mobile-friendly: Touch targets > 44px, responsive design
- Resource-efficient: Optimized for 1GB RAM constraint
