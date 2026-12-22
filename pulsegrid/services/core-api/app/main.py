from fastapi import FastAPI


app = FastAPI(title='PulseGrid', description="Your one-stop solution to stay updated in a fast-pacing world—giving you a clear picture of what's happening, every 8 hours", version="1.00")





@app.get('/health-check')
def start():
    return {"message": "The server is running strong: Core API"}

def main():
    print("Hello from core-api!")


if __name__ == "__main__":
    main()
