import os
import json
from datetime import datetime, date, timedelta
from typing import Optional

from fastapi import FastAPI, Request, Depends, Form, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.models import (
    get_db, init_db, Recipe, Ingredient, MealPlan, MealPlanItem,
    ShoppingList, ShoppingItem, Document, DocumentChunk
)
from app.services.ai_service import AIService, get_monthly_usage, ANTHROPIC_API_KEY

app = FastAPI(title="FamilyMeal Orchestrator")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))

static_dir = os.path.join(BASE_DIR, "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.on_event("startup")
async def startup():
    init_db()

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db)):
    stats = {
        "recipes": db.query(Recipe).count(),
        "favorites": db.query(Recipe).filter(Recipe.is_favorite == True).count(),
        "planned_meals": db.query(MealPlanItem).filter(
            MealPlanItem.date >= date.today(),
            MealPlanItem.date <= date.today() + timedelta(days=7)
        ).count(),
        "shopping_lists": db.query(ShoppingList).count()
    }
    
    recent_recipes = db.query(Recipe).order_by(Recipe.created_at.desc()).limit(5).all()
    api_usage = get_monthly_usage(db) if ANTHROPIC_API_KEY else None
    
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "stats": stats,
        "recent_recipes": recent_recipes,
        "api_configured": bool(ANTHROPIC_API_KEY),
        "api_usage": api_usage
    })

@app.get("/recipes", response_class=HTMLResponse)
async def recipes_list(request: Request, favorites: bool = False, db: Session = Depends(get_db)):
    query = db.query(Recipe)
    if favorites:
        query = query.filter(Recipe.is_favorite == True)
    recipes = query.order_by(Recipe.created_at.desc()).all()
    
    return templates.TemplateResponse("recipes/list.html", {
        "request": request,
        "recipes": recipes,
        "favorites": favorites
    })

@app.get("/api/recipes/search", response_class=HTMLResponse)
async def search_recipes(request: Request, q: str = "", db: Session = Depends(get_db)):
    query = db.query(Recipe)
    if q:
        query = query.filter(Recipe.title.ilike(f"%{q}%"))
    recipes = query.order_by(Recipe.created_at.desc()).all()
    
    return templates.TemplateResponse("recipes/_recipe_cards.html", {
        "request": request,
        "recipes": recipes
    })

@app.get("/recipes/new", response_class=HTMLResponse)
async def recipe_new(request: Request):
    return templates.TemplateResponse("recipes/form.html", {
        "request": request,
        "recipe": None,
        "instructions": []
    })

@app.get("/recipes/import", response_class=HTMLResponse)
async def recipe_import_page(request: Request):
    return templates.TemplateResponse("recipes/import.html", {
        "request": request,
        "api_configured": bool(ANTHROPIC_API_KEY)
    })

@app.post("/recipes/import", response_class=HTMLResponse)
async def recipe_import(request: Request, url: str = Form(...), db: Session = Depends(get_db)):
    import httpx
    from bs4 import BeautifulSoup
    from app.services.ai_service import is_budget_exceeded
    
    try:
        if is_budget_exceeded(db):
            return templates.TemplateResponse("recipes/_import_result.html", {
                "request": request,
                "error": "Monthly API budget exceeded (5 EUR). Please wait until next month."
            })
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, follow_redirects=True, timeout=30.0)
            response.raise_for_status()
            html = response.text
        
        soup = BeautifulSoup(html, 'html.parser')
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
        clean_html = str(soup)[:50000]
        
        parsed = AIService.parse_recipe(clean_html, db)
        parsed["source_url"] = url
        
        return templates.TemplateResponse("recipes/_import_result.html", {
            "request": request,
            "recipe": parsed
        })
    except Exception as e:
        return templates.TemplateResponse("recipes/_import_result.html", {
            "request": request,
            "error": str(e)
        })

@app.get("/recipes/{recipe_id}", response_class=HTMLResponse)
async def recipe_detail(request: Request, recipe_id: int, db: Session = Depends(get_db)):
    recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
    if not recipe:
        raise HTTPException(status_code=404, detail="Recipe not found")
    
    instructions = []
    if recipe.instructions:
        try:
            instructions = json.loads(recipe.instructions)
        except:
            instructions = [recipe.instructions]
    
    return templates.TemplateResponse("recipes/detail.html", {
        "request": request,
        "recipe": recipe,
        "instructions": instructions
    })

@app.post("/recipes", response_class=HTMLResponse)
async def recipe_create(
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    prep_time_minutes: int = Form(0),
    cook_time_minutes: int = Form(0),
    servings: int = Form(4),
    source_url: str = Form(""),
    ingredients_json: str = Form("[]"),
    instructions_json: str = Form("[]"),
    db: Session = Depends(get_db)
):
    recipe = Recipe(
        title=title,
        description=description,
        prep_time_minutes=prep_time_minutes,
        cook_time_minutes=cook_time_minutes,
        servings=servings,
        source_url=source_url or None,
        instructions=instructions_json
    )
    db.add(recipe)
    db.flush()
    
    try:
        ingredients = json.loads(ingredients_json)
        for ing in ingredients:
            if ing.get("name"):
                ingredient = Ingredient(
                    recipe_id=recipe.id,
                    name=ing.get("name", ""),
                    quantity=float(ing.get("quantity")) if ing.get("quantity") else None,
                    unit=ing.get("unit", ""),
                    category=ing.get("category", "other"),
                    notes=ing.get("notes", "")
                )
                db.add(ingredient)
    except:
        pass
    
    db.commit()
    return RedirectResponse(url=f"/recipes/{recipe.id}", status_code=303)

@app.post("/recipes/{recipe_id}/favorite", response_class=HTMLResponse)
async def recipe_toggle_favorite(request: Request, recipe_id: int, db: Session = Depends(get_db)):
    recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
    if recipe:
        recipe.is_favorite = not recipe.is_favorite
        db.commit()
    
    return templates.TemplateResponse("recipes/_recipe_cards.html", {
        "request": request,
        "recipes": [recipe] if recipe else []
    })

@app.delete("/recipes/{recipe_id}", response_class=HTMLResponse)
async def recipe_delete(request: Request, recipe_id: int, db: Session = Depends(get_db)):
    recipe = db.query(Recipe).filter(Recipe.id == recipe_id).first()
    if recipe:
        db.delete(recipe)
        db.commit()
    return HTMLResponse("")

@app.get("/meal-plan", response_class=HTMLResponse)
async def meal_plan_view(request: Request, week: str = None, db: Session = Depends(get_db)):
    if week:
        try:
            week_start = datetime.strptime(week, "%Y-%m-%d").date()
        except:
            week_start = date.today() - timedelta(days=date.today().weekday())
    else:
        week_start = date.today() - timedelta(days=date.today().weekday())
    
    week_end = week_start + timedelta(days=6)
    
    meal_plan = db.query(MealPlan).filter(
        MealPlan.start_date <= week_start,
        MealPlan.end_date >= week_end
    ).first()
    
    if not meal_plan:
        meal_plan = MealPlan(
            name=f"Week of {week_start.strftime('%B %d')}",
            start_date=week_start,
            end_date=week_end
        )
        db.add(meal_plan)
        db.commit()
    
    days = []
    for i in range(7):
        day_date = week_start + timedelta(days=i)
        day_meals = db.query(MealPlanItem).filter(
            MealPlanItem.meal_plan_id == meal_plan.id,
            MealPlanItem.date == day_date
        ).all()
        
        days.append({
            "date": day_date,
            "name": day_date.strftime("%A"),
            "is_today": day_date == date.today(),
            "meals": day_meals
        })
    
    recipes = db.query(Recipe).order_by(Recipe.title).all()
    
    prev_week = (week_start - timedelta(days=7)).strftime("%Y-%m-%d")
    next_week = (week_start + timedelta(days=7)).strftime("%Y-%m-%d")
    
    return templates.TemplateResponse("meal_plan/view.html", {
        "request": request,
        "meal_plan": meal_plan,
        "days": days,
        "recipes": recipes,
        "week_start": week_start,
        "week_end": week_end,
        "prev_week": prev_week,
        "next_week": next_week
    })

@app.post("/meal-plan/add", response_class=HTMLResponse)
async def meal_plan_add(
    request: Request,
    date_str: str = Form(..., alias="date"),
    meal_type: str = Form(...),
    recipe_id: int = Form(...),
    db: Session = Depends(get_db)
):
    meal_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    week_start = meal_date - timedelta(days=meal_date.weekday())
    week_end = week_start + timedelta(days=6)
    
    meal_plan = db.query(MealPlan).filter(
        MealPlan.start_date <= week_start,
        MealPlan.end_date >= week_end
    ).first()
    
    if not meal_plan:
        meal_plan = MealPlan(
            name=f"Week of {week_start.strftime('%B %d')}",
            start_date=week_start,
            end_date=week_end
        )
        db.add(meal_plan)
        db.flush()
    
    item = MealPlanItem(
        meal_plan_id=meal_plan.id,
        recipe_id=recipe_id,
        date=meal_date,
        meal_type=meal_type
    )
    db.add(item)
    db.commit()
    
    return RedirectResponse(url=f"/meal-plan?week={week_start.strftime('%Y-%m-%d')}", status_code=303)

@app.delete("/meal-plan/item/{item_id}", response_class=HTMLResponse)
async def meal_plan_remove(request: Request, item_id: int, db: Session = Depends(get_db)):
    item = db.query(MealPlanItem).filter(MealPlanItem.id == item_id).first()
    if item:
        db.delete(item)
        db.commit()
    return HTMLResponse("")

@app.get("/shopping-list", response_class=HTMLResponse)
async def shopping_lists(request: Request, db: Session = Depends(get_db)):
    lists = db.query(ShoppingList).order_by(ShoppingList.created_at.desc()).all()
    return templates.TemplateResponse("shopping/list.html", {
        "request": request,
        "lists": lists
    })

@app.get("/shopping-list/generate/{plan_id}", response_class=HTMLResponse)
async def generate_shopping_list(request: Request, plan_id: int, db: Session = Depends(get_db)):
    meal_plan = db.query(MealPlan).filter(MealPlan.id == plan_id).first()
    if not meal_plan:
        raise HTTPException(status_code=404, detail="Meal plan not found")
    
    shopping_list = ShoppingList(
        meal_plan_id=plan_id,
        name=f"Shopping for {meal_plan.name}"
    )
    db.add(shopping_list)
    db.flush()
    
    ingredient_map = {}
    
    for item in meal_plan.items:
        for ing in item.recipe.ingredients:
            key = (ing.name.lower(), ing.unit or "")
            if key in ingredient_map:
                if ing.quantity:
                    ingredient_map[key]["quantity"] = (ingredient_map[key]["quantity"] or 0) + ing.quantity
            else:
                ingredient_map[key] = {
                    "name": ing.name,
                    "quantity": ing.quantity,
                    "unit": ing.unit,
                    "category": ing.category
                }
    
    for key, ing in ingredient_map.items():
        shop_item = ShoppingItem(
            shopping_list_id=shopping_list.id,
            name=ing["name"],
            quantity=ing["quantity"],
            unit=ing["unit"],
            category=ing["category"]
        )
        db.add(shop_item)
    
    db.commit()
    return RedirectResponse(url=f"/shopping-list/{shopping_list.id}", status_code=303)

@app.get("/shopping-list/{list_id}", response_class=HTMLResponse)
async def shopping_list_detail(request: Request, list_id: int, db: Session = Depends(get_db)):
    shopping_list = db.query(ShoppingList).filter(ShoppingList.id == list_id).first()
    if not shopping_list:
        raise HTTPException(status_code=404, detail="Shopping list not found")
    
    category_order = ["produce", "meat", "dairy", "pantry", "frozen", "other"]
    items_by_category = {}
    
    for cat in category_order:
        items = [i for i in shopping_list.items if (i.category or "other") == cat]
        if items:
            items_by_category[cat] = sorted(items, key=lambda x: x.name)
    
    return templates.TemplateResponse("shopping/detail.html", {
        "request": request,
        "shopping_list": shopping_list,
        "items_by_category": items_by_category
    })

@app.post("/shopping-list/item/{item_id}/toggle", response_class=HTMLResponse)
async def toggle_shopping_item(request: Request, item_id: int, db: Session = Depends(get_db)):
    item = db.query(ShoppingItem).filter(ShoppingItem.id == item_id).first()
    if item:
        item.is_checked = not item.is_checked
        db.commit()
    
    return templates.TemplateResponse("shopping/_item.html", {
        "request": request,
        "item": item
    })

@app.delete("/shopping-list/{list_id}", response_class=HTMLResponse)
async def delete_shopping_list(request: Request, list_id: int, db: Session = Depends(get_db)):
    shopping_list = db.query(ShoppingList).filter(ShoppingList.id == list_id).first()
    if shopping_list:
        db.delete(shopping_list)
        db.commit()
    return RedirectResponse(url="/shopping-list", status_code=303)

@app.get("/documents", response_class=HTMLResponse)
async def documents_list(request: Request, db: Session = Depends(get_db)):
    documents = db.query(Document).order_by(Document.uploaded_at.desc()).all()
    return templates.TemplateResponse("documents/list.html", {
        "request": request,
        "documents": documents
    })

@app.get("/documents/upload", response_class=HTMLResponse)
async def documents_upload_page(request: Request):
    return templates.TemplateResponse("documents/upload.html", {
        "request": request
    })

@app.post("/documents/upload")
async def documents_upload(
    request: Request,
    title: str = Form(""),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    from PyPDF2 import PdfReader
    import io
    
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 10MB)")
    
    uploads_dir = os.path.join(BASE_DIR, "..", "data", "uploads")
    os.makedirs(uploads_dir, exist_ok=True)
    file_path = os.path.join(uploads_dir, file.filename)
    
    with open(file_path, "wb") as f:
        f.write(content)
    
    doc = Document(
        filename=file.filename,
        title=title or file.filename.replace(".pdf", ""),
        file_path=file_path,
        doc_type="pdf"
    )
    db.add(doc)
    db.flush()
    
    try:
        reader = PdfReader(io.BytesIO(content))
        chunk_index = 0
        
        for page_num, page in enumerate(reader.pages, 1):
            text = page.extract_text() or ""
            
            words = text.split()
            chunk_size = 400
            overlap = 50
            
            for i in range(0, len(words), chunk_size - overlap):
                chunk_words = words[i:i + chunk_size]
                if chunk_words:
                    chunk = DocumentChunk(
                        document_id=doc.id,
                        chunk_index=chunk_index,
                        content=" ".join(chunk_words),
                        page_number=page_num
                    )
                    db.add(chunk)
                    chunk_index += 1
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=f"Error processing PDF: {str(e)}")
    
    db.commit()
    return RedirectResponse(url="/documents", status_code=303)

@app.get("/documents/ask", response_class=HTMLResponse)
async def documents_ask_page(request: Request, db: Session = Depends(get_db)):
    documents_count = db.query(Document).count()
    return templates.TemplateResponse("documents/ask.html", {
        "request": request,
        "api_configured": bool(ANTHROPIC_API_KEY),
        "documents_count": documents_count
    })

@app.post("/documents/search", response_class=HTMLResponse)
async def documents_search(request: Request, question: str = Form(...), db: Session = Depends(get_db)):
    from app.services.ai_service import is_budget_exceeded
    
    if is_budget_exceeded(db):
        return templates.TemplateResponse("documents/_answer.html", {
            "request": request,
            "error": "Monthly API budget exceeded (5 EUR). Please wait until next month."
        })
    
    chunks = db.query(DocumentChunk).join(Document).all()
    
    question_words = set(question.lower().split())
    scored_chunks = []
    
    for chunk in chunks:
        chunk_words = set(chunk.content.lower().split())
        overlap = len(question_words & chunk_words)
        if overlap > 0:
            scored_chunks.append((overlap, chunk))
    
    scored_chunks.sort(key=lambda x: x[0], reverse=True)
    top_chunks = scored_chunks[:5]
    
    if not top_chunks:
        return templates.TemplateResponse("documents/_answer.html", {
            "request": request,
            "error": "No relevant content found in your documents."
        })
    
    chunks_for_ai = [
        {
            "document": c.document.title or c.document.filename,
            "page": c.page_number,
            "content": c.content
        }
        for _, c in top_chunks
    ]
    
    try:
        answer = AIService.answer_from_docs(question, chunks_for_ai, db)
        
        sources = [{"document": c["document"], "page": c["page"]} for c in chunks_for_ai]
        seen = set()
        unique_sources = []
        for s in sources:
            key = (s["document"], s["page"])
            if key not in seen:
                seen.add(key)
                unique_sources.append(s)
        
        return templates.TemplateResponse("documents/_answer.html", {
            "request": request,
            "answer": answer,
            "sources": unique_sources
        })
    except Exception as e:
        return templates.TemplateResponse("documents/_answer.html", {
            "request": request,
            "error": str(e)
        })

@app.delete("/documents/{doc_id}", response_class=HTMLResponse)
async def delete_document(request: Request, doc_id: int, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if doc:
        if doc.file_path and os.path.exists(doc.file_path):
            os.remove(doc.file_path)
        db.delete(doc)
        db.commit()
    return HTMLResponse("")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)
