"""Run the OmniWash FastAPI dashboard with python -m omniwash.web."""

import uvicorn


def main() -> None:
    uvicorn.run("omniwash.web.server:app", host="127.0.0.1", port=8000, reload=True)


if __name__ == "__main__":
    main()
