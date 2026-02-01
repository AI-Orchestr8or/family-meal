# Software Requirements Specification
# FamilyMeal Orchestrator v2.0

> **Document Version:** 1.0
> **Status:** Draft
> **Last Updated:** 2026-02-01
> **Derived From:** Architecture Gap Analysis (2026-01-31), User Research Findings

---

## Table of Contents

1. [Introduction](#1-introduction)
2. [Stakeholders and User Profiles](#2-stakeholders-and-user-profiles)
3. [System Constraints](#3-system-constraints)
4. [Glossary](#4-glossary)
5. [Requirements Overview](#5-requirements-overview)
6. [Functional Requirements](#6-functional-requirements)
7. [Non-Functional Requirements](#7-non-functional-requirements)
8. [Data Requirements](#8-data-requirements)
9. [Interface Requirements](#9-interface-requirements)
10. [Assumptions and Dependencies](#10-assumptions-and-dependencies)
11. [Out of Scope](#11-out-of-scope)
12. [Traceability Matrix](#12-traceability-matrix)
13. [Revision History](#13-revision-history)

---

## 1. Introduction

### 1.1 Purpose

This document specifies the functional and non-functional requirements for FamilyMeal Orchestrator v2.0. It transforms identified gaps from user research into testable, traceable requirements that guide implementation and verification.

### 1.2 Scope

FamilyMeal Orchestrator is a self-hosted, privacy-focused web application for:
- Recipe management and import
- Weekly meal planning
- Shopping list generation and management
- Household collaboration

The system runs on resource-constrained hardware (Raspberry Pi 3B+) and must function reliably without continuous internet connectivity.

### 1.3 Document Conventions

| Convention | Meaning |
|------------|---------|
| **SHALL** | Mandatory requirement; must be implemented |
| **SHOULD** | Recommended; implement unless justification exists |
| **MAY** | Optional; implement if resources permit |
| **[REQ-XXX-000]** | Requirement identifier (Category-Subcategory-Number) |

### 1.4 Requirement Identifier Schema

```
REQ-{Category}-{Number}

Categories:
  OFF = Offline Functionality
  HH  = Household/Multi-User
  RCP = Recipe Management
  SHP = Shopping List
  MPL = Meal Planning
  UI  = User Interface
  SEC = Security
  PRF = Performance
  DAT = Data Management
```

---

## 2. Stakeholders and User Profiles

### 2.1 Primary Users

| User Profile | Description | Key Needs |
|--------------|-------------|-----------|
| **Household Planner** | Primary meal planner, manages recipes and weekly plans | Efficient recipe capture, quick meal assignment |
| **Household Shopper** | Executes shopping trips, may be same or different person | Reliable offline list, store-based organization |
| **Household Contributor** | Adds items, suggests meals, uses shared lists | Easy item addition, real-time sync |

### 2.2 Stakeholder Needs Traceability

| Stakeholder Need | Source | Priority | Derived Requirements |
|------------------|--------|----------|---------------------|
| SN-01: Reliable shopping list at store | User Research | Critical | REQ-OFF-001 through REQ-OFF-006 |
| SN-02: Both partners contribute from own devices | User Research | Critical | REQ-HH-001 through REQ-HH-007 |
| SN-03: Capture recipes quickly (photo) | User Research | High | REQ-RCP-001 through REQ-RCP-004 |
| SN-04: Add non-recipe items to list | User Research | High | REQ-SHP-001 through REQ-SHP-003 |
| SN-05: Organize by store, not category | User Research | High | REQ-SHP-004 through REQ-SHP-008 |
| SN-06: Move meals between days easily | User Research | Medium | REQ-MPL-001 through REQ-MPL-003 |

---

## 3. System Constraints

### 3.1 Hardware Constraints

| Constraint ID | Description | Impact |
|---------------|-------------|--------|
| HC-01 | Target device: Raspberry Pi 3B+ | Max 1GB RAM available |
| HC-02 | ARM architecture (armv7l) | Must use compatible libraries |
| HC-03 | SD card storage | Optimize write operations |

### 3.2 Software Constraints

| Constraint ID | Description | Impact |
|---------------|-------------|--------|
| SC-01 | Python 3.11+ runtime | Language/library selection |
| SC-02 | SQLite database | Single-writer limitation |
| SC-03 | No build step for frontend | No webpack/vite; vanilla JS or CDN |

### 3.3 Business Constraints

| Constraint ID | Description | Impact |
|---------------|-------------|--------|
| BC-01 | Anthropic API budget: EUR 5/month | Limit AI feature usage |
| BC-02 | Privacy-first: no cloud sync | All data stays on local network |
| BC-03 | Single household per instance | No multi-tenancy required |

---

## 4. Glossary

| Term | Definition |
|------|------------|
| **Household** | A group of users sharing a single FamilyMeal instance |
| **Shopping Trip** | A single visit to one or more stores to purchase items |
| **Store** | A retail location where items are purchased (e.g., Aldi, Rewe) |
| **Meal Slot** | A specific meal type on a specific date (e.g., Tuesday Dinner) |
| **Offline Mode** | Application state when network is unavailable |
| **Sync Queue** | Local storage of pending changes awaiting network sync |
| **PWA** | Progressive Web App; installable web application with offline capability |
| **SSE** | Server-Sent Events; HTTP-based real-time server-to-client messaging |

---

## 5. Requirements Overview

### 5.1 Priority Summary (MoSCoW)

| Priority | Count | Description |
|----------|-------|-------------|
| **Must Have** | 14 | Critical for v2.0 release; includes dealbreakers |
| **Should Have** | 8 | Important but workarounds exist |
| **Could Have** | 4 | Desirable if time permits |
| **Won't Have** | 3 | Explicitly excluded from this release |

### 5.2 Dependency Graph

```
REQ-OFF-001 (Service Worker)
    │
    ├── REQ-OFF-002 (Asset Caching)
    ├── REQ-OFF-003 (Data Caching)
    │       │
    │       └── REQ-OFF-004 (Sync Queue)
    │
    └── REQ-OFF-005 (Offline Indicators)

REQ-HH-001 (Household Model)
    │
    ├── REQ-HH-002 (Device Sessions)
    ├── REQ-HH-003 (Passphrase Auth)
    │
    └── REQ-HH-004 (Real-Time Sync)
            │
            └── REQ-HH-005 (Conflict Resolution)
```

---

## 6. Functional Requirements

### 6.1 Offline Functionality (OFF)

#### REQ-OFF-001: Service Worker Registration

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-01 |
| **Description** | The application SHALL register a service worker on first visit to enable offline functionality. |

**Acceptance Criteria:**
1. Service worker registers successfully on page load
2. Service worker activates within 5 seconds of registration
3. Browser DevTools shows service worker as "activated and running"
4. Service worker persists across browser sessions

**Verification Method:** Automated test + manual inspection

---

#### REQ-OFF-002: Static Asset Caching

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-01 |
| **Depends On** | REQ-OFF-001 |
| **Description** | The application SHALL cache all static assets locally to eliminate CDN dependencies. |

**Acceptance Criteria:**
1. HTML shell, CSS, and JavaScript files are served from local `/static/` directory
2. All static assets are cached on service worker install
3. Cached assets load successfully when network is disabled
4. No requests to `cdn.tailwindcss.com`, `unpkg.com`, or other CDNs after initial cache

**Verification Method:**
- Disable network in DevTools
- Verify page renders correctly
- Verify no failed network requests for static assets

---

#### REQ-OFF-003: Shopping List Data Caching

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-01 |
| **Depends On** | REQ-OFF-001 |
| **Description** | The application SHALL cache active shopping list data in IndexedDB for offline access. |

**Acceptance Criteria:**
1. Active shopping list is stored in IndexedDB within 1 second of load
2. Shopping list displays correctly when network is disabled
3. All items, quantities, units, and checked states are preserved offline
4. IndexedDB storage does not exceed 50MB per shopping list

**Verification Method:**
1. Load shopping list while online
2. Disable network
3. Refresh page
4. Verify all items display with correct state

---

#### REQ-OFF-004: Offline Mutation Queue

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-01 |
| **Depends On** | REQ-OFF-003 |
| **Description** | The application SHALL queue user mutations (item toggles, additions) when offline and sync when connectivity returns. |

**Acceptance Criteria:**
1. User can toggle item checked state while offline
2. User can add new items while offline
3. Changes persist in IndexedDB immediately
4. UI reflects changes instantly (optimistic update)
5. Queued changes sync to server within 5 seconds of connectivity restoration
6. Sync queue processes in FIFO order
7. Failed syncs retry with exponential backoff (max 3 attempts)

**Verification Method:**
1. Go offline
2. Toggle 3 items, add 1 new item
3. Verify UI updates immediately
4. Go online
5. Verify server state matches local state within 10 seconds

---

#### REQ-OFF-005: Offline Status Indicator

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-01 |
| **Description** | The application SHALL display clear visual indication of online/offline status. |

**Acceptance Criteria:**
1. Offline indicator appears within 2 seconds of losing connectivity
2. Indicator is visible without scrolling (fixed position)
3. Indicator text states "Offline - changes will sync when online"
4. Indicator disappears within 2 seconds of connectivity restoration
5. Color contrast ratio meets WCAG AA (4.5:1 minimum)

**Verification Method:** Manual testing with network toggle

---

#### REQ-OFF-006: PWA Installation

| Attribute | Value |
|-----------|-------|
| **Priority** | Should Have |
| **Source** | SN-01 |
| **Description** | The application SHOULD be installable as a PWA on mobile devices. |

**Acceptance Criteria:**
1. Valid `manifest.json` with required fields (name, icons, start_url, display)
2. Icons provided at 192x192 and 512x512 pixels
3. Install prompt appears on supported browsers (Chrome, Edge, Safari)
4. Installed app launches in standalone mode (no browser chrome)
5. Installed app icon appears on device home screen

**Verification Method:** Lighthouse PWA audit score >= 90

---

### 6.2 Household Multi-User Access (HH)

#### REQ-HH-001: Household Data Model

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-02 |
| **Description** | The system SHALL support a household entity that owns all recipes, meal plans, and shopping lists. |

**Acceptance Criteria:**
1. Database includes `households` table with id, name, passphrase_hash, created_at
2. All existing tables (recipes, meal_plans, shopping_lists) include household_id foreign key
3. Queries filter by household_id from session
4. Data isolation: Device A in Household 1 cannot access Household 2 data

**Verification Method:** Database schema inspection + integration test

---

#### REQ-HH-002: Device Session Management

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-02 |
| **Depends On** | REQ-HH-001 |
| **Description** | The system SHALL track authenticated device sessions with unique tokens. |

**Acceptance Criteria:**
1. Database includes `device_sessions` table with id, household_id, token, device_name, last_seen
2. Session token is cryptographically random (min 32 bytes)
3. Token stored in HTTP-only cookie with SameSite=Strict
4. Session expires after 30 days of inactivity
5. Device name is user-provided or auto-generated from User-Agent

**Verification Method:** Security review + automated test

---

#### REQ-HH-003: Household Passphrase Authentication

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-02 |
| **Depends On** | REQ-HH-001 |
| **Description** | The system SHALL authenticate devices using a shared household passphrase. |

**Acceptance Criteria:**
1. First-run setup prompts for household name and passphrase
2. Passphrase minimum length: 8 characters
3. Passphrase hashed using bcrypt with cost factor 12
4. New devices join by entering household passphrase
5. Incorrect passphrase shows generic error (no enumeration)
6. Rate limiting: max 5 attempts per minute per IP

**Verification Method:** Security test + manual verification

---

#### REQ-HH-004: Real-Time Data Synchronization

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-02 |
| **Depends On** | REQ-HH-002 |
| **Description** | The system SHALL synchronize shopping list changes to all connected household devices in real-time. |

**Acceptance Criteria:**
1. Changes propagate to other devices within 2 seconds
2. Uses Server-Sent Events (SSE) for server-to-client push
3. SSE connection auto-reconnects on disconnect
4. Events include: item_added, item_toggled, item_deleted, list_cleared
5. Event payload includes item data and timestamp

**Verification Method:**
1. Open shopping list on Device A and Device B
2. Toggle item on Device A
3. Verify Device B updates within 2 seconds

---

#### REQ-HH-005: Conflict Resolution

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-02 |
| **Depends On** | REQ-HH-004 |
| **Description** | The system SHALL resolve concurrent edit conflicts using last-write-wins semantics. |

**Acceptance Criteria:**
1. Each mutation includes client timestamp
2. Server compares timestamps; latest write persists
3. Conflicting client receives corrected state via SSE
4. No data corruption from concurrent edits
5. Conflict resolution is transparent to user (no manual intervention)

**Verification Method:** Automated concurrency test with simulated latency

---

#### REQ-HH-006: Household Member List

| Attribute | Value |
|-----------|-------|
| **Priority** | Should Have |
| **Source** | SN-02 |
| **Description** | The system SHOULD display a list of connected devices in the household. |

**Acceptance Criteria:**
1. Settings page shows all devices with name and last_seen
2. Current device is highlighted
3. User can rename their device
4. User can remove other devices (requires re-authentication)

**Verification Method:** Manual UI verification

---

#### REQ-HH-007: Passphrase Change

| Attribute | Value |
|-----------|-------|
| **Priority** | Should Have |
| **Source** | SN-02 |
| **Depends On** | REQ-HH-003 |
| **Description** | The system SHOULD allow changing the household passphrase. |

**Acceptance Criteria:**
1. Passphrase change requires current passphrase
2. All other device sessions are invalidated on change
3. Current device remains authenticated
4. Confirmation prompt warns about session invalidation

**Verification Method:** Manual test + session verification

---

### 6.3 Recipe Management (RCP)

#### REQ-RCP-001: Photo-Based Recipe Import

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-03 |
| **Description** | The system SHALL allow users to import recipes by photographing a recipe card, cookbook page, or handwritten note. |

**Acceptance Criteria:**
1. Camera capture available on mobile devices
2. File upload available on desktop
3. Accepted formats: JPEG, PNG, HEIC, WebP
4. Maximum file size: 5MB (enforced client-side and server-side)
5. Image resized client-side to max 1200px width before upload
6. Processing indicator shown during AI extraction
7. Extracted recipe presented for user review before save

**Verification Method:**
1. Photograph a printed recipe
2. Upload via mobile camera
3. Verify extracted title, ingredients, and instructions
4. Confirm save creates valid recipe

---

#### REQ-RCP-002: Recipe Extraction Accuracy

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-03 |
| **Depends On** | REQ-RCP-001 |
| **Description** | The AI-powered recipe extraction SHALL achieve minimum accuracy thresholds. |

**Acceptance Criteria:**
1. Title extraction: 95% accuracy (exact or semantically equivalent)
2. Ingredient list: 90% of ingredients captured with correct quantities
3. Instructions: 85% of steps captured in correct order
4. Extraction completes within 10 seconds
5. Graceful failure: If extraction fails, user can manually enter recipe

**Verification Method:** Test suite with 20 sample recipe images, measure accuracy

---

#### REQ-RCP-003: Recipe Edit Capability

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | Gap Analysis |
| **Description** | The system SHALL allow editing of existing recipes. |

**Acceptance Criteria:**
1. Edit button visible on recipe detail page
2. Edit form pre-populated with current recipe data
3. All fields editable: title, description, prep time, cook time, servings, ingredients, instructions
4. Ingredients can be added, modified, or removed
5. Instructions can be reordered, added, modified, or removed
6. Save updates existing record (not create new)
7. Cancel returns to detail page without changes

**Verification Method:** End-to-end test of edit flow

---

#### REQ-RCP-004: Recipe Import Budget Check

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | BC-01 |
| **Description** | The system SHALL prevent recipe imports when monthly API budget is exceeded. |

**Acceptance Criteria:**
1. Budget check occurs before API call
2. If budget exceeded, user sees clear message with current usage and limit
3. Message includes date when budget resets (1st of next month)
4. Existing recipes remain fully functional
5. Manual recipe creation remains available

**Verification Method:** Set budget to EUR 0.01, attempt import, verify block

---

### 6.4 Shopping List Management (SHP)

#### REQ-SHP-001: Manual Item Addition

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-04 |
| **Description** | The system SHALL allow adding items to shopping lists that are not from recipes. |

**Acceptance Criteria:**
1. "Add item" input field visible on shopping list page
2. Minimum input: item name only
3. Optional input: quantity, unit
4. New items appear immediately in list
5. New items default to "Unassigned" store
6. Works offline (queued for sync)

**Verification Method:** Add "Dog food" manually, verify appears in list

---

#### REQ-SHP-002: Quick Add from History

| Attribute | Value |
|-----------|-------|
| **Priority** | Should Have |
| **Source** | SN-04 |
| **Description** | The system SHOULD suggest previously added items when typing. |

**Acceptance Criteria:**
1. Autocomplete appears after 2+ characters typed
2. Suggestions from last 100 unique items
3. Selection populates name, quantity, unit from history
4. Suggestions ranked by frequency
5. Maximum 5 suggestions shown

**Verification Method:** Add "Milk" 3 times, type "Mi", verify "Milk" suggested

---

#### REQ-SHP-003: Item Deletion

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-04 |
| **Description** | The system SHALL allow removing items from shopping lists. |

**Acceptance Criteria:**
1. Delete action available per item (swipe or button)
2. Confirmation not required (undo available)
3. Undo option shown for 5 seconds after delete
4. Deleted items removed from IndexedDB and server
5. Works offline (queued for sync)

**Verification Method:** Delete item, verify removal, test undo

---

#### REQ-SHP-004: Store Entity Management

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-05 |
| **Description** | The system SHALL allow users to define stores where they shop. |

**Acceptance Criteria:**
1. Settings page includes "Manage Stores" section
2. Users can add stores with name and optional color
3. Users can edit store name and color
4. Users can delete stores (items reassigned to "Unassigned")
5. Users can reorder stores (defines shopping route order)
6. Default stores on first run: none (user defines their own)

**Verification Method:** Create 3 stores, reorder, delete 1, verify persistence

---

#### REQ-SHP-005: Store-Based List Organization

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-05 |
| **Depends On** | REQ-SHP-004 |
| **Description** | The system SHALL group shopping list items by store. |

**Acceptance Criteria:**
1. Shopping list displays tabs or sections per store
2. Store order matches user-defined route order
3. "Unassigned" section shown for items without store
4. Item count shown per store tab
5. Completed items can be hidden per store
6. Store color visible as accent (border or background)

**Verification Method:** Assign items to different stores, verify grouping

---

#### REQ-SHP-006: Item Store Assignment

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-05 |
| **Depends On** | REQ-SHP-004 |
| **Description** | The system SHALL allow assigning items to specific stores. |

**Acceptance Criteria:**
1. Each item shows current store assignment
2. Tap/click on store opens store selector
3. Store selector shows all defined stores
4. Selection immediately moves item to new store section
5. Works offline (queued for sync)

**Verification Method:** Assign item to Store A, change to Store B, verify move

---

#### REQ-SHP-007: Store Preference Learning

| Attribute | Value |
|-----------|-------|
| **Priority** | Should Have |
| **Source** | SN-05 |
| **Depends On** | REQ-SHP-006 |
| **Description** | The system SHOULD learn and suggest store preferences for items. |

**Acceptance Criteria:**
1. System tracks which store items are purchased from
2. New instances of same item default to most frequent store
3. Manual override is saved as preference
4. Preference based on normalized item name (case-insensitive, trimmed)
5. Minimum 2 purchases before auto-assignment

**Verification Method:** Buy "Bread" at Aldi 3x, add new "Bread", verify Aldi suggested

---

#### REQ-SHP-008: Store-Based Completion Tracking

| Attribute | Value |
|-----------|-------|
| **Priority** | Should Have |
| **Source** | SN-05 |
| **Description** | The system SHOULD track completion progress per store. |

**Acceptance Criteria:**
1. Each store tab shows "X of Y items" or percentage
2. Visual progress bar or indicator per store
3. "All done" message when store section 100% complete
4. Overall list completion shown in header

**Verification Method:** Complete all items in one store, verify progress display

---

### 6.5 Meal Planning (MPL)

#### REQ-MPL-001: Drag-and-Drop Meal Movement

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-06 |
| **Description** | The system SHALL allow moving meals between days and meal slots via drag-and-drop. |

**Acceptance Criteria:**
1. Meals are draggable on desktop (mouse) and mobile (touch)
2. Visual feedback on drag start (lift, shadow)
3. Drop zones highlight on drag over
4. Drop between days moves meal to new date
5. Drop within same day reorders meals
6. Animation on drop (settle into position)
7. Touch drag requires 100ms hold (prevents scroll conflicts)

**Verification Method:** Drag meal from Monday to Wednesday, verify date change persists

---

#### REQ-MPL-002: Meal Deletion Confirmation

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-06 |
| **Description** | The system SHALL require confirmation before deleting planned meals. |

**Acceptance Criteria:**
1. Delete action (button or swipe) triggers confirmation
2. Confirmation shows recipe name and date
3. Confirm removes meal from plan
4. Cancel returns to previous state
5. No confirmation needed if drag-to-delete zone used

**Verification Method:** Attempt delete, verify confirmation dialog appears

---

#### REQ-MPL-003: Weekly Navigation

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Source** | SN-06 |
| **Description** | The system SHALL allow navigating between weeks in meal plan view. |

**Acceptance Criteria:**
1. Previous/Next week buttons always visible
2. "Today" button jumps to current week
3. Current week dates displayed in header
4. Today's date visually highlighted
5. Weeks start on Monday (European convention)
6. Navigation works without full page reload (HTMX)

**Verification Method:** Navigate 2 weeks forward, return via Today button

---

---

## 7. Non-Functional Requirements

### 7.1 Performance (PRF)

#### REQ-PRF-001: Page Load Time

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Description** | Pages SHALL load within 3 seconds on first visit and 1 second on subsequent visits. |

**Acceptance Criteria:**
1. Time to First Contentful Paint (FCP) < 2 seconds
2. Time to Interactive (TTI) < 3 seconds on first load
3. TTI < 1 second on cached load
4. Measured on Raspberry Pi 3B+ over local network
5. Measured with Chrome DevTools throttling: "Fast 3G"

**Verification Method:** Lighthouse performance audit

---

#### REQ-PRF-002: Memory Usage

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Description** | Server process memory usage SHALL not exceed 512MB under normal operation. |

**Acceptance Criteria:**
1. Uvicorn process RSS < 512MB with 5 concurrent users
2. No memory leaks over 24-hour operation
3. Memory returns to baseline after request spike

**Verification Method:** Monitor with `htop` during load test

---

#### REQ-PRF-003: Concurrent Users

| Attribute | Value |
|-----------|-------|
| **Priority** | Should Have |
| **Description** | The system SHOULD support 5 concurrent users without degradation. |

**Acceptance Criteria:**
1. Response time < 2 seconds with 5 concurrent requests
2. No request failures under 5 concurrent users
3. SSE connections stable for all 5 users simultaneously

**Verification Method:** Load test with 5 simulated users

---

### 7.2 Security (SEC)

#### REQ-SEC-001: Passphrase Storage

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Description** | Passphrases SHALL be stored using secure hashing. |

**Acceptance Criteria:**
1. Passphrases hashed with bcrypt, cost factor >= 12
2. No plaintext passphrases in database or logs
3. Hash comparison uses constant-time comparison

**Verification Method:** Database inspection + code review

---

#### REQ-SEC-002: Session Token Security

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Description** | Session tokens SHALL be cryptographically secure. |

**Acceptance Criteria:**
1. Tokens generated using `secrets.token_urlsafe(32)`
2. Tokens stored in HTTP-only cookies
3. Cookies set with SameSite=Strict
4. Cookies set with Secure flag (when HTTPS enabled)

**Verification Method:** Cookie inspection + code review

---

#### REQ-SEC-003: Input Validation

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Description** | All user input SHALL be validated and sanitized. |

**Acceptance Criteria:**
1. SQL injection prevented via parameterized queries (SQLAlchemy)
2. XSS prevented via Jinja2 auto-escaping
3. File uploads validated for type and size
4. Maximum input lengths enforced

**Verification Method:** Security scan + manual penetration test

---

### 7.3 Usability (UI)

#### REQ-UI-001: Touch Target Size

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Description** | All interactive elements SHALL meet minimum touch target size. |

**Acceptance Criteria:**
1. All buttons, links, and form controls >= 44x44 CSS pixels
2. Spacing between adjacent targets >= 8px
3. Verified on actual mobile device

**Verification Method:** Manual measurement + Lighthouse accessibility audit

---

#### REQ-UI-002: Responsive Layout

| Attribute | Value |
|-----------|-------|
| **Priority** | Must Have |
| **Description** | The application SHALL be usable on devices from 320px to 1920px width. |

**Acceptance Criteria:**
1. No horizontal scrolling on any viewport
2. Navigation accessible on all viewports
3. Content readable without zooming
4. Forms usable on mobile keyboards

**Verification Method:** Test on 320px, 768px, 1024px, 1920px viewports

---

---

## 8. Data Requirements

### 8.1 New Database Entities

#### DAT-001: Household Table

```sql
CREATE TABLE households (
    id INTEGER PRIMARY KEY,
    name VARCHAR(100) NOT NULL DEFAULT 'My Household',
    passphrase_hash VARCHAR(256) NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

#### DAT-002: Device Sessions Table

```sql
CREATE TABLE device_sessions (
    id INTEGER PRIMARY KEY,
    household_id INTEGER NOT NULL REFERENCES households(id) ON DELETE CASCADE,
    token VARCHAR(64) UNIQUE NOT NULL,
    device_name VARCHAR(100),
    last_seen DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

#### DAT-003: Stores Table

```sql
CREATE TABLE stores (
    id INTEGER PRIMARY KEY,
    household_id INTEGER NOT NULL REFERENCES households(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    color VARCHAR(7) DEFAULT '#6B7280',
    sort_order INTEGER DEFAULT 0
);
```

#### DAT-004: Item Store Preferences Table

```sql
CREATE TABLE item_store_preferences (
    id INTEGER PRIMARY KEY,
    household_id INTEGER NOT NULL REFERENCES households(id) ON DELETE CASCADE,
    item_name_normalized VARCHAR(255) NOT NULL,
    store_id INTEGER REFERENCES stores(id) ON DELETE SET NULL,
    purchase_count INTEGER DEFAULT 0,
    last_purchased DATETIME,
    is_manual_override BOOLEAN DEFAULT FALSE,
    UNIQUE(household_id, item_name_normalized)
);
```

### 8.2 Schema Modifications

#### DAT-005: Add household_id to Existing Tables

Tables requiring `household_id` foreign key:
- `recipes`
- `meal_plans`
- `shopping_lists`
- `documents`

Migration must:
1. Create default household for existing data
2. Add foreign key column with default
3. Create index on household_id

#### DAT-006: Add store_id to Shopping Items

```sql
ALTER TABLE shopping_items ADD COLUMN store_id INTEGER REFERENCES stores(id) ON DELETE SET NULL;
```

---

## 9. Interface Requirements

### 9.1 External Interfaces

#### INT-001: Anthropic Claude API

| Attribute | Value |
|-----------|-------|
| **Endpoint** | https://api.anthropic.com/v1/messages |
| **Authentication** | API key via `ANTHROPIC_API_KEY` environment variable |
| **Model** | claude-sonnet-4-5-20250514 |
| **Features Used** | Text extraction, Vision (image analysis) |
| **Rate Limits** | Handled via tenacity retry with exponential backoff |
| **Budget** | EUR 5/month, tracked in `api_usage` table |

### 9.2 Internal APIs

#### INT-002: Server-Sent Events Endpoint

| Attribute | Value |
|-----------|-------|
| **Endpoint** | GET /api/events |
| **Authentication** | Session token (cookie) |
| **Content-Type** | text/event-stream |
| **Events** | shopping_item_added, shopping_item_toggled, shopping_item_deleted, shopping_list_updated |
| **Keepalive** | ping event every 30 seconds |

---

## 10. Assumptions and Dependencies

### 10.1 Assumptions

| ID | Assumption | Risk if Invalid |
|----|------------|-----------------|
| A-01 | Household has <=5 concurrent users | Performance degradation |
| A-02 | Users share a single local network | SSE/sync may fail over WAN |
| A-03 | Raspberry Pi has stable power supply | Data corruption on power loss |
| A-04 | Users accept shared passphrase model | Security concerns |
| A-05 | Shopping list conflicts are rare | Data loss with LWW resolution |

### 10.2 Dependencies

| ID | Dependency | Version | Purpose |
|----|------------|---------|---------|
| D-01 | Python | 3.11+ | Runtime |
| D-02 | FastAPI | 0.128+ | Web framework |
| D-03 | SQLAlchemy | 2.0+ | ORM |
| D-04 | Anthropic SDK | 0.76+ | AI integration |
| D-05 | bcrypt | 4.0+ | Passphrase hashing |
| D-06 | Dexie.js | 4.0+ | IndexedDB wrapper (client) |
| D-07 | SortableJS | 1.15+ | Drag-and-drop (client) |

---

## 11. Out of Scope

The following are explicitly **excluded** from v2.0:

| Item | Rationale |
|------|-----------|
| Multi-household/multi-tenant | Adds complexity; single instance per household sufficient |
| Nutritional tracking | Separate concern; not in user research |
| Cloud backup/sync | Violates privacy-first constraint |
| Recipe ratings/reviews | Single household doesn't need social features |
| Integration with grocery delivery | Adds external dependencies |
| Voice input | Requires additional infrastructure |

---

## 12. Traceability Matrix

| Requirement | User Need | Priority | Status |
|-------------|-----------|----------|--------|
| REQ-OFF-001 | SN-01 | Must | Not Started |
| REQ-OFF-002 | SN-01 | Must | Not Started |
| REQ-OFF-003 | SN-01 | Must | Not Started |
| REQ-OFF-004 | SN-01 | Must | Not Started |
| REQ-OFF-005 | SN-01 | Must | Not Started |
| REQ-OFF-006 | SN-01 | Should | Not Started |
| REQ-HH-001 | SN-02 | Must | Not Started |
| REQ-HH-002 | SN-02 | Must | Not Started |
| REQ-HH-003 | SN-02 | Must | Not Started |
| REQ-HH-004 | SN-02 | Must | Not Started |
| REQ-HH-005 | SN-02 | Must | Not Started |
| REQ-HH-006 | SN-02 | Should | Not Started |
| REQ-HH-007 | SN-02 | Should | Not Started |
| REQ-RCP-001 | SN-03 | Must | Not Started |
| REQ-RCP-002 | SN-03 | Must | Not Started |
| REQ-RCP-003 | Gap Analysis | Must | Not Started |
| REQ-RCP-004 | BC-01 | Must | Partial (URL import only) |
| REQ-SHP-001 | SN-04 | Must | Not Started |
| REQ-SHP-002 | SN-04 | Should | Not Started |
| REQ-SHP-003 | SN-04 | Must | Not Started |
| REQ-SHP-004 | SN-05 | Must | Not Started |
| REQ-SHP-005 | SN-05 | Must | Not Started |
| REQ-SHP-006 | SN-05 | Must | Not Started |
| REQ-SHP-007 | SN-05 | Should | Not Started |
| REQ-SHP-008 | SN-05 | Should | Not Started |
| REQ-MPL-001 | SN-06 | Must | Not Started |
| REQ-MPL-002 | SN-06 | Must | Not Started |
| REQ-MPL-003 | SN-06 | Must | Partial (nav exists, no Today button) |
| REQ-PRF-001 | - | Must | Unknown |
| REQ-PRF-002 | HC-01 | Must | Unknown |
| REQ-PRF-003 | - | Should | Unknown |
| REQ-SEC-001 | - | Must | Not Started |
| REQ-SEC-002 | - | Must | Not Started |
| REQ-SEC-003 | - | Must | Partial (SQLAlchemy in use) |
| REQ-UI-001 | - | Must | Implemented |
| REQ-UI-002 | - | Must | Implemented |

---

## 13. Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-02-01 | Requirements Engineer | Initial specification derived from gap analysis |

---

## Appendix A: Verification Checklist

For each requirement, verify:

- [ ] Requirement ID is unique
- [ ] Priority is assigned (Must/Should/Could)
- [ ] Source is traceable (user need or constraint)
- [ ] Acceptance criteria are measurable
- [ ] Verification method is defined
- [ ] Dependencies are identified
- [ ] No ambiguous language (avoid "should be fast", "user-friendly")
