# FamilyMeal Orchestrator - Requirements & Implementation Plan

## Project Overview

**Project Name:** FamilyMeal Orchestrator  
**Version:** 1.0  
**Target Platform:** Raspberry Pi 3B+ (1GB RAM, 32GB SD)  
**Primary Users:** Family household (2 adults, 1 child)  
**Access Method:** Web browser (mobile + desktop) via home WiFi  

---

## 1. Functional Requirements

### 1.1 Recipe Management (Priority: HIGH)

| ID | Requirement | Acceptance Criteria |
|----|-------------|---------------------|
| R-001 | Store recipes with title, description, ingredients, instructions | Recipe persists in SQLite after creation |
| R-002 | Categorize ingredients by type (produce, dairy, meat, pantry, frozen) | Dropdown selection with 6 categories |
| R-003 | Track prep time, cook time, and servings | Numeric fields, auto-calculate total time |
| R-004 | Mark recipes as favorites | Toggle button, filter by favorites |
| R-005 | Search recipes by title | Real-time search with HTMX, <300ms response |
| R-006 | Delete recipes with confirmation | Confirmation dialog, cascade delete ingredients |
| R-007 | Import recipe from URL (AI-powered) | CrewAI agent extracts structured data from webpage |
| R-008 | Find similar recipes | Search existing recipes by ingredient overlap |

### 1.2 Meal Planning (Priority: HIGH)

| ID | Requirement | Acceptance Criteria |
|----|-------------|---------------------|
| MP-001 | Display weekly calendar view | 7-day grid, current day highlighted |
| MP-002 | Assign recipes to meal slots | Select recipe + meal type (breakfast/lunch/dinner/snack) |
| MP-003 | Multiple meals per day | No limit on meals per day |
| MP-004 | Remove meals from plan | Click to remove, instant update |
| MP-005 | Auto-create weekly plan | Create new plan for current week if none exists |
| MP-006 | AI meal suggestions | Agent suggests meals based on preferences, variety, season |

### 1.3 Shopping List (Priority: HIGH)

| ID | Requirement | Acceptance Criteria |
|----|-------------|---------------------|
| SL-001 | Generate list from meal plan | One-click generation from active meal plan |
| SL-002 | Aggregate duplicate ingredients | Same ingredient from multiple recipes combined |
| SL-003 | Organize by store section | Group by category (produce, dairy, etc.) |
| SL-004 | Check off items | Tap to toggle, visual strikethrough |
| SL-005 | Show progress | Progress bar with X/Y complete |
| SL-006 | Persist shopping lists | View historical lists |

### 1.4 Document RAG System (Priority: MEDIUM)

| ID | Requirement | Acceptance Criteria |
|----|-------------|---------------------|
| DOC-001 | Upload PDF documents | Accept .pdf files up to 10MB |
| DOC-002 | Extract and chunk text | Split into ~500 token chunks with overlap |
| DOC-003 | Store chunks in database | SQLite with document_id, chunk_index, content |
| DOC-004 | Keyword search chunks | Find chunks containing query terms |
| DOC-005 | AI-powered Q&A | Send relevant chunks to Claude API, return answer |
| DOC-006 | Show source attribution | Display document name and page number |

### 1.5 User Preferences (Priority: LOW)

| ID | Requirement | Acceptance Criteria |
|----|-------------|---------------------|
| UP-001 | Store dietary restrictions | Multiple selection (vegetarian, gluten-free, etc.) |
| UP-002 | Store disliked ingredients | Exclude from suggestions |
| UP-003 | Store household size | Default serving multiplier |
| UP-004 | Store API keys securely | .env file, never exposed in UI |

---

## 2. Non-Functional Requirements

### 2.1 Performance

| ID | Requirement | Target |
|----|-------------|--------|
| NF-001 | Page load time | < 2 seconds on WiFi |
| NF-002 | Search response time | < 500ms |
| NF-003 | Memory usage | < 800MB total |
| NF-004 | Database size | Support 1000+ recipes |
| NF-005 | Concurrent users | 3 simultaneous (family) |

### 2.2 Reliability

| ID | Requirement | Target |
|----|-------------|--------|
| NF-006 | Uptime | 99% (auto-restart on failure) |
| NF-007 | Data persistence | SQLite with daily backup |
| NF-008 | Graceful degradation | Works without internet (no AI features) |

### 2.3 Usability

| ID | Requirement | Target |
|----|-------------|--------|
| NF-009 | Mobile-first design | Touch targets > 44px |
| NF-010 | Responsive layout | Works 320px - 1920px width |
| NF-011 | No app installation | Browser-only access |
| NF-012 | Offline core features | Recipe viewing works offline |

### 2.4 Security

| ID | Requirement | Target |
|----|-------------|--------|
| NF-013 | Local network only | No external access by default |
| NF-014 | No authentication | Single household, trusted network |
| NF-015 | API key protection | Stored in .env, never in responses |

---

## 3. Technical Architecture

### 3.1 Technology Stack

```
┌─────────────────────────────────────────────────────────┐
│                    CLIENT LAYER                         │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐       │
│  │   Mobile    │ │   Tablet    │ │   Desktop   │       │
│  │  (Chrome)   │ │  (Safari)   │ │  (Firefox)  │       │
│  └──────┬──────┘ └──────┬──────┘ └──────┬──────┘       │
│         └───────────────┼───────────────┘               │
│                         │ HTTP                          │
├─────────────────────────┼───────────────────────────────┤
│                    SERVER LAYER                         │
│                         │                               │
│  ┌──────────────────────▼──────────────────────┐       │
│  │              FastAPI + Uvicorn               │       │
│  │         (REST API + Jinja2 Templates)        │       │
│  └──────────────────────┬──────────────────────┘       │
│                         │                               │
│  ┌──────────────────────▼──────────────────────┐       │
│  │                   HTMX                       │       │
│  │        (Partial page updates, no SPA)        │       │
│  └──────────────────────┬──────────────────────┘       │
│                         │                               │
├─────────────────────────┼───────────────────────────────┤
│                    DATA LAYER                           │
│                         │                               │
│  ┌──────────────────────▼──────────────────────┐       │
│  │           SQLAlchemy ORM + SQLite            │       │
│  │              (File: familymeal.db)           │       │
│  └─────────────────────────────────────────────┘       │
│                                                         │
├─────────────────────────────────────────────────────────┤
│                 AI ORCHESTRATION LAYER                  │
│                                                         │
│  ┌─────────────────────────────────────────────┐       │
│  │                  CrewAI                      │       │
│  │  ┌─────────┐ ┌─────────┐ ┌─────────┐       │       │
│  │  │ Recipe  │ │  Meal   │ │   RAG   │       │       │
│  │  │ Parser  │ │ Planner │ │ Search  │       │       │
│  │  └────┬────┘ └────┬────┘ └────┬────┘       │       │
│  │       └───────────┼───────────┘             │       │
│  └───────────────────┼─────────────────────────┘       │
│                      │ HTTPS                            │
│                      ▼                                  │
│              ┌───────────────┐                          │
│              │ Anthropic API │                          │
│              │  (Claude 3.5) │                          │
│              └───────────────┘                          │
└─────────────────────────────────────────────────────────┘
```

### 3.2 Database Schema

```sql
-- Core Tables
recipes (id, title, description, instructions, prep_time_minutes, 
         cook_time_minutes, servings, source_url, image_path, 
         is_favorite, created_at, updated_at)

ingredients (id, recipe_id FK, name, quantity, unit, notes, category)

tags (id, name)
recipe_tags (recipe_id FK, tag_id FK)

-- Meal Planning
meal_plans (id, name, start_date, end_date, created_at)
meal_plan_items (id, meal_plan_id FK, recipe_id FK, date, 
                 meal_type, servings_override)

-- Shopping
shopping_lists (id, meal_plan_id FK, name, created_at)
shopping_items (id, shopping_list_id FK, name, quantity, unit, 
                category, is_checked)

-- RAG Documents
documents (id, filename, title, file_path, doc_type, uploaded_at)
document_chunks (id, document_id FK, chunk_index, content, page_number)

-- Settings
user_preferences (id, key, value)
```

### 3.3 API Endpoints

```
GET  /                              Dashboard
GET  /recipes                       List all recipes
GET  /recipes/{id}                  View single recipe
GET  /recipes/new/form              Add recipe form
POST /recipes                       Create recipe
POST /recipes/{id}/favorite         Toggle favorite
DELETE /recipes/{id}                Delete recipe
GET  /api/recipes/search?q=         Search recipes (HTMX)

GET  /meal-plan                     Weekly meal plan view
POST /meal-plan/{id}/add            Add meal to plan
DELETE /meal-plan/item/{id}         Remove meal from plan

GET  /shopping-list                 List all shopping lists
GET  /shopping-list/{id}            View shopping list
POST /shopping-list/generate/{plan_id}  Generate from meal plan
POST /shopping-list/item/{id}/toggle    Check/uncheck item

GET  /documents                     List documents
GET  /documents/ask                 RAG Q&A interface
POST /documents/upload              Upload PDF (future)
POST /documents/search              Search and answer
```

---

## 4. Implementation Plan

### Phase 1: Foundation (Week 1-2)

#### Sprint 1.1: Environment Setup
- [ ] Install Raspberry Pi OS Lite (64-bit)
- [ ] Configure static IP (192.168.1.100)
- [ ] Set hostname (familymeal.local)
- [ ] Install Python 3.11+, pip, venv
- [ ] Install Avahi for mDNS (.local domain)
- [ ] Create project directory structure

#### Sprint 1.2: Basic Web App
- [ ] Set up FastAPI project skeleton
- [ ] Create SQLAlchemy models (Recipe, Ingredient)
- [ ] Initialize SQLite database
- [ ] Create base.html template with Tailwind CSS
- [ ] Create dashboard.html with placeholder content
- [ ] Test: Access http://familymeal.local:8000 from phone

#### Sprint 1.3: Recipe CRUD
- [ ] Implement recipe list view (GET /recipes)
- [ ] Implement recipe detail view (GET /recipes/{id})
- [ ] Implement add recipe form (GET /recipes/new/form)
- [ ] Implement create recipe (POST /recipes)
- [ ] Implement delete recipe (DELETE /recipes/{id})
- [ ] Add HTMX for real-time search
- [ ] Test: Add 5 sample recipes manually

### Phase 2: Core Features (Week 3-4)

#### Sprint 2.1: Meal Planning
- [ ] Create MealPlan and MealPlanItem models
- [ ] Implement weekly calendar view
- [ ] Implement add meal to day
- [ ] Implement remove meal
- [ ] Auto-create current week plan
- [ ] Test: Plan a full week of meals

#### Sprint 2.2: Shopping List Generation
- [ ] Create ShoppingList and ShoppingItem models
- [ ] Implement ingredient aggregation algorithm
- [ ] Generate shopping list from meal plan
- [ ] Group items by category
- [ ] Implement check/uncheck items
- [ ] Show progress bar
- [ ] Test: Generate list, use while "shopping"

#### Sprint 2.3: Mobile Optimization
- [ ] Test on Android Chrome
- [ ] Test on iPhone Safari
- [ ] Fix touch target sizes (min 44px)
- [ ] Add "Add to Home Screen" support
- [ ] Optimize images and loading
- [ ] Test: Full workflow on phone only

### Phase 3: AI Integration (Week 5-6)

#### Sprint 3.1: CrewAI Setup
- [ ] Install CrewAI and dependencies
- [ ] Configure Anthropic API key (.env)
- [ ] Create base agent configuration
- [ ] Implement agent task queue (one at a time)
- [ ] Add loading indicators for AI tasks

#### Sprint 3.2: Recipe Parser Agent
- [ ] Create RecipeParserAgent class
- [ ] Implement URL fetching
- [ ] Design extraction prompt
- [ ] Parse response into Recipe model
- [ ] Add "Import from URL" UI
- [ ] Test: Import 10 recipes from different sites

#### Sprint 3.3: Meal Suggestion Agent
- [ ] Create MealPlannerAgent class
- [ ] Design suggestion prompt (variety, preferences)
- [ ] Implement "Suggest meals" feature
- [ ] Allow user to accept/reject suggestions
- [ ] Test: Get suggestions for empty week

### Phase 4: RAG System (Week 7)

#### Sprint 4.1: Document Upload
- [ ] Create Document and DocumentChunk models
- [ ] Implement PDF upload endpoint
- [ ] Extract text from PDF (pypdf2)
- [ ] Chunk text (500 tokens, 50 overlap)
- [ ] Store chunks in SQLite
- [ ] Test: Upload dishwasher manual

#### Sprint 4.2: RAG Q&A
- [ ] Implement keyword search on chunks
- [ ] Create RAGAgent class
- [ ] Design Q&A prompt with context
- [ ] Return answer with source attribution
- [ ] Add Q&A interface
- [ ] Test: Ask "How do I clean the filter?"

### Phase 5: Polish & Deploy (Week 8)

#### Sprint 5.1: Production Hardening
- [ ] Create systemd service file
- [ ] Configure auto-start on boot
- [ ] Implement daily SQLite backup
- [ ] Add error handling and logging
- [ ] Test: Reboot Pi, verify auto-start

#### Sprint 5.2: User Preferences
- [ ] Implement preferences storage
- [ ] Add dietary restrictions UI
- [ ] Add household size setting
- [ ] Integrate preferences into suggestions
- [ ] Test: Set vegetarian, verify suggestions

#### Sprint 5.3: Family Testing
- [ ] Deploy to production Pi
- [ ] Train family on usage
- [ ] Collect feedback (1 week)
- [ ] Fix critical bugs
- [ ] Document known issues

---

## 5. Agent Task Specifications

### 5.1 Recipe Parser Agent

**Purpose:** Extract structured recipe data from any recipe website URL

**Input:**
```json
{
  "url": "https://example.com/recipe/spaghetti-bolognese"
}
```

**Process:**
1. Fetch webpage HTML
2. Send to Claude with extraction prompt
3. Parse structured response
4. Validate required fields
5. Return Recipe object

**Prompt Template:**
```
Extract recipe information from this webpage HTML. Return JSON with:
- title: string (recipe name)
- description: string (1-2 sentence summary)
- prep_time_minutes: integer
- cook_time_minutes: integer  
- servings: integer
- ingredients: array of {name, quantity, unit, category}
- instructions: array of strings (step by step)

Categories for ingredients: produce, meat, dairy, pantry, frozen, other

HTML:
{html_content}

Return only valid JSON, no explanation.
```

**Output:**
```json
{
  "title": "Classic Spaghetti Bolognese",
  "description": "A hearty Italian meat sauce...",
  "prep_time_minutes": 20,
  "cook_time_minutes": 45,
  "servings": 4,
  "ingredients": [
    {"name": "spaghetti", "quantity": 400, "unit": "g", "category": "pantry"},
    {"name": "ground beef", "quantity": 500, "unit": "g", "category": "meat"}
  ],
  "instructions": [
    "Dice the onion, carrots, and celery",
    "Heat olive oil in a large pan"
  ]
}
```

### 5.2 Meal Planner Agent

**Purpose:** Suggest meals for empty days based on existing recipes and preferences

**Input:**
```json
{
  "available_recipes": [...],
  "current_week_meals": [...],
  "preferences": {
    "dietary_restrictions": ["vegetarian"],
    "disliked_ingredients": ["mushrooms"],
    "household_size": 3
  },
  "days_to_fill": ["2024-01-22", "2024-01-23"]
}
```

**Prompt Template:**
```
You are a meal planning assistant. Suggest meals for the empty days.

Available recipes:
{recipes_json}

Already planned this week:
{current_meals}

User preferences:
- Dietary: {dietary}
- Dislikes: {dislikes}
- Household: {size} people

Days needing meals: {days}

Rules:
1. Don't repeat recipes already planned this week
2. Balance protein sources across the week
3. Include variety (don't suggest pasta every day)
4. Consider prep time for weekdays vs weekends

Return JSON array:
[
  {"date": "2024-01-22", "meal_type": "dinner", "recipe_id": 3, "reason": "Quick weeknight meal"}
]
```

### 5.3 RAG Search Agent

**Purpose:** Answer questions about uploaded documents using relevant context

**Input:**
```json
{
  "question": "How do I clean the dishwasher filter?",
  "relevant_chunks": [
    {"document": "Bosch Manual", "page": 15, "content": "...filter cleaning..."}
  ]
}
```

**Prompt Template:**
```
Answer the user's question based ONLY on the provided document excerpts.
If the answer is not in the documents, say "I couldn't find this information in your documents."

User question: {question}

Document excerpts:
{chunks_formatted}

Provide a clear, concise answer. Cite which document and page the information came from.
```

---

## 6. File Deliverables Checklist

### Provided in This Package:
- [x] /app/main.py - FastAPI application
- [x] /app/models/database.py - SQLAlchemy models
- [x] /app/templates/base.html - Base template
- [x] /app/templates/dashboard.html - Dashboard
- [x] /app/templates/recipes/*.html - Recipe templates
- [x] /app/templates/meal_plan/*.html - Meal plan templates
- [x] /app/templates/shopping/*.html - Shopping templates
- [x] /app/templates/documents/*.html - RAG templates
- [x] /sample_data.py - Demo data generator
- [x] /requirements.txt - Python dependencies
- [x] /run.sh - Startup script
- [x] /README.md - User documentation
- [x] /ui-preview.html - Interactive UI mockup

### To Be Implemented:
- [ ] /app/agents/recipe_parser.py - Recipe import agent
- [ ] /app/agents/meal_planner.py - Meal suggestion agent
- [ ] /app/agents/rag_search.py - Document Q&A agent
- [ ] /app/routes/import.py - URL import endpoints
- [ ] /app/routes/documents.py - PDF upload endpoints
- [ ] /app/utils/pdf_processor.py - PDF text extraction
- [ ] /app/utils/chunker.py - Text chunking for RAG
- [ ] /systemd/familymeal.service - Auto-start service
- [ ] /scripts/backup.sh - Database backup script

---

## 7. Success Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
| Recipe entry time | < 3 minutes | Manual timing |
| Meal plan creation | < 5 minutes for full week | Manual timing |
| Shopping list generation | < 5 seconds | Automated |
| Document answer accuracy | > 80% relevant | Manual review |
| Mobile usability | "Easy" rating | Family feedback |
| System uptime | > 99% | Monitoring |
| Daily active usage | 1+ sessions/day | Access logs |

---

## 8. Risk Mitigation

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| Pi runs out of memory | Medium | High | Monitor usage, optimize queries, single agent at a time |
| SD card corruption | Low | High | Daily backups, quality SD card |
| API costs too high | Medium | Medium | Cache responses, limit AI calls |
| WiFi unreliable | Low | Medium | Core features work offline |
| Family doesn't adopt | Medium | High | Involve in design, make mobile-first |

---

## 9. Handoff Notes for Implementation Agent

### Priority Order:
1. **Week 1-2:** Get basic recipe CRUD working and accessible from phones
2. **Week 3-4:** Add meal planning and shopping list generation
3. **Week 5-6:** Integrate AI features (recipe import, suggestions)
4. **Week 7-8:** Add RAG system and polish

### Key Decisions Already Made:
- FastAPI over Django (lighter weight for Pi)
- HTMX over React (no build step, works offline)
- SQLite over PostgreSQL (simpler, sufficient for household)
- CrewAI for orchestration (user already learning it)
- Anthropic API for LLM (not local models due to RAM)

### Files Ready to Use:
The prototype in this package is functional. Run `./run.sh` to start, access at `http://localhost:8000`. Sample data includes 5 recipes, 1 meal plan, and 2 documents with chunks.

### What Needs Building:
1. AI agents (recipe parser, meal planner, RAG)
2. PDF upload and processing
3. Production deployment (systemd, backups)
4. User preferences system

### Testing Approach:
- Test on actual Pi 3B+ hardware
- Test on real mobile devices (not just browser emulator)
- Test with actual family members before "done"

---

*Document Version: 1.0*  
*Created: January 2026*  
*Author: Claude (Anthropic)*
