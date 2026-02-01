from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import vehicle, sensor, navigation, lane, video, advanced_detection
from app.utils.config import config

app = FastAPI(
    title="Hệ thống Lái Xe Tự Động",
    description="Backend API cho hệ thống lái xe tự động",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(vehicle.router)
app.include_router(sensor.router)
app.include_router(navigation.router)
app.include_router(lane.router)
app.include_router(video.router)
app.include_router(advanced_detection.router)

@app.get("/")
async def root():
    return {
        "message": "Hệ thống Lái Xe Tự Động API",
        "version": "1.0.0",
        "endpoints": {
            "vehicle": "/vehicle",
            "sensor": "/sensor",
            "navigation": "/navigation",
            "lane": "/lane",
            "video": "/video",
            "advanced": "/advanced",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=config.HOST, port=config.PORT)
