# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

FamilyMeal Orchestrator is a self-hosted, privacy-focused web application for recipe management, meal planning, and shopping list generation. Designed to run on a Raspberry Pi 3B+ (1GB RAM).

## Development Commands

```bash
# Run the development server
python -m uvicorn app.main:app --host 0.0.0.0 --port 5000 --reload

# Run from main.py directly
python app/main.py
```

## Architecture

**Tech Stack:** FastAPI + SQLAlchemy + SQLite + Jinja2 templates + HTMX + Tailwind CSS + Anthropic Claude API
**Runtime:** Python 3.13.5 on Raspberry Pi (requires 3.11+)

**Key Design Decisions:**
- HTMX over React (no build step, works offline, lighter weight for Pi)
- SQLite over PostgreSQL (simpler, sufficient for household use)
- Direct Anthropic SDK (memory efficiency on 1GB RAM)
- All routes in `app/main.py` (monolithic by design for simplicity)

### Directory Structure

```
app/
  main.py              # All FastAPI routes and application logic
  models/database.py   # SQLAlchemy models (Recipe, Ingredient, MealPlan, etc.)
  services/ai_service.py  # Anthropic API integration with retry logic and budget tracking
  templates/           # Jinja2 templates organized by feature
data/
  familymeal.db        # SQLite database (created on first run)
  uploads/             # PDF documents for RAG
```

### Database Models (app/models/database.py)

- `Recipe` → `Ingredient` (one-to-many)
- `MealPlan` → `MealPlanItem` → `Recipe` (weekly meal planning)
- `ShoppingList` → `ShoppingItem` (generated from meal plans)
- `Document` → `DocumentChunk` (RAG system for PDF Q&A)
- `APIUsage` (tracks monthly Anthropic API costs, €5/month budget)

### AI Service (app/services/ai_service.py)

Uses `claude-sonnet-4-5-20250514` model for:
- Recipe parsing from URLs (extracts structured data from HTML)
- Meal suggestions
- Document Q&A (RAG with keyword search)

API calls have retry logic via `tenacity` for rate limits and connection errors. Budget tracking prevents exceeding €5/month.

## Environment Variables

- `ANTHROPIC_API_KEY` - Required for AI features (recipe import, document Q&A)

## Constraints

- Optimized for 1GB RAM - avoid memory-intensive operations
- All data stays on local network (privacy-first)
- Mobile-first design with touch targets > 44px
