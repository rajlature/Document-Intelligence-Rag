import os

# Fake key: tests must never use your real key or spend Gemini quota.
os.environ["GEMINI_API_KEY"] = "test-key-not-real"