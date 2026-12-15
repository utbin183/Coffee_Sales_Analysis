# Coffee Shop Sales Analysis

## 02. Data Collection – Thu thập và khảo sát dữ liệu



## 1. Data Source

| Thuộc tính | Nội dung |
|---|---|
| Tên dataset | Coffee Shop Sales |
| Nguồn cung cấp | Maven Analytics – Data Playground |
| Doanh nghiệp | Maven Roasters, chuỗi cà phê giả định tại New York City, Hoa Kỳ |
| Đường dẫn | https://mavenanalytics.io/data-playground/coffee-shop-sales |
| Tính chất dữ liệu | Dữ liệu mô phỏng doanh nghiệp giả định |
| Phương pháp thu thập/tạo dữ liệu | Không được mô tả cụ thể trên trang nguồn đã kiểm tra |
| Định dạng | Excel (.xlsx) |
| Điều kiện sử dụng | Public Domain, theo trang nguồn; nên ghi công nguồn khi công bố portfolio |

## 2. Data Scope

| Thuộc tính | Kết quả |
|---|---|
| Số sheet | 1 |
| Tên sheet | Transactions |
| Vùng dữ liệu | A1:K149117 (bao gồm tiêu đề) |
| Số bản ghi | 149116 |
| Số cột | 11 |
| Ngày bắt đầu | 2023-01-01 |
| Ngày kết thúc | 2023-06-30 |
| Số ngày có giao dịch | 181 (mỗi chi nhánh đều có dữ liệu cả 181 ngày) |
| Số chi nhánh | 3 |
| Số mã sản phẩm khác nhau | 80 |
| Số danh mục sản phẩm | 9 |
| Số loại sản phẩm | 29 |

| store_id | store_location | Số bản ghi |
|---:|---|---:|
| 3 | Astoria | 50599 |
| 5 | Lower Manhattan | 47782 |
| 8 | Hell's Kitchen | 50735 |
| | Tổng | 149116 |

| product_category | Số bản ghi |
|---|---:|
| Coffee | 58416 |
| Tea | 45449 |
| Bakery | 22796 |
| Drinking Chocolate | 11468 |
| Flavours | 6790 |
| Coffee beans | 1753 |
| Loose Tea | 1210 |
| Branded | 747 |
| Packaged Chocolate | 487 |
| Tổng | 149116 |

Lưu ý: Số bản ghi không đồng nghĩa với số lượng sản phẩm bán. Phạm vi chỉ gồm sáu tháng đầu năm 2023; không suy rộng ra cả năm hoặc hiện tại.

### Cách tái kiểm chứng trong Excel

| Nội dung | Công thức |
|---|---|
| Số bản ghi | `=COUNTA(A2:A149117)` |
| Số cột | `=COLUMNS(A1:K1)` |
| Ngày đầu/cuối | `=MIN(B2:B149117)` / `=MAX(B2:B149117)` |
| Số ngày có dữ liệu | `=ROWS(UNIQUE(B2:B149117))` |
| Số chi nhánh | `=ROWS(UNIQUE(E2:E149117))` |
| Tên chi nhánh | `=UNIQUE(F2:F149117)` |
| Số sản phẩm | `=ROWS(UNIQUE(G2:G149117))` |
| Danh mục | `=UNIQUE(I2:I149117)` |
| Số danh mục | `=ROWS(UNIQUE(I2:I149117))` |
| Số loại sản phẩm | `=ROWS(UNIQUE(J2:J149117))` |

Các hàm UNIQUE yêu cầu Excel hỗ trợ mảng động. Có thể sử dụng Pivot Table để thay thế. Công thức đếm trên phù hợp với dữ liệu hiện tại không có ô thiếu.

## 3. Data Structure – Data Dictionary

| Cột | Kiểu dự kiến | Kiểu quan sát trong Excel | Vai trò | Ý nghĩa |
|---|---|---|---|---|
| transaction_id | Integer | Number (số nguyên) | Identifier | Mã bản ghi giao dịch |
| transaction_date | Date | Number (định dạng ngày) | Date/Time | Ngày giao dịch |
| transaction_time | Time | Number (định dạng giờ) | Date/Time | Giờ giao dịch |
| transaction_qty | Integer | Number (số nguyên) | Measure | Số lượng sản phẩm bán |
| store_id | Integer | Number (số nguyên) | Identifier | Mã chi nhánh |
| store_location | String | Text | Dimension | Tên địa điểm chi nhánh |
| product_id | Integer | Number (số nguyên) | Identifier | Mã sản phẩm |
| unit_price | Decimal | Number | Measure | Đơn giá sản phẩm |
| product_category | String | Text | Dimension | Danh mục sản phẩm |
| product_type | String | Text | Dimension | Loại sản phẩm |
| product_detail | String | Text | Dimension | Tên/chi tiết sản phẩm |

Excel lưu ngày và giờ dưới dạng số có định dạng hiển thị tương ứng. Kiểu Date/Time là kiểu logic dự kiến khi nhập vào database. Các mã ID là số nhưng không có ý nghĩa khi cộng hoặc tính trung bình. Khi phân tích, unit_price không được cộng trực tiếp để tính doanh thu; cần nhân với transaction_qty. Đơn vị tiền tệ cần xác nhận trước khi gắn ký hiệu trên dashboard (bối cảnh New York gợi ý USD nhưng workbook không có cột currency).

## 4. Data Granularity

- Một dòng ghi nhận một mã giao dịch, một mã sản phẩm, một chi nhánh, thời điểm, số lượng và đơn giá.
- `transaction_id`: 149116 giá trị khác nhau, không thiếu, không trùng. Là khóa chính tiềm năng của bảng này.
- `product_id`: 80 giá trị khác nhau, lặp lại giữa các giao dịch; đây là hiện tượng hợp lệ.
- `store_id`: 3 giá trị khác nhau, lặp lại giữa các giao dịch; đây là hiện tượng hợp lệ.
- Mỗi `product_id` tương ứng nhất quán với bộ ba category/type/detail; mỗi `store_id` tương ứng một store_location.
- Mỗi mã giao dịch trong file chỉ có một mã sản phẩm; không có mã hóa đơn riêng để xác định nhiều sản phẩm thuộc cùng một lượt thanh toán thực tế. Do đó KPI số giao dịch và giá trị giao dịch trung bình cần hiểu theo mã giao dịch ghi nhận, không suy ra giỏ hàng thực tế hoặc số khách hàng.
- ID nhỏ nhất 1, lớn nhất 149456, thiếu 340 giá trị nguyên trong khoảng này. Chưa có cơ sở kết luận 340 giao dịch bị thất lạc; cần xác nhận quy tắc cấp mã.

### Kiểm chứng trong Excel

- Số ID khác nhau: `=ROWS(UNIQUE(A2:A149117))`.
- Số ID lặp vượt quá lần xuất hiện đầu: `=COUNTA(A2:A149117)-ROWS(UNIQUE(A2:A149117))`.
- Số ID không xuất hiện trong khoảng min–max (với ID nguyên, không thiếu ô): `=MAX(A2:A149117)-MIN(A2:A149117)+1-ROWS(UNIQUE(A2:A149117))`.
- Dùng Pivot Table hoặc Power Query Group By để kiểm tra quan hệ giữa mã và tên; đếm số bộ thuộc tính khác nhau cho từng mã.

## 5. Data Sufficiency

Đối chiếu 8 câu hỏi trong `01_business_understanding.md`:

| ID | Câu hỏi | Cột cần thiết | Khả thi |
|---|---|---|---|
| BQ01 | Doanh thu và tăng trưởng tháng | transaction_date, transaction_qty, unit_price | Có |
| BQ02 | Sản phẩm có số lượng bán cao nhất | product_id, product_detail, transaction_qty | Có |
| BQ03 | Giờ nhiều giao dịch nhất | transaction_time, transaction_id | Có |
| BQ04 | Chi nhánh có doanh thu thấp nhất | store_id, store_location, transaction_qty, unit_price | Có |
| BQ05 | Sản phẩm có số lượng bán thấp nhất trong dữ liệu | product_id, product_detail, transaction_qty | Có |
| BQ06 | Doanh thu và giao dịch buổi chiều | transaction_time, transaction_id, transaction_qty, unit_price | Có; định nghĩa khung giờ trước |
| BQ07 | Giá trị trung bình giao dịch theo tháng và chi nhánh | transaction_date, store_id, transaction_id, transaction_qty, unit_price | Có, theo mã giao dịch ghi nhận |
| BQ08 | Biến động doanh thu theo số giao dịch và giá trị trung bình | transaction_date, transaction_id, transaction_qty, unit_price | Có; phân rã mô tả, không suy ra nguyên nhân thực sự |

| Nội dung chưa thể đánh giá | Dữ liệu cần bổ sung |
|---|---|
| Lợi nhuận/biên lợi nhuận | Giá vốn, chi phí vận hành, giảm giá, hoàn tiền, thuế |
| Khách hàng quay lại và giỏ hàng thực tế | customer_id, mã hóa đơn/đơn hàng và dòng hàng |
| Hiệu suất và số nhân viên cần thiết | employee_id, ca làm, năng suất, thời gian phục vụ |
| Tồn kho và hết hàng | Lịch sử tồn kho, nhập/xuất, danh mục đang kinh doanh |
| Hiệu quả khuyến mãi | Chiến dịch, thời gian, chi phí, đối chứng |

## 6. Preliminary Data Quality

| Kiểm tra | Kết quả quan sát | Hướng xử lý tiếp theo |
|---|---|---|
| Completeness | 0 ô trống/chuỗi rỗng theo kiểm tra 11 cột | Kiểm tra thêm mã đại diện thiếu như N/A |
| Uniqueness | 0 ID lặp; không có bản ghi trùng hoàn toàn do ID duy nhất | Kiểm tra trùng theo khóa nghiệp vụ khác nếu có |
| ID continuity | 340 ID không xuất hiện trong khoảng min–max | Xác minh quy tắc cấp ID, không tự bổ sung |
| Validity | Số lượng 1–8; đơn giá 0.8–45; không có giá/số lượng <=0 | Kiểm tra quy tắc nghiệp vụ và outlier |
| Consistency | Không thấy mâu thuẫn giữa store_id và location hoặc product_id và category/type/detail | Kiểm tra chuẩn hóa văn bản và kiểu dữ liệu |
| Text whitespace | 1952 dòng có product_detail `Scottish Cream Scone ` chứa khoảng trắng cuối | Dùng Trim ở bước 03, kiểm tra trước/sau |
| Accuracy | Chưa xác minh với hệ thống nghiệp vụ độc lập; dataset mô phỏng | Không khẳng định chính xác 100% |
| Timeliness | Dữ liệu lịch sử đến 30/06/2023; chưa biết lịch cập nhật | Giới hạn kết luận trong phạm vi dataset |

Không xóa dòng hay sửa file gốc ở bước này. Không mặc định giá 45 là outlier sai; cần so sánh theo sản phẩm và ngữ cảnh. Không mặc định các ID bị khuyết là giao dịch thất lạc. Kiểm tra thêm giao dịch có ngày giờ hợp lệ, kiểu dữ liệu, chuỗi rỗng, giá bất thường theo sản phẩm và đối chiếu tổng dòng/số lượng/doanh thu trước–sau làm sạch.

### Công thức tái kiểm chứng

- Ô trống theo cột: `=COUNTBLANK(A2:A149117)` (lặp cho các cột).
- Số lượng không dương: `=COUNTIF(D2:D149117,"<=0")`.
- Giá không dương: `=COUNTIF(H2:H149117,"<=0")`.
- Kiểm tra khoảng trắng đầu/cuối: tại cột phụ trên bản sao, `=LEN(K2)<>LEN(TRIM(K2))`, kéo xuống rồi đếm TRUE. TRIM cũng thu gọn khoảng trắng ASCII lặp ở giữa; kiểm tra cụ thể khoảng trắng cuối bằng `=RIGHT(K2,1)=" "`.

## 7. Data Storage

Cấu trúc đề xuất (chưa xác nhận đã tạo trên máy người học):

```text
Coffee-Shop-Sales-Analysis/
├── data/
│   ├── raw/Coffee Shop Sales.xlsx
│   ├── interim/sales_working.xlsx
│   └── processed/
├── docs/
│   ├── 01_business_understanding.md
│   └── 02_data_collection.md
├── sql/
├── notebooks/
└── dashboard/
```

Giữ nguyên file raw; tạo bản sao hoặc truy vấn Power Query để khảo sát và làm sạch. Dữ liệu processed chỉ được tạo sau bước Data Cleaning. Không ghi đè file gốc; ghi lại nguồn, phiên bản và các thay đổi. Dữ liệu doanh nghiệp thực tế phải tuân thủ chính sách bảo mật và phân quyền.

## 8. Lessons Learned

Nội dung cần nắm và thực hành lại (không khẳng định người học đã thực hiện các thao tác này):

- Phân biệt Data Source, Scope, Structure, Granularity, Sufficiency và Quality.
- Phân biệt số bản ghi, số giao dịch theo ID và số lượng sản phẩm.
- Nhận biết ID lặp hợp lệ, ID bị khuyết, lỗi khoảng trắng và giới hạn của dữ liệu.
- Phân biệt kiểu lưu trữ Excel và ý nghĩa nghiệp vụ của dữ liệu.
- Công thức cần luyện: COUNTA, COLUMNS, MIN, MAX, UNIQUE, ROWS, COUNTBLANK, COUNTIF, LEN, TRIM, RIGHT; Pivot Table và Power Query Group By.
- Cách tự giải quyết: chia bài toán thành kiểm tra nhỏ, tìm tài liệu Excel, thử trên vài dòng, đối chiếu với Pivot Table hoặc cách tính độc lập, ghi kết quả.
- Cách kiểm chứng: tổng số bản ghi theo chi nhánh/danh mục bằng 149116; số ID khác nhau bằng số dòng; xác nhận ngày đầu/cuối; kiểm tra 1952 dòng khoảng trắng và 340 ID khuyết.
- Khó khăn thực tế của người học: chưa cung cấp; bổ sung sau khi tự thực hành.

## Kết luận

Dữ liệu có đủ cấu trúc để thực hiện 8 câu hỏi kinh doanh trong phạm vi đã xác định. Khảo sát phát hiện lỗi khoảng trắng và ID không liên tục cần ghi nhận; chưa có cơ sở để xóa hoặc bổ sung giao dịch. Bước tiếp theo: Data Cleaning, thực hiện trên bản sao và ghi lại nhật ký xử lý. Ngày tải, quy tắc tạo ID, đơn vị tiền tệ và phương pháp tạo dữ liệu vẫn cần xác nhận nếu có nguồn bổ sung.
