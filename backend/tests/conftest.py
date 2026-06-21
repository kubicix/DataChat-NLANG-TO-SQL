import os

# Force the offline stub LLM for the whole test session, before any src import
# instantiates the Settings singleton.
os.environ.setdefault("LLM_PROVIDER", "stub")
