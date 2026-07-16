# 📋 ApexLab Deferred Tasks (TODO)

This file contains tasks and improvements that have been deferred for a future iteration. They can be picked up and implemented by an AI agent or developer later.

## 1. 🔄 Loading States for Dropdowns
* **Context:** In `new_analysis.html`, selecting a Year, Meeting, or Session triggers an asynchronous `fetch()` to the OpenF1 API. Depending on network latency, this can take a few moments.
* **Problem:** Currently, the child dropdowns simply switch from disabled to enabled when the data arrives, providing no visual feedback to the user that a network request is happening.
* **Task:** Modify the `fetch` handlers in `new_analysis.html`. Before initiating the `await fetch()`, set the target dropdown's text to `Loading...` (e.g., `-- Loading Meetings... --`). Once the fetch resolves, populate the options normally. If it fails, display an error option or revert.

## 2. 💾 Implement API Caching (Django cache)
* **Context:** The OpenF1 API endpoints (meetings, sessions, drivers) are hit every time a user creates a new analysis or visits the homepage (due to the new acronym hydration).
* **Problem:** This leads to slow page loads, subjects the application to rate-limiting, and makes the app completely dependent on OpenF1 uptime.
* **Task:** Implement Django's built-in low-level caching (`django.core.cache`) in `f1_analytics/openf1_client.py`.
    * Wrap `get_meetings`, `get_sessions`, and `get_driver_info` to first check the cache (e.g., `cache.get(f"meetings_{year}")`).
    * If a cache miss occurs, perform the request and save it (`cache.set(cache_key, data, timeout=3600)`).
    * A 1-hour timeout is generally safe for historical F1 data.

## 3. ⚠️ Handle Missing Telemetry Data
* **Context:** The OpenF1 `/car_data` API returns arrays of speed, throttle, and brake telemetry.
* **Problem:** Occasionally, a driver's telemetry might be missing from the API for a specific lap, resulting in empty arrays or missing keys in the JSON response. If this happens, Plotly will fail to render the comparison charts, breaking the detail page.
* **Task:** Update the JavaScript in `analysis_detail.html` where telemetry data is plotted. Add safety checks to ensure `driver1Data.speed`, `driver1Data.throttle`, etc., exist and are not empty before passing them to Plotly. If they are empty, display a clean fallback message to the user (e.g., "Telemetry data unavailable for this lap") instead of a broken chart.
