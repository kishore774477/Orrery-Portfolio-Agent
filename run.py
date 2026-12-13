import os
import webbrowser
import uvicorn

PORT = int(os.environ.get("ORRERY_PORT", 8390))

if __name__ == "__main__":
    url = f"http://127.0.0.1:{PORT}/web/index.html"
    print(f"Orrery running at {url}")
    if not os.environ.get("QWEN_API_KEY"):
        print("QWEN_API_KEY not set -- answers will be the extractive fallback, not synthesized prose.")
    try:
        webbrowser.open(url)
    except Exception:
        pass
    uvicorn.run("orrery.server:app", host="127.0.0.1", port=PORT, reload=False)
