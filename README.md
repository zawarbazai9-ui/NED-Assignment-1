# Mini Task/Ticket Tracker (Class 5 Starter Repo)

Starter repository for Module 1 Class 5 (TA-led Integration Sprint).

## Setup

### Option A: Standard Python `venv` + `pip`
```bash
python -m venv .venv
source .venv/bin/activate   # Windows Git Bash: source .venv/Scripts/activate
pip install -r requirements.txt
cp .env.example .env
```

### Option B: `uv`
```bash
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt
cp .env.example .env
```

## Run the App
Start the FastAPI backend (Terminal 1):
```bash
uvicorn app.main:app --reload
```
Open Swagger API docs at `http://127.0.0.1:8000/docs`.

Start the Streamlit UI (Terminal 2):
```bash
streamlit run ui/streamlit_app.py
```

## Run Tests
```bash
pytest -v
```
Current test suite: **5 passed**.

## Student TODO Checklist
1. Implement `update_ticket()` in `app/db.py` using parameterized SQL (`?` placeholders).
2. Implement `PATCH /tickets/{ticket_id}` in `app/main.py` (return HTTP `404` when the ticket ID does not exist).
3. Add status update controls in `ui/streamlit_app.py` so users can update a ticket from Streamlit.
4. Remove the `@pytest.mark.skip(...)` decorators in `tests/test_tickets.py` and make all 5 tests pass.
5. Keep `.env`, `.venv/`, and `*.db` out of Git, and update this `README.md` with any stretch features you added.

## Implemented Changes
- Added parameterized `update_ticket()` database logic for updating ticket records.
- Added `PATCH /tickets/{ticket_id}` with a `404` response for missing ticket IDs.
- Added Streamlit controls for updating ticket status.
- Enabled all ticket tests and removed test skip decorators.
- Configured Git to exclude `.env`, `.venv/`, and `*.db` files.

## Stretch Features
- Delete tickets with `DELETE /tickets/{ticket_id}`. The API returns HTTP `204` when a ticket is deleted and HTTP `404` when it does not exist.
- Delete tickets directly from the Streamlit interface.
- Filter `GET /tickets` and the Streamlit ticket list by status and priority, individually or together.
- Update ticket status and priority through `PATCH /tickets/{ticket_id}`.
- Display ticket creation timestamps in a readable local date and time format.













