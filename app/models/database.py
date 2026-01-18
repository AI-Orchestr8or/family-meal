from sqlalchemy import (
    create_engine, Column, Integer, String, Text, Float, Boolean, 
    DateTime, Date, ForeignKey, Index
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import os

DATABASE_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'familymeal.db')
os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)

engine = create_engine(f'sqlite:///{DATABASE_PATH}', connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class Recipe(Base):
    __tablename__ = 'recipes'
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    instructions = Column(Text)
    prep_time_minutes = Column(Integer, default=0)
    cook_time_minutes = Column(Integer, default=0)
    servings = Column(Integer, default=4)
    source_url = Column(String(500))
    is_favorite = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    ingredients = relationship("Ingredient", back_populates="recipe", cascade="all, delete-orphan")
    meal_plan_items = relationship("MealPlanItem", back_populates="recipe")

Index('idx_recipes_favorite', Recipe.is_favorite)
Index('idx_recipes_created', Recipe.created_at.desc())

class Ingredient(Base):
    __tablename__ = 'ingredients'
    
    id = Column(Integer, primary_key=True, index=True)
    recipe_id = Column(Integer, ForeignKey('recipes.id', ondelete='CASCADE'), nullable=False)
    name = Column(String(255), nullable=False)
    quantity = Column(Float)
    unit = Column(String(50))
    notes = Column(String(255))
    category = Column(String(50), default='other')
    
    recipe = relationship("Recipe", back_populates="ingredients")

Index('idx_ingredients_category', Ingredient.category)

class MealPlan(Base):
    __tablename__ = 'meal_plans'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255))
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    items = relationship("MealPlanItem", back_populates="meal_plan", cascade="all, delete-orphan")
    shopping_lists = relationship("ShoppingList", back_populates="meal_plan")

class MealPlanItem(Base):
    __tablename__ = 'meal_plan_items'
    
    id = Column(Integer, primary_key=True, index=True)
    meal_plan_id = Column(Integer, ForeignKey('meal_plans.id', ondelete='CASCADE'), nullable=False)
    recipe_id = Column(Integer, ForeignKey('recipes.id', ondelete='CASCADE'), nullable=False)
    date = Column(Date, nullable=False)
    meal_type = Column(String(20), default='dinner')
    servings_override = Column(Integer)
    
    meal_plan = relationship("MealPlan", back_populates="items")
    recipe = relationship("Recipe", back_populates="meal_plan_items")

Index('idx_meal_plan_items_date', MealPlanItem.date)

class ShoppingList(Base):
    __tablename__ = 'shopping_lists'
    
    id = Column(Integer, primary_key=True, index=True)
    meal_plan_id = Column(Integer, ForeignKey('meal_plans.id', ondelete='SET NULL'))
    name = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    meal_plan = relationship("MealPlan", back_populates="shopping_lists")
    items = relationship("ShoppingItem", back_populates="shopping_list", cascade="all, delete-orphan")

class ShoppingItem(Base):
    __tablename__ = 'shopping_items'
    
    id = Column(Integer, primary_key=True, index=True)
    shopping_list_id = Column(Integer, ForeignKey('shopping_lists.id', ondelete='CASCADE'), nullable=False)
    name = Column(String(255), nullable=False)
    quantity = Column(Float)
    unit = Column(String(50))
    category = Column(String(50), default='other')
    is_checked = Column(Boolean, default=False)
    
    shopping_list = relationship("ShoppingList", back_populates="items")

class Document(Base):
    __tablename__ = 'documents'
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    title = Column(String(255))
    file_path = Column(String(500))
    doc_type = Column(String(50), default='pdf')
    uploaded_at = Column(DateTime, default=datetime.utcnow)
    
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")

class DocumentChunk(Base):
    __tablename__ = 'document_chunks'
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey('documents.id', ondelete='CASCADE'), nullable=False)
    chunk_index = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    page_number = Column(Integer)
    
    document = relationship("Document", back_populates="chunks")

class APIUsage(Base):
    __tablename__ = 'api_usage'
    
    id = Column(Integer, primary_key=True, index=True)
    month = Column(String(7), nullable=False)
    total_input_tokens = Column(Integer, default=0)
    total_output_tokens = Column(Integer, default=0)
    estimated_cost_eur = Column(Float, default=0.0)
    request_count = Column(Integer, default=0)

class UserPreference(Base):
    __tablename__ = 'user_preferences'
    
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, nullable=False)
    value = Column(Text)

def init_db():
    Base.metadata.create_all(bind=engine)
    
    from sqlalchemy import text
    with engine.connect() as conn:
        try:
            conn.execute(text("""
                CREATE VIRTUAL TABLE IF NOT EXISTS document_chunks_fts 
                USING fts5(content, document_id UNINDEXED, chunk_index UNINDEXED)
            """))
            conn.commit()
        except:
            pass
