# FamilyMeal User Research

## Interview Log

| Name    | Date       | Duration | Method    |
|---------|------------|----------|-----------|
| Carsten | 2026-01-31 | ~30 min  | Text chat |

---

## User Personas

### Persona: Carsten (Primary User)

**Household:** Lives with wife, 7-month-old son, and 40kg Rottweiler (Cleo)

**Role in household:** Shared meal planning and cooking responsibilities with wife. Often does the shopping run.

**Tech comfort:** High. Comfortable with phone and laptop. Has a Raspberry Pi running the FamilyMeal app. Uses Android.

**Cooking relationship:** Practical cook. Rotates through familiar meals, occasionally tries new recipes. Values efficiency (meal prep) over culinary exploration.

**Key motivations:**
- Reduce friction in meal planning (had a working system, but overhead became too much)
- Stop losing recipes scattered across bookmarks and screenshots
- Streamline the Saturday shopping run across three stores
- Get back to meal prepping now that life with baby has settled

**Key frustrations:**
- WhatsApp screenshot workflow for shopping lists is clunky
- Recipes get lost in browser bookmarks and Instagram saves
- Coordinating with wife requires multiple apps and manual effort
- Ads and screen timeout when viewing recipes while cooking

**Dietary considerations:** Wife requires gluten-free food

**Quote:** "We used to write down the meals for each day on paper, create a shopping list for the week but this got too tedious."

---

### Persona: Carsten's Wife (Secondary User)

**Role in household:** Co-plans meals, creates the initial shopping list, sometimes adds items while Carsten is already at the store.

**Tech comfort:** Uses iPhone. Familiar with the native iOS Reminders/Todo app.

**Key behaviors:**
- Creates shopping lists on iPhone
- Screenshots and sends via WhatsApp
- Sends follow-up texts for forgotten items
- Needs gluten-free options (drives the Rewe stop)

**Quote (paraphrased):** Uses the iPhone todo app; expects tap-to-check simplicity.

---

## Current Workflows

### Weekly Meal Planning (Past System - Now Lapsed)

1. Mid-week or Friday: Sit down together and discuss what to eat
2. Consider what's already at home
3. Write meals for each day on paper
4. Create shopping list based on planned meals
5. Saturday: Shop at Penny, Aldi, Rewe (in that order)
6. Saturday/Sunday: Meal prep 2-3 dishes (some fridged, some frozen)
7. Week: Eat prepped meals, minimal daily cooking

**Why it stopped:** Too tedious to maintain manually with a new baby. The overhead of paper planning and list creation became unsustainable.

**Pain points in this workflow:**
- Manual transcription from meals to shopping list
- No easy way to reuse previous meal plans
- Paper-based system doesn't sync or persist

**Opportunities:**
- Automate ingredient extraction from recipes
- Make meal-to-day assignment quick (single tap)
- Preserve meal history for easy repetition

---

### Shopping List Coordination (Current Workaround)

1. Wife creates list on iPhone
2. Screenshots the list
3. Sends screenshot to Carsten via WhatsApp
4. Carsten views image at store
5. Edits image (crosses out items) as he shops
6. Wife sends follow-up texts for forgotten items
7. Carsten checks multiple images/messages while shopping

**Pain points in this workflow:**
- Static image can't be updated
- Must check multiple screenshots if list was sent in parts
- Follow-up texts can be missed
- Editing photos is tedious
- No organization by store

**Opportunities:**
- Real-time shared list (within architectural constraints)
- Group items by store (Penny, Aldi, Rewe)
- Tap to check off, items stay visible but crossed out
- Works offline in browser

---

### Recipe Discovery and Storage (Current State)

1. Find recipe via Google or Instagram
2. Bookmark or save within platform
3. Hope to find it again later
4. Often fail to find it again

**Pain points in this workflow:**
- Recipes scattered across multiple platforms
- No centralized storage
- Bookmarks get buried
- Instagram saves are hard to search
- Physical cookbooks can't be easily referenced digitally

**Opportunities:**
- Single repository for all recipes
- Import via URL paste
- Import via photo/screenshot (OCR extraction)
- Extract ingredients and steps automatically

---

### Three-Store Shopping Route

**Store order:** Penny (first) -> Aldi (second) -> Rewe (last)

**Logic:**
- Penny: Certain preferred items, cheapest
- Aldi: Other preferred items, cheap
- Rewe: Most expensive, but best gluten-free selection for wife

**Current state:** All in their heads. No formal tracking of what to buy where.

**Opportunity:** Shopping list grouped by store, matching their actual route.

---

## Pain Points (Prioritized)

| Pain Point | Frequency | Severity | Users Affected |
|------------|-----------|----------|----------------|
| Shopping list not synced/shared properly | Weekly | High | Both |
| Recipes get lost across platforms | Ongoing | High | Both |
| Manual list creation is tedious | Weekly | High | Both |
| No store-based grouping in list | Weekly | Medium | Carsten |
| Ads/scrolling issues when cooking | Often | Medium | Both |
| Can't capture recipes from photos/books | Occasional | Medium | Both |
| No system for tracking meal prep in fridge/freezer | Weekly | Low | Both |

---

## User Stories

### Must Have

- As a user, I want to save recipes by pasting a URL so that I don't lose recipes in browser bookmarks
- As a user, I want to save recipes by taking a photo so that I can capture recipes from books or handwritten notes
- As a user, I want recipes to automatically extract ingredients and cooking steps so that I don't have to type them manually
- As a user, I want to generate a shopping list from selected recipes so that I don't have to manually transcribe ingredients
- As a user, I want to add individual items to the shopping list so that I can include non-recipe items (e.g., dog food, household supplies)
- As a user, I want to assign meals to days of the week so that I can plan ahead
- As a user, I want to move meals between days easily so that I can adjust when plans change
- As a user, I want to tap items to check them off so that shopping feels quick and intuitive
- As a user, I want checked items to stay visible (crossed out) so that I can see what I've already bought
- As a user, I want the shopping list to work offline so that it functions reliably in stores with poor signal
- As a user, I want my wife and I to both be able to add/edit the list so that we can collaborate

### Should Have

- As a user, I want the shopping list grouped by store (Penny, Aldi, Rewe) so that I can shop efficiently on my route
- As a user, I want to browse my saved recipes when planning meals so that I can choose from what I know
- As a user, I want to edit imported recipes so that I can adjust ingredients or add notes
- As a user, I want to archive old shopping lists so that I can reference them later

### Nice to Have

- As a user, I want to ask for meal suggestions only when I request them so that I get help without being nagged
- As a user, I want to track what's in my fridge/freezer from meal prep so that I remember to use it
- As a user, I want to photograph receipts and track spending so that I can see how much groceries cost
- As a user, I want items added by my wife to appear highlighted so that I notice new additions at the store

---

## Feature Ideas

| Feature | Addresses Pain Point | Complexity | Priority |
|---------|---------------------|------------|----------|
| URL-based recipe import | Recipes get lost | Medium | High |
| Photo/OCR recipe import | Can't capture from books | High | High |
| Auto-extract ingredients + steps | Manual entry tedious | Medium | High |
| Shopping list from recipes | Manual list creation | Medium | High |
| Add standalone list items | Not everything is a recipe | Low | High |
| Weekly meal calendar | No planning structure | Medium | High |
| Tap-to-check list items | UX expectation | Low | High |
| Offline shopping list | Reliability in stores | Medium | High |
| Store-based list grouping | Inefficient shopping | Medium | Medium |
| Shared household access | Coordination issues | Medium | Medium |
| Recipe editing after import | Customization needs | Low | Medium |
| Shopping list archive | Reference past shops | Low | Low |
| On-demand meal suggestions | Occasional inspiration | Medium | Low |
| Meal prep tracker | Forget what's prepped | Medium | Low |
| Receipt photo + cost tracking | Budget awareness | High | Low |
| Real-time sync notifications | Wife adds item mid-shop | High | Low |

---

## Key Insights

1. **The system existed and worked; the overhead killed it.** Carsten and his wife had an effective meal planning + meal prep routine. They didn't abandon it because it was flawed, but because maintaining it manually became unsustainable with a new baby. The app's job is to reduce friction, not reinvent their workflow.

2. **Reliability beats features.** The two stated dealbreakers were: (1) grocery list not created correctly, and (2) offline mode not working. If the core functionality isn't rock-solid, nothing else matters. Voice control and fancy AI suggestions are explicitly unwanted.

3. **The app should be a tool, not a coach.** Carsten doesn't want meal suggestions pushed at him. He doesn't want to feel guilty when Wednesday's pasta becomes Thursday's takeout. The app should support flexibility, not enforce rigidity.

4. **The three-store route is a unique workflow.** Grouping shopping items by store (Penny -> Aldi -> Rewe) maps directly to their real-world behavior and would provide immediate, tangible value.

5. **WhatsApp screenshots are a workaround worth understanding.** The current system (screenshot list, send via chat, edit image while shopping) reveals exactly what's missing: a shared, checkable, offline-capable list. But it also shows they've made do—so the app needs to be genuinely better, not just different.

6. **Gluten-free is a background constraint, not a feature request.** They've adapted their cooking and shopping to accommodate it. The app doesn't need special GF features—it just needs to not get in the way of how they already handle it.

7. **Both users need to contribute, but from their own devices.** Shared access isn't about permissions or accounts; it's about practical collaboration. Wife adds things from her iPhone, Carsten checks them off from his Android at the store.

8. **Cooking UI is less critical than expected.** Carsten was uncertain about cooking-time features. The Thermomix handles some recipes interactively, and for others, "phone or laptop" is fine. The pain points (ads, scrolling) are about external recipe sites, not the app itself. Once recipes are imported cleanly, the cooking experience may solve itself.

---

## Architectural Considerations

Based on the interview, the current Raspberry Pi-based local architecture creates some constraints:

- **Offline-first is essential:** The shopping list must work without internet at stores
- **Local network sync:** Currently designed to sync when on home WiFi
- **Real-time cross-device sync is not currently supported:** Wife adding items while Carsten is at the store would require architectural changes
- **PWA or native app may be needed:** Browser-based works, but a proper app would improve the experience (especially for iOS home screen shortcuts and offline reliability)

---

## Open Questions

- How should store assignment work? Manual per-item, learned from history, or user-defined defaults?
- What's the right UX for "browse recipes and add to day"? List view, card view, search?
- How to handle recipe scaling (e.g., recipe serves 4, but they need 6 portions for meal prep)?
- Should the app track recipe history (when did we last make this)?
- What happens when a recipe fails to import cleanly? Manual correction flow?
- How important is the baby food tracking (100 ingredients in first year)? Separate feature or just use meal planning?
- What's the MVP for shared access given the local-first architecture?

---

## Next Steps

1. Validate these findings with Carsten's wife (secondary user interview)
2. Prioritize MVP features: recipe import, shopping list generation, offline tap-to-check
3. Design store grouping UX
4. Investigate offline-first PWA architecture for reliable mobile experience
5. Prototype the "Friday planning" flow: browse recipes -> add to days -> generate list
