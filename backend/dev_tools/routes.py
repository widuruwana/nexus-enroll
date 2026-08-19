"""
backend/list_routes.py

Prints every route actually registered in the app, exactly as FastAPI
sees it. Run this to check whether a specific endpoint genuinely exists
in your current checkout, instead of guessing based on what any search
tool returned.

Run with:
    cd backend
    python list_routes.py
"""

from main import app

routes = []
for route in app.routes:
    if hasattr(route, "methods"):
        for method in sorted(route.methods):
            if method != "HEAD":
                routes.append((method, route.path))

routes.sort(key=lambda r: r[1])

for method, path in routes:
    print(f"{method:8} {path}")

print(f"\nTotal routes: {len(routes)}")