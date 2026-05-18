# Workflow for the testing the codes
[ START OF TEST ]
       │
       ▼
1. session fixture starts ───► Drops tables & Creates fresh empty tables
       │
       ▼
2. client fixture starts  ───► Overrides FastAPI's production database with test session
       │
       ▼
3. Test runs              ───► Executes client.post("/users/") etc. (Interacts with fresh DB)
       │
       ▼
4. client fixture ends    ───► TestClient finishes up
       │
       ▼
5. session fixture ends   ───► Closes the database session connection safely
       │
       ▼
[ END OF TEST ]
