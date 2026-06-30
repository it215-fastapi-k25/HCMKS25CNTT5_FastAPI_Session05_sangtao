from fastapi import FastAPI ,HTTPException 
from typing import Optional 

app = FastAPI(title="Quan ly san pham - Ngung kinh doanh")

products = [
    {"id": 1, "code": "SP001", "name": "Keyboard", "price": 500000, "is_active": True},
    {"id": 2, "code": "SP002", "name": "Mouse", "price": 300000, "is_active": True},
    {"id": 3, "code": "SP003", "name": "Monitor", "price": 2500000, "is_active": False}
] 

def find_product(product_id: int) -> Optional[dict]: 
    """
    Ham tien ich: tim san pham trong list theo id.
    Tra ve dict san pham neu tim thay, nguoc lai tra ve None.
    """ 
    
    for product in products: 
        if product["id"] == product_id: 
            return product 
        
    return None 

@app.get("/products")
def get_products(): 
    return {"data": products} 


@app.delete("/products/{product_id}") 
def deactivate_product(product_id: int):  
    """
    Ngung kinh doanh san pham (soft delete).
    Khong xoa san pham khoi list, chi doi is_active = False.
 
    Cac truong hop xu ly:
    - product_id khong ton tai -> 404 Not Found
    - san pham da inactive truoc do -> 400 Bad Request
    - san pham dang active -> cap nhat is_active = False, tra ve 200 OK
    """

    product = find_product(product_id) 
    
    if product is None : 
        raise HTTPException (
            status_code=404 , 
            detail="Product not found"
        )
    
    if product["is_active"] is False: 
        raise HTTPException(
            status_code=400, 
            detail="Product already inactive"
        )
        
    product["is_active"] = False 
    
    return {
        "message": "Ngung kinh doanh san pham thanh cong",
        "data": product,
    }