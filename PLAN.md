# Development Plan: ApexLab (F1 Telemetry & Annotation Portal)

## 📌 Project Overview & Rules for AI Agent

**Context:** A web application for analyzing, replaying, and annotating Formula 1 telemetry using the free OpenF1 API.
**Tech Stack:** Python, Django (Backend), Django Ninja (API Layer), Plotly.js (Charting), Vanilla JavaScript (Interactions), Tailwind CSS (Styling - strictly Dark Mode).

### 🚨 CRITICAL ANTI-HALLUCINATION RULES FOR AI AGENT:
1. **NO TRACK MAPS:** Do not generate an interactive track map or use HTML5 Canvas for circuit drawing.
2. **NO DOWNSAMPLING:** Do not downsample or thin out the OpenF1 telemetry data. Send the full data to the frontend. If it lags, it will be addressed later.
3. **NO API CACHING:** Do not implement local database caching for OpenF1 API requests.
4. **NO ANNOTATION TAGS:** Annotations must be plain text associated with a timestamp. Do not create categorical tags (e.g., "Braking Zone").
5. **NO CLICKABLE CHARTS FOR CREATION:** Plotly charts manage hover events only. Do NOT make charts clickable to create annotations. Use a dedicated "Add Note" button.
6. **NO DASHBOARD CUSTOMIZATION:** No light/dark mode toggles or unit conversions. Hardcode dark mode and metric units.
7. **PUBLIC VISIBILITY:** Any user (logged in or not) can view analyses and annotations.
8. **WORKFLOW:** **Stop at the end of every step.** Wait for the user to test and confirm success before writing code for the next step.

---

## 🏗️ Phase 1: Dev Container & Project Initialization
**Goal:** Establish a reproducible Docker-based development environment.
* **Step 1.1:** Create a `.devcontainer` folder with `devcontainer.json` and a `Dockerfile` optimized for Python/Django.
* **Step 1.2:** Define `requirements.txt` containing: `django`, `django-ninja`, `requests`, `python-dotenv`.
* **Step 1.3:** Initialize the Django project and a core app (e.g., `f1_analytics`).
* **Step 1.4:** Verify the container runs and the default Django welcome page is accessible on `localhost:8000`.

## 🗄️ Phase 2: Database Models & Django Admin
**Goal:** Setup the simplified schema without touching the OpenF1 API yet.
* **Step 2.1:** Define `SavedAnalysis` model (Fields: `creator` [FK to User], `title`, `session_key`, `driver_1`, `driver_2`, `lap_number`, `created_at`).
* **Step 2.2:** Define `TelemetryAnnotation` model (Fields: `analysis` [FK to SavedAnalysis], `timestamp` [Float], `note_text` [Text], `created_by` [FK to User]).
* **Step 2.3:** Define `GeneralComment` model (Fields: `analysis`, `user`, `text`, `created_at`).
* **Step 2.4:** Register models in `admin.py`, create migrations, and apply them. Create a superuser.

## 📡 Phase 3: OpenF1 API Integration Service
**Goal:** Create a Python utility module to cleanly fetch data from OpenF1.
* **Step 3.1:** Create `openf1_client.py`.
* **Step 3.2:** Write functions to fetch: Years, Meetings (races in a year), Sessions (FP1, Qualy, Race in a meeting), Drivers (in a session).
* **Step 3.3:** Write `fetch_telemetry(session_key, driver_number, lap_number)` which:
    1. Fetches lap info from `/laps` (sector durations, intermediate speeds, `date_start`, `lap_duration`, segment flags).
    2. Uses `date_start` and `lap_duration` to compute a time window, then fetches `/car_data` with `date>=` / `date<=` filters (URL built manually to avoid `requests` encoding `>=`/`<=` in param keys).
    3. Returns a dict with `lap` (lap-level info) and parallel arrays: `date`, `speed`, `rpm`, `throttle`, `brake`, `gear`, `drs`.
    * **Note:** The OpenF1 API has no `/telemetry` endpoint — data comes from `/laps` + `/car_data`.
* **Step 3.4:** Write unit tests or a simple management command to verify API responses.

## 🎛️ Phase 4: Frontend UI & Session Selector
**Goal:** Build the UI skeleton and the dropdown selection logic.
* **Step 4.1:** Setup Django templates with a base layout containing a CDN link to Tailwind CSS (configured for dark mode) and Plotly.js.
* **Step 4.2:** Create the "New Analysis" page. Implement cascading dropdowns (Year -> Race -> Session -> Driver 1 -> Driver 2 -> Lap).
* **Step 4.3:** Use Vanilla JS and Django Ninja endpoints to populate the dropdowns asynchronously (e.g., selecting a Year queries the API to populate Races).

## 📈 Phase 5: Telemetry Dashboard & Plotly Rendering
**Goal:** Render the multi-line F1 telemetry data.
* **Step 5.1:** Upon submitting the selection form, fetch the raw telemetry arrays for both drivers from the Django backend.
* **Step 5.2:** Initialize Plotly on the frontend with 3 stacked subplots sharing the same X-axis (elapsed lap time in seconds).
    * Top: Speed (km/h)
    * Middle: Throttle (%)
    * Bottom: Brake (%)
    * X-axis: Each driver's timestamps are converted to elapsed seconds from their first data point, so both traces start at 0s.
    * Y-axis labels: Explicit title objects with font color and standoff for visibility on dark backgrounds.
    * Hover: Custom `hovertemplate` showing values with units (km/h, %).
* **Step 5.3:** Ensure hovermode is set to `x unified` so hovering over one chart shows data for all subplots at that timestamp.
* **Step 5.4:** Chart config: legend hidden (`showlegend: false`), Plotly modebar hidden (`displayModeBar: false`), container overflow managed, plot background darker than paper background for contrast, reduced top margin.

## ⏯️ Phase 6: Replay System & Timeline Synchronization
**Goal:** Add playback controls that sweep across the Plotly charts.
* **Step 6.1:** Build HTML media controls below the charts: Play, Pause, and an HTML `<input type="range">` slider.
* **Step 6.2:** Write JS logic: Clicking Play starts an interval that increments the current timestamp.
* **Step 6.3:** Use `Plotly.relayout` to draw and update a vertical line shape (the replay indicator) sweeping across the X-axis based on the current timestamp. Sync the range slider with this timestamp.

## ✍️ Phase 7: The Annotation Engine (Creation)
**Goal:** Allow users to write annotations linked to timestamps.
* **Step 7.1:** Add a "Add Note at Current Position" button in the UI (grabs the timestamp from the replay slider/vertical line).
* **Step 7.2:** Clicking the button opens a modal with a plain text area.
* **Step 7.3:** Create a Django Ninja POST endpoint `/api/annotations` to save the text and timestamp.
* **Step 7.4:** On save success, dynamically add a vertical dashed line marker to the Plotly chart at that timestamp.

## 🔐 Phase 8: Authentication & Ownership (Editing/Deleting)
**Goal:** Restrict creation/editing to logged-in users and creators.
* **Step 8.1:** Implement basic Django Auth (Login/Register/Logout views).
* **Step 8.2:** Protect the creation API endpoints using Django Ninja's built-in authentication.
* **Step 8.3:** Create the "Timeline Feed" UI below the charts, listing all annotations chronologically.
* **Step 8.4:** In the Timeline Feed, if `currentUser == annotation.created_by`, render "Edit" and "Delete" buttons.
* **Step 8.5:** Create Django Ninja PUT/DELETE endpoints. Enforce ownership validation before committing changes.

## 🌍 Phase 9: Public Sharing & Comments
**Goal:** Make analyses shareable and open to discussion.
* **Step 9.1:** Create a public view `/analysis/<id>/` that loads a `SavedAnalysis` configuration, renders the charts, and fetches all associated annotations. (No login required to view).
* **Step 9.2:** Implement the `GeneralComment` section below the analysis feed, allowing logged-in users to discuss the lap globally.
