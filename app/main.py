from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.database import connect_to_mongo, close_mongo_connection
from app.routes import submission_router, result_router, prediction_router
from app.utils.indexes import create_indexes


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle events for the application"""
    # Startup
    await connect_to_mongo()
    await create_indexes()
    yield
    # Shutdown
    await close_mongo_connection()


app = FastAPI(
    title="Online Exam Platform API",
    description="""
    Scalable backend platform for conducting high-stakes online exams.
    
    ## Features
    
    * **Problem 1**: Efficiently store user submissions with optimized MongoDB schema
    * **Problem 2**: Compute and publish final test results (ranks & percentiles) at scale
    * **Problem 3**: Predict results for future mock test takers based on real exam distributions
    
    ## Key Design Decisions
    
    ### Database Schema
    - **Submissions Collection**: Stores individual answer submissions with indexes on (user_id, test_id, question_id)
    - **Results Collection**: Pre-computed results with ranks and percentiles, indexed on (test_id, rank)
    - **Questions Collection**: Question metadata with subject tags
    - **Tests Collection**: Test configuration and metadata
    
    ### Performance Optimizations
    - Compound indexes for common query patterns
    - Pre-computation of results after exam ends
    - Efficient percentile calculation using sorted distributions
    - Pagination for leaderboard queries
    
    ### Scalability
    - Async/await for non-blocking I/O
    - Batch processing for result computation
    - MongoDB aggregation pipelines for efficient queries
    """,
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(submission_router)
app.include_router(result_router)
app.include_router(prediction_router)


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Online Exam Platform API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

