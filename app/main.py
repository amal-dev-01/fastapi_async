from fastapi import FastAPI, Depends, HTTPException
from app.database import init_db, get_db, AsyncSession
from app.schemas import ItemCreate
from app.models import Item

app = FastAPI(title="Async FastAPI App")

@app.on_event("startup")
async def on_startup():
    await init_db()


from sqlalchemy.future import select

@app.post("/items/")
async def create_item(item: ItemCreate, db: AsyncSession = Depends(get_db)):
    new_item = Item(**item.dict(), owner_id=1)
    db.add(new_item)
    await db.commit()
    await db.refresh(new_item)
    return new_item

@app.get("/items/")
async def get_items(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Item))
    return result.scalars().all()

@app.get("/items/{item_id}")
async def get_item(item_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Item).where(Item.id == item_id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(404, "Item not found")
    return item

@app.delete("/items/{item_id}")
async def delete_item(item_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Item).where(Item.id == item_id))
    db_item = result.scalar_one_or_none()

    if not db_item:
        raise HTTPException(404, "Item not found")

    await db.delete(db_item)
    await db.commit()

    return {"message": "Item deleted"}
