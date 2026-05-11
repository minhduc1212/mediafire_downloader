# Mediafire Downloader

A Playwright-based script to download files from Mediafire with concurrency control.

## Setup

1.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Install Playwright browser:**
    ```bash
    python -m playwright install chromium
    ```

## Usage

1.  Open `main.py`.
2.  Add your Mediafire links to the `MEDIAFIRE_URLS` list.
3.  Run the script:
    ```bash
    python main.py
    ```

## Features
- **Concurrency Control:** Limits the number of simultaneous downloads using a semaphore.
- **Auto-filename Detection:** Attempts to get the filename from the page or the download event.
- **Headless Mode:** Runs in the background by default (can be disabled in `main.py`).
- **User-Agent Spoofing:** Helps bypass simple bot detection.
