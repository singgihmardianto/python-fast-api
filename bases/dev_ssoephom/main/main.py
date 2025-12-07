from fastapi import FastAPI
from contextlib import asynccontextmanager
from dev_ssoephom.main.migration import main as migration
from dev_ssoephom.main.config import ConnectionManager
from dev_ssoephom.coa import route as coaRoute
import uvicorn
import sys
from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def main_lifespan(app: FastAPI):
    # Load all global variables here
    # 1. Db session
    SessionLocal = ConnectionManager.getDBSession()
    db = SessionLocal()

    # Yield as global config, later we can access with request.state.some_var
    yield {
        "config": {
            "db": db,
        },
    }

    # Destroy variables
    db.close()


app = FastAPI(lifespan=main_lifespan)

app.include_router(contactRoute.router)
app.include_router(contactRoute.customerRouter)
app.include_router(contactRoute.supplierRouter)
app.include_router(coaRoute.router)
app.include_router(itemRoute.router)
app.include_router(tagRoute.router)
app.include_router(purchaseRoute.routerPurchase)
app.include_router(purchaseRoute.routerPurchaseDetail)  # added 01.05.2025
app.include_router(purchaseRoute.routerReceiveReport)  # added 03.05.2025
app.include_router(purchaseRoute.sjreturrouter)  # added 07.05.2025
app.include_router(purchaseRoute.dmRouter)
app.include_router(purchaseRoute.payablesummaryrouter)  # added 14.05.2025

app.include_router(saleRoute.router)
app.include_router(saleRoute.cmRouter)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "migration":
    migration.run(sys.argv[2:])
elif __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
