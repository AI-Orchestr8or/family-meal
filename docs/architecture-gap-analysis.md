# Architecture Gap Analysis

> Generated: 2026-01-31
> Compares user research findings against current implementation

## Executive Summary

The FamilyMeal application has a solid foundation addressing several core user needs, but significant gaps remain in critical areas. Two gaps are **dealbreakers** per user research: offline functionality and shared household access.

### What's Working Well

| Feature | Status | Evidence |
|---------|--------|----------|
| URL-based recipe import | Implemented | `main.py:88-129` |
| AI recipe parsing | Implemented | `ai_service.py:75-113` |
| Recipe browsing + search | Implemented | `/recipes` with HTMX |
| Favorite recipes | Implemented | `Recipe.is_favorite` + toggle endpoint |
| Weekly meal calendar | Implemented | `main.py:214-306` |
| Shopping list from recipes | Implemented | `/shopping-list/generate/{plan_id}` |
| Tap to check off items | Implemented | HTMX toggle via `/shopping-list/item/{id}/toggle` |
| Mobile-first design | Implemented | Responsive nav, 44px touch targets |
| API budget tracking | Implemented | Monthly usage with 5 EUR limit |

### Critical Gaps

| Gap | Severity | User Research Quote |
|-----|----------|---------------------|
| Offline shopping list | **Dealbreaker** | "Reliability beats features... offline mode not working [is a dealbreaker]" |
| Shared household access | **Dealbreaker** | "Both users need to contribute, but from their own devices" |

### High Priority Gaps

| Gap | User Story |
|-----|------------|
| Photo/OCR recipe import | "Save recipes by taking a photo" (Must Have) |
| Add standalone shopping items | "Add individual items to the shopping list" (Must Have) |
| Move meals between days | "Move meals between days easily" (Must Have) |
| Store-based shopping grouping | "Three-store route is a unique workflow" (Should Have) |

---

## Gap 1: Offline-First PWA (CRITICAL)

### Current State

```html
<!-- base.html - Lines 9-11 -->
<script src="https://cdn.tailwindcss.com"></script>
<script src="https://unpkg.com/htmx.org@1.9.10"></script>
<script defer src="https://unpkg.com/alpinejs@3.x.x/dist/cdn.min.js"></script>
```

**Problem:** CDN dependencies make offline operation impossible. The shopping list fails completely without internet.

### Best Practice: Cache Strategy Selection

| Strategy | Use For | Behavior |
|----------|---------|----------|
| Cache-First | Static assets (HTML shell, CSS, JS, icons) | Serve from cache, never hit network |
| Network-First | API data (shopping lists) | Try network, fall back to cache |
| Stale-While-Revalidate | Semi-dynamic content | Serve cached immediately, update in background |

### Best Practice: Offline Data with IndexedDB

- **LocalStorage:** 5-10MB limit, synchronous, blocks UI
- **IndexedDB:** Hundreds of MB, async, won't block

### Best Practice: Sync Queue Pattern

Store pending changes locally, replay when online:

```javascript
// User toggles item offline
async function toggleItem(itemId) {
  // 1. Update local IndexedDB immediately
  await db.shoppingItems.update(itemId, { isChecked: !current });

  // 2. Queue the change for sync
  await db.syncQueue.add({
    action: 'toggle',
    itemId: itemId,
    timestamp: Date.now()
  });

  // 3. Try sync if online
  if (navigator.onLine) syncQueue();
}

// Replay queue when connectivity returns
window.addEventListener('online', syncQueue);
```

### Best Practice: PWA Manifest (2025 Requirements)

```json
{
  "name": "FamilyMeal Shopping",
  "short_name": "FamilyMeal",
  "start_url": "/shopping-list",
  "display": "standalone",
  "background_color": "#ffffff",
  "theme_color": "#4CAF50",
  "icons": [
    {"src": "/static/icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
    {"src": "/static/icons/icon-512.png", "sizes": "512x512", "type": "image/png"}
  ]
}
```

Note: Service workers no longer required for install prompts (Chrome 2025), but still essential for offline functionality.

### Recommended Libraries

- **Workbox** (Chrome's Aurora team) - Battle-tested service worker tooling, used by 54% of mobile sites
- **Dexie.js** - Clean IndexedDB wrapper with promise API, supports 100,000+ apps

### Suggested Implementation

```javascript
// app/static/sw.js - Service Worker
const CACHE_NAME = 'familymeal-v1';
const STATIC_ASSETS = [
  '/',
  '/shopping-list',
  '/static/css/styles.css',
  '/offline.html'
];

self.addEventListener('install', event => {
  event.waitUntil(
    caches.open(CACHE_NAME).then(cache => cache.addAll(STATIC_ASSETS))
  );
});

self.addEventListener('fetch', event => {
  if (event.request.url.includes('/api/')) {
    // Network-first for API calls
    event.respondWith(
      fetch(event.request)
        .then(response => {
          const clone = response.clone();
          caches.open(CACHE_NAME).then(cache => cache.put(event.request, clone));
          return response;
        })
        .catch(() => caches.match(event.request))
    );
  } else {
    // Cache-first for static assets
    event.respondWith(
      caches.match(event.request).then(cached => cached || fetch(event.request))
    );
  }
});
```

### Pi Impact

None. Service workers run in the browser, not on the server.

---

## Gap 2: Shared Household Access (CRITICAL)

### Current State

No authentication, no user model, no sync mechanism. Single-user only.

### Best Practice: Simple Auth for Household Apps

| Pattern | Complexity | Security | UX |
|---------|------------|----------|-----|
| Shared PIN/passphrase | Low | Low (acceptable for household) | Easiest |
| Device registration | Medium | Medium | Seamless after setup |
| Invite links | Medium | Higher | Requires organizer |

**Recommendation:** Shared household passphrase - matches the "family" mental model.

### Best Practice: Real-Time Sync Comparison

| Method | Latency | Server Load | Complexity |
|--------|---------|-------------|------------|
| Polling (5s) | 5s delay | Higher | Lowest |
| SSE (Server-Sent Events) | <1s | Lower | Medium |
| WebSockets | Lowest | Lowest | Highest |

**Recommendation:** SSE because:
- HTMX has native `sse` extension
- Works over standard HTTP (firewall-friendly)
- Automatic browser reconnection
- Perfect for "wife adds item, Carsten sees it" use case

### Best Practice: Conflict Resolution

| Strategy | Complexity | Data Loss Risk |
|----------|------------|----------------|
| Last-Write-Wins | Low | Low (for shopping lists) |
| CRDTs | High | None |

**Recommendation:** Last-Write-Wins. Shopping list operations are additive and low-stakes.

### Suggested Implementation

**Database additions:**

```python
class Household(Base):
    __tablename__ = 'households'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), default='My Household')
    passphrase_hash = Column(String(256), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class DeviceSession(Base):
    __tablename__ = 'device_sessions'

    id = Column(Integer, primary_key=True)
    household_id = Column(Integer, ForeignKey('households.id'))
    token = Column(String(64), unique=True, nullable=False)
    device_name = Column(String(100))
    last_seen = Column(DateTime, default=datetime.utcnow)
```

**SSE endpoint:**

```python
from fastapi.responses import StreamingResponse
import asyncio

event_subscribers = []

async def event_generator():
    queue = asyncio.Queue()
    event_subscribers.append(queue)
    try:
        while True:
            event = await asyncio.wait_for(queue.get(), timeout=30.0)
            yield f"event: {event['type']}\ndata: {event['data']}\n\n"
    except asyncio.TimeoutError:
        yield f"event: ping\ndata: keepalive\n\n"
    finally:
        event_subscribers.remove(queue)

@app.get("/api/events")
async def sse_events():
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}
    )
```

**HTMX template:**

```html
<div hx-ext="sse" sse-connect="/api/events">
  <div id="shopping-items" sse-swap="shopping-updated">
    {% include "shopping/_items.html" %}
  </div>
</div>
```

### Pi Impact

Minimal. Each SSE connection uses ~1-2KB memory. For 5 household devices, negligible.

---

## Gap 3: Photo/OCR Recipe Import (HIGH)

### Current State

Only URL-based import exists (`/recipes/import`). User story: "Save recipes by taking a photo" is marked Must Have.

### Best Practice: OCR Approach Comparison

| Approach | Memory on Pi | Processing Time | Accuracy |
|----------|--------------|-----------------|----------|
| Tesseract (local) | 30MB+ per image | 4-56s, 98% CPU | Good for clean text |
| Claude Vision API | ~0 (remote) | 2-5s | Excellent for complex layouts |
| Client-side OCR | ~0 | Variable | Inconsistent |

**Recommendation:** Claude Vision API because:
- Zero Pi memory footprint
- Single API call does OCR + structured extraction
- Handles handwritten recipes and complex cookbook layouts
- Already have Anthropic integration and budget tracking
- Cost: ~$0.01 per image (fits EUR 5/month budget)

### Best Practice: Client-Side Image Preprocessing

Resize before upload to reduce bandwidth:

```javascript
async function prepareImage(file, maxWidth = 1200) {
  return new Promise((resolve) => {
    const img = new Image();
    img.onload = () => {
      const canvas = document.createElement('canvas');
      const scale = Math.min(1, maxWidth / img.width);
      canvas.width = img.width * scale;
      canvas.height = img.height * scale;

      const ctx = canvas.getContext('2d');
      ctx.drawImage(img, 0, 0, canvas.width, canvas.height);

      canvas.toBlob(resolve, 'image/jpeg', 0.85);
    };
    img.src = URL.createObjectURL(file);
  });
}
```

### Suggested Implementation

**API endpoint:**

```python
@app.post("/recipes/import/photo", response_class=HTMLResponse)
async def recipe_import_photo(
    request: Request,
    photo: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    if is_budget_exceeded(db):
        return error_response("Monthly API budget exceeded")

    content = await photo.read()
    if len(content) > 5 * 1024 * 1024:  # 5MB limit
        return error_response("Image too large")

    image_base64 = base64.b64encode(content).decode('utf-8')
    parsed = AIService.parse_recipe_from_image(image_base64, photo.content_type, db)

    return templates.TemplateResponse("recipes/_import_result.html", {
        "request": request,
        "recipe": parsed
    })
```

**AI service:**

```python
@staticmethod
def parse_recipe_from_image(image_base64: str, media_type: str, db: Session) -> dict:
    response = client.messages.create(
        model="claude-sonnet-4-5-20250514",
        max_tokens=4000,
        messages=[{
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": media_type,
                        "data": image_base64
                    }
                },
                {"type": "text", "text": RECIPE_EXTRACTION_PROMPT}
            ]
        }]
    )

    track_usage(db, response.usage.input_tokens, response.usage.output_tokens)
    return json.loads(response.content[0].text)
```

### Pi Impact

None. Processing happens on Anthropic's servers.

---

## Gap 4: Store-Based Shopping Organization (HIGH)

### Current State

`ShoppingItem.category` groups by produce/meat/dairy. User workflow is store-based: Penny -> Aldi -> Rewe.

### Best Practice: Preference Learning System

```
New item "Gluten-free bread" added
  |
  v
Check history: "gluten-free bread" -> Rewe (5x), Aldi (1x)
  |
  v
Suggest: Rewe (highest confidence)
  |
  v
User can override -> Store as manual preference (takes precedence)
```

### Best Practice: Data Model

```python
class Store(Base):
    __tablename__ = 'stores'

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)  # "Penny", "Aldi", "Rewe"
    color = Column(String(7), default='#808080')  # Hex color for UI
    sort_order = Column(Integer, default=0)

class ItemStorePreference(Base):
    __tablename__ = 'item_store_preferences'

    id = Column(Integer, primary_key=True)
    item_name_normalized = Column(String(255), nullable=False)
    store_id = Column(Integer, ForeignKey('stores.id'))
    purchase_count = Column(Integer, default=0)
    last_purchased = Column(DateTime)
    is_manual_override = Column(Boolean, default=False)
```

### Best Practice: Learning Algorithm

```python
def get_suggested_store(db, item_name):
    normalized = item_name.lower().strip()

    # 1. Check manual override first
    override = db.query(ItemStorePreference).filter(
        item_name_normalized == normalized,
        is_manual_override == True
    ).first()

    if override:
        return override.store_id

    # 2. Return store with highest purchase count
    return db.query(ItemStorePreference).filter(
        item_name_normalized == normalized
    ).order_by(purchase_count.desc()).first()

def record_purchase(db, item_name, store_id):
    # Called when item checked off at a store
    pref = get_or_create_preference(item_name, store_id)
    pref.purchase_count += 1
    pref.last_purchased = datetime.utcnow()
    db.commit()
```

### Best Practice: UX Patterns

- Tabs for each store at top of list
- "Unassigned" section for new items
- Swipe or tap to reassign store
- Visual store colors for quick scanning

### Pi Impact

Minimal. Simple SQL queries, no ML models.

---

## Gap 5: Drag-and-Drop Meal Planning (MEDIUM)

### Current State

Meals can be added/deleted but not moved between days.

### Best Practice: Touch-Friendly Requirements

- Minimum touch target: 44x44px (Apple HIG) / 48x48dp (Material)
- Visual feedback on drag start (scale, shadow)
- Clear drop zone indicators
- Delay on touch to prevent accidental drags while scrolling

### Best Practice: Library Selection

| Library | Status | Touch Support | HTMX Compatible |
|---------|--------|---------------|-----------------|
| **SortableJS** | Active (31k stars) | Built-in | Yes, documented |
| jQuery UI Sortable | Deprecated | Poor | N/A |
| html5sortable | Active | Limited | Yes |

**Recommendation:** SortableJS - actively maintained, touch-friendly, HTMX examples exist.

### Suggested Implementation

```html
<script src="https://cdn.jsdelivr.net/npm/sortablejs@1.15.0/Sortable.min.js"></script>

<div class="meal-plan-week">
  {% for day in days %}
  <div class="day-column">
    <h3>{{ day.name }}</h3>
    <form hx-post="/meal-plan/reorder" hx-trigger="end" hx-swap="none">
      <input type="hidden" name="date" value="{{ day.date }}">
      <div class="meal-list sortable-meals" data-date="{{ day.date }}">
        {% for meal in day.meals %}
        <div class="meal-card" data-meal-id="{{ meal.id }}">
          <span class="drag-handle">&#9776;</span>
          {{ meal.recipe.title }}
        </div>
        {% endfor %}
      </div>
    </form>
  </div>
  {% endfor %}
</div>

<script>
document.querySelectorAll('.sortable-meals').forEach(el => {
  new Sortable(el, {
    group: 'meals',
    animation: 150,
    handle: '.drag-handle',
    delay: 100,
    delayOnTouchOnly: true,
    onEnd: evt => htmx.trigger(evt.to.closest('form'), 'end')
  });
});
</script>
```

### Pi Impact

None. Runs entirely in browser.

---

## Additional Issues Found

### Broken: Recipe Edit Route

- **UI (`detail.html:100`):** Links to `/recipes/{id}/edit`
- **Backend (`main.py`):** Route does not exist
- **Fix:** Implement the route or remove the link

### Missing: Add Standalone Shopping Items

- **User Story:** "Add individual items (dog food, household supplies)"
- **Current:** Items only come from recipe ingredients
- **Fix:** Add manual item input to shopping list UI

### Potential Over-Engineering: Document/RAG System

- **Current:** Significant code for document Q&A (`DocumentChunk`, `answer_from_docs`)
- **User Research:** No mention of document Q&A as a priority
- **Observation:** May be over-engineered for stated use case

---

## Implementation Priority

| Priority | Gap | Effort | Impact |
|----------|-----|--------|--------|
| **1** | Offline PWA (local JS/CSS, service worker, IndexedDB) | High | Fixes dealbreaker |
| **2** | Add manual shopping items | Low | Completes core flow |
| **3** | Shared access (household passphrase + SSE) | Medium | Enables collaboration |
| **4** | Store-based shopping list grouping | Medium | Matches real workflow |
| **5** | Photo/OCR recipe import | Medium | Completes Must Have |
| **6** | Fix recipe edit route | Low | Fixes broken link |
| **7** | Drag-and-drop meal movement | Medium | Improves UX |

---

## Sources

- MDN: Making PWAs work offline with service workers
- MDN: Offline and background operation
- LogRocket: Offline-first frontend apps in 2025
- Dexie.js documentation
- Chrome Workbox documentation
- HTMX SSE Extension Documentation
- FastAPI SSE Implementation Guide
- Anthropic Vision API Documentation
- SortableJS GitHub Repository
- HTMX Sortable Example
