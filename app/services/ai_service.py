import os
import json
import anthropic
from datetime import datetime
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from sqlalchemy.orm import Session
from app.models import APIUsage

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")

def get_client():
    if not ANTHROPIC_API_KEY:
        return None
    return anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

def track_usage(db: Session, input_tokens: int, output_tokens: int):
    month = datetime.utcnow().strftime("%Y-%m")
    usage = db.query(APIUsage).filter(APIUsage.month == month).first()
    
    input_cost = (input_tokens / 1_000_000) * 3.0
    output_cost = (output_tokens / 1_000_000) * 15.0
    total_cost = input_cost + output_cost
    
    if usage:
        usage.total_input_tokens += input_tokens
        usage.total_output_tokens += output_tokens
        usage.estimated_cost_eur += total_cost
        usage.request_count += 1
    else:
        usage = APIUsage(
            month=month,
            total_input_tokens=input_tokens,
            total_output_tokens=output_tokens,
            estimated_cost_eur=total_cost,
            request_count=1
        )
        db.add(usage)
    
    db.commit()
    return usage

def get_monthly_usage(db: Session):
    month = datetime.utcnow().strftime("%Y-%m")
    usage = db.query(APIUsage).filter(APIUsage.month == month).first()
    if usage:
        return {
            "month": usage.month,
            "input_tokens": usage.total_input_tokens,
            "output_tokens": usage.total_output_tokens,
            "cost_eur": round(usage.estimated_cost_eur, 4),
            "requests": usage.request_count,
            "budget_remaining": round(5.0 - usage.estimated_cost_eur, 2)
        }
    return {
        "month": month,
        "input_tokens": 0,
        "output_tokens": 0,
        "cost_eur": 0.0,
        "requests": 0,
        "budget_remaining": 5.0
    }

def is_budget_exceeded(db: Session, budget_eur: float = 5.0) -> bool:
    usage = get_monthly_usage(db)
    return usage["cost_eur"] >= budget_eur

class AIService:
    
    @staticmethod
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        retry=retry_if_exception_type((anthropic.RateLimitError, anthropic.APIConnectionError))
    )
    def parse_recipe(html_content: str, db: Session = None) -> dict:
        client = get_client()
        if not client:
            raise ValueError("Anthropic API key not configured")
        
        prompt = f"""Extract recipe information from this HTML. Return ONLY valid JSON with no explanation:
{{
  "title": "string",
  "description": "string (1-2 sentence summary)", 
  "prep_time_minutes": integer or null,
  "cook_time_minutes": integer or null,
  "servings": integer or null,
  "ingredients": [
    {{"name": "string", "quantity": number or null, "unit": "string or null", "category": "produce|meat|dairy|pantry|frozen|other"}}
  ],
  "instructions": ["step1", "step2", ...]
}}

Categories: produce (fruits, vegetables), meat (beef, chicken, fish, pork), dairy (milk, cheese, eggs, butter), pantry (spices, oils, pasta, rice, canned goods), frozen, other

HTML content (truncated to 50KB):
{html_content[:50000]}"""

        response = client.messages.create(
            model="claude-sonnet-4-5-20250514",
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}]
        )
        
        if db:
            track_usage(db, response.usage.input_tokens, response.usage.output_tokens)
        
        text = response.content[0].text
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        
        return json.loads(text.strip())
    
    @staticmethod
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        retry=retry_if_exception_type((anthropic.RateLimitError, anthropic.APIConnectionError))
    )
    def suggest_meals(recipes: list, current_plan: list, preferences: dict, db: Session = None) -> list:
        client = get_client()
        if not client:
            raise ValueError("Anthropic API key not configured")
        
        prompt = f"""You are a meal planning assistant. Suggest meals for the empty days.

Available recipes:
{json.dumps(recipes, indent=2)}

Already planned this week:
{json.dumps(current_plan, indent=2)}

User preferences:
{json.dumps(preferences, indent=2)}

Rules:
1. Don't repeat recipes already planned this week
2. Balance variety across the week
3. Consider prep time for weekdays vs weekends

Return ONLY a JSON array:
[{{"date": "YYYY-MM-DD", "meal_type": "breakfast|lunch|dinner|snack", "recipe_id": integer, "reason": "brief explanation"}}]"""

        response = client.messages.create(
            model="claude-sonnet-4-5-20250514",
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}]
        )
        
        if db:
            track_usage(db, response.usage.input_tokens, response.usage.output_tokens)
        
        text = response.content[0].text
        if text.startswith("```"):
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        
        return json.loads(text.strip())
    
    @staticmethod
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=30),
        retry=retry_if_exception_type((anthropic.RateLimitError, anthropic.APIConnectionError))
    )
    def answer_from_docs(question: str, chunks: list, db: Session = None) -> str:
        client = get_client()
        if not client:
            raise ValueError("Anthropic API key not configured")
        
        context = "\n\n".join([
            f"[{c['document']}, Page {c['page']}]: {c['content']}" 
            for c in chunks
        ])
        
        prompt = f"""Answer the user's question based ONLY on the provided document excerpts.
If the answer is not in the documents, say "I couldn't find this information in your documents."

User question: {question}

Document excerpts:
{context}

Provide a clear, concise answer. Cite which document and page the information came from."""

        response = client.messages.create(
            model="claude-sonnet-4-5-20250514",
            max_tokens=1000,
            messages=[{"role": "user", "content": prompt}]
        )
        
        if db:
            track_usage(db, response.usage.input_tokens, response.usage.output_tokens)
        
        return response.content[0].text
