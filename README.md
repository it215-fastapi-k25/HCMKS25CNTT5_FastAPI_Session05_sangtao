# Báo cáo: Tính năng "Ngừng kinh doanh sản phẩm"

## 1. Mục tiêu

Thiết kế và xây dựng API `DELETE /products/{product_id}` trong FastAPI để **ngừng kinh doanh sản phẩm** bằng cách đổi trạng thái (`is_active = False`) thay vì xóa dữ liệu khỏi list, nhằm giữ lại lịch sử sản phẩm.

## 2. Phân tích yêu cầu

| Yêu cầu | Cách xử lý |
|---|---|
| Không xóa cứng dữ liệu | Chỉ cập nhật trường `is_active` |
| Dữ liệu lưu bằng list | Dùng list `products` trong bộ nhớ (in-memory) |
| Response rõ ràng, dễ hiểu | Trả về message + dữ liệu sản phẩm sau khi cập nhật |
| Không crash với dữ liệu sai | Dùng `HTTPException` để bắt lỗi, không để server bị crash |

## 3. Luồng xử lý (Data Flow)

```
Client                          FastAPI Server
  |                                   |
  | DELETE /products/{product_id}    |
  |---------------------------------->|
  |                                   |
  |                  1. Nhận product_id từ path parameter
  |                                   |
  |                  2. Duyệt qua list `products`,
  |                     tìm sản phẩm có id == product_id
  |                                   |
  |                  3. Rẽ nhánh xử lý:
  |                     +----------------------------------+
  |                     | Không tìm thấy sản phẩm           |
  |                     |  -> raise HTTPException 404       |
  |                     |     "Product not found"           |
  |                     +----------------------------------+
  |                     | Tìm thấy nhưng is_active == False |
  |                     |  -> raise HTTPException 400       |
  |                     |     "Product already inactive"    |
  |                     +----------------------------------+
  |                     | Tìm thấy và is_active == True      |
  |                     |  -> cập nhật is_active = False      |
  |                     |  -> trả về 200 OK + thông tin SP    |
  |                     +----------------------------------+
  |                                   |
  |<----------------------------------|
  |     JSON response (message, data)|
```

### Diễn giải từng bước

1. **Client gửi request**: `DELETE /products/5` (ví dụ).
2. **FastAPI nhận `product_id`** qua path parameter, tự động convert sang `int` (nếu không phải số, FastAPI tự trả lỗi 422 Validation Error — không cần code thêm).
3. **Tìm kiếm trong list**: dùng vòng lặp (hoặc generator) để tìm sản phẩm có `id` trùng khớp.
4. **Xử lý 3 trường hợp**:
   - Không tồn tại `product_id` → trả lỗi `404 Not Found`.
   - Tồn tại nhưng đã `is_active = False` từ trước → trả lỗi `400 Bad Request` (tránh xử lý trùng, rõ ràng cho người dùng biết sản phẩm đã ngừng kinh doanh).
   - Tồn tại và đang `is_active = True` → cập nhật thành `False`, trả về `200 OK` cùng dữ liệu sản phẩm mới.
5. **Trả response**: luôn là JSON có cấu trúc rõ ràng (`message`, `data`), giúp client dễ xử lý.

## 4. Bảng các trường hợp xử lý

| Trường hợp | HTTP Status | Kết quả |
|---|---|---|
| Sản phẩm tồn tại và đang active | 200 OK | Ngừng kinh doanh thành công, trả về sản phẩm với `is_active: false` |
| `product_id` không tồn tại | 404 Not Found | `"Product not found"` |
| Sản phẩm đã inactive từ trước | 400 Bad Request | `"Product already inactive"` |

## 5. Thiết kế Response mẫu

**Thành công:**
```json
{
  "message": "Ngừng kinh doanh sản phẩm thành công",
  "data": {
    "id": 1,
    "code": "SP001",
    "name": "Keyboard",
    "price": 500000,
    "is_active": false
  }
}
```

**Không tìm thấy (404):**
```json
{
  "detail": "Product not found"
}
```

**Đã inactive (400):**
```json
{
  "detail": "Product already inactive"
}
```

## 6. Kết luận

Thiết kế trên đảm bảo:
- Không mất dữ liệu lịch sử sản phẩm (soft delete thay vì hard delete).
- Xử lý đầy đủ các trường hợp biên (not found, đã inactive).
- Không bị crash với dữ liệu sai vì mọi lỗi đều được bắt bằng `HTTPException`.
