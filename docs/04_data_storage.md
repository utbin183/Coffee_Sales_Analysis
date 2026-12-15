# 04. Data Storage – Python + PostgreSQL

## 1. Mục tiêu

Lưu trữ dữ liệu đã làm sạch vào PostgreSQL để hỗ trợ truy vấn SQL và Power BI. Giữ nguyên dữ liệu gốc và bảo toàn số lượng, giá bán và doanh thu lịch sử. Không lưu mật khẩu trong mã nguồn.

## 2. Input và output

- Input: `data/processed/cleaned_sales.csv`, `data/processed/cleaning_report.json`.
- Script: `scripts/data_storage.py`.
- DDL: `sql/schema.sql`.
- Database mặc định: `coffee_sales_db`; schema: `coffee_sales`.
- Output sau khi import thành công: `data/processed/storage_report.json`.

## 3. Thiết kế

| Bảng | Khóa chính | Thuộc tính | Số dòng dự kiến |
| --- | --- | --- | ---: |
| stores | store_id | store_location | 3 |
| products | product_id | product_category, product_type, product_detail | 80 |
| transactions | transaction_id | transaction_date, transaction_time, transaction_qty, store_id (FK), product_id (FK), unit_price | 149116 |

Quan hệ: stores 1:N transactions; products 1:N transactions. Phân tách theo phụ thuộc hàm đã khảo sát trong dataset. Giữ giá bán trong transactions vì 15 mã sản phẩm có nhiều mức giá. Dùng NUMERIC(12,2) thay cho FLOAT để lưu giá chính xác. Không tự bổ sung các ID bị khuyết. Mô hình này phù hợp với snapshot dữ liệu hiện tại; nếu thuộc tính sản phẩm/chi nhánh thay đổi theo thời gian trong nguồn mới, cần thiết kế lưu lịch sử phù hợp.

View `coffee_sales.v_sales` khôi phục 11 cột nguồn qua JOIN, cộng thêm cột revenue = transaction_qty * unit_price.

## 4. Thực thi trên Windows PowerShell

Cần PostgreSQL Server đang chạy, tài khoản có quyền tạo database hoặc database đã tồn tại, quyền tạo schema/bảng trong database đích và Python 3.8 trở lên. Dùng Python trong .venv.

```powershell
python -m pip install "psycopg[binary]"
python scripts/data_storage.py --validate-only
python scripts/data_storage.py
```

Nhập mật khẩu PostgreSQL khi được yêu cầu (không hiển thị). Nếu dùng port khác hoặc user khác, thêm `--port 5433 --user <username>` tương ứng. Mặc định localhost:5432, user postgres. Script tạo database nếu chưa tồn tại; không tự cài PostgreSQL Server.

## 5. Pipeline

1. Đọc CSV, đối chiếu cleaning report PASS và CSV roundtrip PASS.
2. Kiểm tra schema, ID duy nhất, ngày giờ, giá, số lượng và ánh xạ mã.
3. Kết nối PostgreSQL; tạo database nếu cần.
4. Tạo schema, bảng, PK, FK, CHECK, indexes và view.
5. COPY vào staging table tạm thời; tách dữ liệu dimension và transaction.
6. Đối chiếu đầy đủ hai chiều bằng EXCEPT ALL, kiểm tra số dòng, tổng số lượng, doanh thu, chi nhánh và sản phẩm.
7. Commit nếu tất cả đạt; rollback phần tạo bảng/nhập dữ liệu nếu lỗi. Database rỗng mới tạo có thể còn lại nếu quá trình thất bại.
8. Xuất storage_report.json sau commit. Chạy lại nếu dữ liệu giống hệt sẽ không nhân đôi; nếu khác, dừng và không xóa dữ liệu cũ.

## 6. Kiểm chứng

Đã chạy `--validate-only` trên CSV thực tế: PASS. Đã kiểm tra cú pháp Python. Chưa chạy PostgreSQL end-to-end trong môi trường này vì không có PostgreSQL Server/driver; cần chạy trên máy người dùng để xác nhận.

| Chỉ số | CSV đã kiểm chứng | PostgreSQL kỳ vọng |
| --- | ---: | ---: |
| Số giao dịch | 149116 | 149116 |
| Số ID duy nhất | 149116 | 149116 |
| Tổng số lượng | 214470 | 214470 |
| Doanh thu | 698812.33 | 698812.33 |
| Số chi nhánh | 3 | 3 |
| Số sản phẩm | 80 | 80 |
| Ngày đầu | 2023-01-01 | 2023-01-01 |
| Ngày cuối | 2023-06-30 | 2023-06-30 |

Đơn vị tiền tệ chưa xác nhận; doanh thu đối chiếu theo đơn vị dữ liệu nguồn. Chỉ ghi nhận database PASS sau khi script chạy thành công.

## 7. Truy vấn kiểm tra trong pgAdmin (chọn coffee_sales_db)

```sql
SELECT COUNT(*) AS total_transactions,
       SUM(transaction_qty) AS total_quantity,
       SUM(revenue) AS total_revenue
FROM coffee_sales.v_sales;
```

## 8. Lessons Learned

- PK nhận diện bản ghi, FK bảo vệ quan hệ giữa các bảng.
- COPY nhập dữ liệu theo khối nhanh hơn thao tác INSERT từng dòng.
- Transaction commit/rollback giúp tránh lưu dữ liệu dở dang.
- View là truy vấn lưu sẵn, không phải một bản sao vật lý của bảng.
- Không dùng kết quả dự kiến thay cho bằng chứng import thực tế.
- Không đưa mật khẩu hoặc dữ liệu nội bộ lên GitHub.
