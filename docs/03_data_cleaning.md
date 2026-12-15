# Coffee Shop Sales Analysis

## 03. Data Cleaning – Làm sạch dữ liệu bằng Python

### 1. Mục tiêu và phạm vi

Chuẩn hóa dữ liệu để thực hiện tám câu hỏi kinh doanh trong `01_business_understanding.md`, đồng thời kiểm chứng các phát hiện trong `02_data_collection.md`. Sử dụng Python, Pandas, NumPy và Openpyxl để đọc workbook, kiểm tra, chuẩn hóa và xuất CSV. Không thay đổi workbook gốc. Không bổ sung dữ liệu giả, không xóa outlier chưa có bằng chứng sai, không tính toán KPI phân tích ở bước này ngoài đối chiếu kiểm soát.

- Input: `data/raw/Coffee Shop Sales.xlsx`, sheet `Transactions`.
- Script: `scripts/data_cleaning.py`.
- Output: `data/processed/cleaned_sales.csv`, `data/processed/cleaning_report.json`.
- Phạm vi: 01/01/2023–30/06/2023; 149.116 bản ghi; 11 cột.
- Đã chạy script trên workbook người dùng cung cấp và kiểm tra lại CSV xuất ra. Không khẳng định người học đã tự thực hành.

### 2. Quy trình xử lý

1. Đọc file, kiểm tra schema và kiểu dữ liệu.
2. Kiểm tra null, chuỗi rỗng và một số chuỗi đại diện thiếu (NA, N/A, NULL, None, NaN).
3. Kiểm tra trùng dòng và khóa transaction_id; nếu có thì dừng để điều tra.
4. Chuẩn hóa ID và số lượng thành số nguyên dương, đơn giá thành số dương; xác thực ngày và giờ. Ngày/giờ xuất dạng ISO `YYYY-MM-DD`, `HH:MM:SS`.
5. Dùng `str.strip()` cho bốn cột văn bản (store_location, product_category, product_type, product_detail).
6. Kiểm tra quan hệ mã cửa hàng/tên cửa hàng và mã sản phẩm/thuộc tính sản phẩm.
7. Khảo sát biên giá/số lượng, mức giá theo sản phẩm và khoảng trống ID; ghi nhận, không tự sửa.
8. Đối chiếu dữ liệu trước/sau: số dòng, số cột, ID, tổng số lượng, tổng doanh thu; xuất CSV và đọc lại để kiểm tra toàn bộ bảng.

### 3. Kết quả kiểm tra và nhật ký xử lý

| Nội dung | Kết quả | Quyết định |
|---|---|---|
| Schema | 11 cột đúng tên/thứ tự | Giữ nguyên |
| Null / chuỗi rỗng / mã thiếu được kiểm tra | Không phát hiện | Không điền dữ liệu |
| Trùng toàn bộ bản ghi | 0 | Không xóa |
| Transaction ID trùng | 0 | Giữ nguyên |
| Transaction ID khuyết | 340 mã trong khoảng 1–149456 | Ghi nhận, không tự sinh ID hoặc suy ra mất giao dịch |
| Số lượng không dương / không nguyên | 0 | Giữ nguyên |
| Đơn giá không dương / không hữu hạn | 0 | Giữ nguyên |
| Phạm vi số lượng | 1–8 | Giữ nguyên |
| Phạm vi đơn giá | 0,80–45,00 | Giữ nguyên |
| Giá cao nhất | 45,00, product_id 8, Civet Cat | Chưa có bằng chứng sai, giữ nguyên |
| Mã sản phẩm có nhiều mức giá | 15 | Ghi nhận để xác minh nếu cần; giá không phải thuộc tính bất biến |
| Mâu thuẫn store_id / store_location | 0 | Giữ nguyên |
| Mâu thuẫn product_id / category, type, detail | 0 | Giữ nguyên |
| Khoảng trắng đầu/cuối | 1.952 dòng, cột product_detail | Trim; tên Scottish Cream Scone có khoảng trắng cuối theo khảo sát bước 02 |

Các cột văn bản khác không thay đổi. Không xóa hay thêm dòng. Không áp dụng quy tắc IQR để loại bỏ giao dịch; các giá trị bất thường chưa được xác minh là lỗi nghiệp vụ. Việc giá/số lượng dương là quy tắc chấp nhận cho tập dữ liệu này, không phải quy tắc chung cho mọi hệ thống bán hàng.

### 4. Kiểm chứng trước và sau xử lý

| Chỉ số kiểm soát | Trước | Sau |
|---|---:|---:|
| Số dòng | 149116 | 149116 |
| Số cột | 11 | 11 |
| Số mã giao dịch khác nhau | 149116 | 149116 |
| Tổng số lượng bán | 214470 | 214470 |
| Tổng doanh thu theo qty × price | 698812.33 | 698812.33 |
| Dòng có khoảng trắng đầu/cuối trong các cột text | 1952 | 0 |
| Dòng xóa | — | 0 |
| Dòng thêm | — | 0 |

Đơn giá được xác nhận có tối đa hai chữ số thập phân; phép đối chiếu doanh thu dùng số nguyên theo đơn vị 1/100 (69881233) để tránh chênh lệch biểu diễn số thực. Đơn vị tiền tệ chưa xác nhận nên không gắn ký hiệu tiền tệ. Đây là tổng kiểm soát, không phải kết luận kinh doanh.

Script cũng kiểm tra giữ nguyên mã và thứ tự giao dịch, giá, số lượng, mã cửa hàng/sản phẩm. CSV được đọc lại và so sánh tất cả cột với bảng sau làm sạch (không yêu cầu cùng dtype khi đọc CSV). Kết quả: PASS.

### 5. Cách tái hiện

Từ thư mục gốc project:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install pandas openpyxl numpy
python scripts/data_cleaning.py
```

Hoặc chỉ định đường dẫn:

```powershell
python scripts/data_cleaning.py --input "data/raw/Coffee Shop Sales.xlsx" --output "data/processed/cleaned_sales.csv"
```

Script kiểm tra nghiêm ngặt schema hiện tại; nếu file khác có null, mã trùng, ngày/giờ không đúng định dạng, giá không dương hoặc mapping xung đột, cần điều tra và điều chỉnh quy tắc có căn cứ thay vì tắt kiểm tra. CSV không lưu kiểu dữ liệu: PostgreSQL cần khai báo DATE, TIME, INTEGER và NUMERIC phù hợp ở bước 04.

### 6. Lessons Learned – Tự thực hành

- `read_excel`, `shape`, `info`, `isna`, `duplicated`, `to_numeric`, `to_datetime`, `str.strip`, `groupby`, `nunique`, `to_csv`.
- Phân biệt dữ liệu thiếu, dữ liệu không hợp lệ, trùng khóa và giá trị bất thường nhưng có thể hợp lệ.
- Không dùng `dropna`, `drop_duplicates` hoặc `fillna(0)` một cách máy móc.
- Với mỗi thay đổi, ghi lại số bản ghi ảnh hưởng, lý do nghiệp vụ và cách đối chiếu.
- Tự thử các thao tác trên 5–10 dòng, tính tay rồi đối chiếu với script. Tài liệu tra cứu: https://pandas.pydata.org/docs/.
- Các khó khăn và bài học cá nhân cần bổ sung sau khi người học tự chạy lại.

### 7. Giới hạn còn tồn tại

Không thể xác minh độ chính xác đối với POS/hóa đơn thực tế, nguyên nhân khoảng trống ID, nguyên nhân thay đổi giá hay đơn vị tiền tệ chỉ từ workbook. Không kết luận về giỏ hàng, khách hàng, lợi nhuận hoặc hiệu suất nhân viên. Các tiêu chí kiểm tra phù hợp với schema và định dạng của file hiện tại, không phải công cụ làm sạch tổng quát.

**Trạng thái:** Pipeline chạy thành công trên workbook được cung cấp; CSV đã qua kiểm chứng đọc lại. **Bước tiếp theo:** Data Storage – PostgreSQL, nhập CSV đã làm sạch và đối chiếu số dòng/tổng kiểm soát.
