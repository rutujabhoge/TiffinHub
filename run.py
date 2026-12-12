import sys
import os
if hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

from app import create_app

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"[STARTING] TiffinHub server is running at: http://127.0.0.1:{port}")
    print(f"[ONLINE] TiffinBot AI Assistant is ready on all pages!")
    app.run(host="127.0.0.1", port=port, debug=True)
