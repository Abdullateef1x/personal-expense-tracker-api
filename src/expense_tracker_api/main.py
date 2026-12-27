from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Expense tracker Api running!"}

@app.get("/health")
def health():
    return {"status": "ok"}
