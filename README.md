# ASM L'Aquila Waste Collection Bridge

This project provides a **FastAPI bridge** to fetch waste collection data from ASM L'Aquila.

## Features

- Fetch ASM L'Aquila events
- Async + cached using `aiocache` (8 hour TTL)
- Endpoints for today, tomorrow, or any date
- Debug endpoint for raw events

## Installation

```bash
git clone https://github.com/yourusername/asm-laquila-bridge.git
cd asm-laquila-bridge
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows
pip install -r requirements.txt 
```

## run
```
uvicorn asm_bridge:app --reload
```

Visit http://localhost:8000/docs for interactive API docs.