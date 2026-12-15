# Coffee Shop Sales Analysis

## 01. Business Understanding – Hiểu vấn đề doanh nghiệp

## 1. Bối cảnh kinh doanh (Business Context)

Trong phạm vi project, giả định doanh nghiệp là một chuỗi cửa hàng kinh doanh cà phê, đồ uống và các sản phẩm đi kèm. Doanh nghiệp muốn đánh giá hiệu quả bán hàng tại các chi nhánh, hiểu nhu cầu mua hàng và xác định cơ hội tăng trưởng doanh thu.

## 2. Các bên liên quan (Stakeholders)

- **Chủ doanh nghiệp:** theo dõi doanh thu và xác định cơ hội tăng trưởng.
- **Quản lý chi nhánh:** đánh giá kết quả bán hàng và hỗ trợ lập kế hoạch vận hành.
- **Quản lý bán hàng:** theo dõi hiệu quả sản phẩm và đề xuất chiến lược bán hàng.

## 3. Vấn đề và mục tiêu kinh doanh (Business Problem & Objectives)

Bài toán đặt ra là doanh nghiệp cần có cái nhìn rõ hơn về xu hướng doanh thu, kết quả bán hàng theo sản phẩm, chi nhánh và thời gian để hỗ trợ ra quyết định.

Mục tiêu:

- Đánh giá tình hình doanh thu và tốc độ tăng trưởng theo tháng.
- Xác định sản phẩm có số lượng bán cao và thấp.
- Xác định khung giờ có nhu cầu giao dịch cao.
- So sánh kết quả doanh thu giữa các chi nhánh.
- Đề xuất cơ hội tăng doanh thu và cải thiện hoạt động bán hàng dựa trên dữ liệu.

## 4. Tổng quan dữ liệu (Data Overview)

- **Dataset:** Coffee Shop Sales.
- **Tệp nguồn:** `Coffee Shop Sales.xlsx`.
- **Phạm vi:** các bản ghi giao dịch bán hàng trong tệp nguồn.
- **Đơn vị phân tích ban đầu:** bản ghi giao dịch bán sản phẩm; tính duy nhất của mã giao dịch và phạm vi ngày sẽ được kiểm tra ở các bước tiếp theo.

### 4.1. Từ điển dữ liệu (Data Dictionary)

| Cột | Ý nghĩa |
| --- | --- |
| `transaction_id` | Mã giao dịch |
| `transaction_date` | Ngày giao dịch |
| `transaction_time` | Giờ giao dịch |
| `transaction_qty` | Số lượng sản phẩm được bán trong bản ghi giao dịch |
| `store_id` | Mã cửa hàng |
| `store_location` | Địa điểm cửa hàng |
| `product_id` | Mã sản phẩm |
| `unit_price` | Đơn giá sản phẩm |
| `product_category` | Danh mục sản phẩm |
| `product_type` | Loại sản phẩm |
| `product_detail` | Chi tiết sản phẩm |

### 4.2. Giới hạn dữ liệu (Data Limitations)

| Dữ liệu còn thiếu | Ảnh hưởng đến phân tích |
| --- | --- |
| Chi phí | Không thể tính lợi nhuận hoặc biên lợi nhuận. |
| Thông tin khách hàng | Không thể xác định khách hàng duy nhất, phân khúc khách hàng hoặc tỷ lệ mua lại. |
| Thông tin nhân viên | Không thể đánh giá hiệu suất của từng nhân viên. |
| Dữ liệu tồn kho | Không thể xác định mức tồn kho hoặc tình trạng hết hàng. |
| Năng suất phục vụ và lịch làm việc | Không thể xác định chính xác số nhân viên cần bố trí theo ca. |

Do đó, project tập trung vào phân tích doanh thu và hành vi giao dịch được ghi nhận, không đánh giá trực tiếp lợi nhuận, hiệu suất nhân viên hay quan hệ nhân quả.

## 5. Câu hỏi kinh doanh (Business Questions)

| ID | Câu hỏi | Mục đích kinh doanh | Chỉ số sử dụng |
| --- | --- | --- | --- |
| BQ01 | Doanh thu từng tháng là bao nhiêu và thay đổi như thế nào? | Theo dõi tình hình tăng trưởng. | Total Revenue, Monthly Growth Rate |
| BQ02 | Sản phẩm nào có tổng số lượng bán cao nhất? | Xác định nhu cầu mua sản phẩm trong chuỗi cửa hàng. | Total Quantity Sold |
| BQ03 | Khung giờ nào có nhiều giao dịch nhất? | Hỗ trợ xem xét phân bổ nhân viên. | Total Transactions theo giờ |
| BQ04 | Chi nhánh nào có doanh thu thấp nhất trong cùng giai đoạn? | Xác định chi nhánh cần được tìm hiểu thêm. | Total Revenue, Revenue Contribution |
| BQ05 | Sản phẩm nào có tổng số lượng bán thấp nhất trong dữ liệu? | Xem xét lại danh mục sản phẩm. | Total Quantity Sold |
| BQ06 | Doanh thu và số giao dịch vào buổi chiều như thế nào so với các khung giờ khác? | Xác định thời điểm có thể thử nghiệm chương trình khuyến mãi. | Total Revenue, Total Transactions theo giờ |
| BQ07 | Giá trị trung bình mỗi giao dịch thay đổi như thế nào theo tháng và chi nhánh? | Xác định cơ hội thử nghiệm bán combo hoặc bán thêm sản phẩm. | Average Transaction Value |
| BQ08 | Biến động doanh thu đi kèm thay đổi về số giao dịch hay giá trị trung bình mỗi giao dịch? | Hiểu các thành phần đóng góp vào thay đổi doanh thu. | Total Revenue, Total Transactions, Average Transaction Value |

**Lưu ý:** Sản phẩm bán chạy hoặc bán chậm được xác định theo số lượng sản phẩm bán, không phải lợi nhuận. Các sản phẩm không xuất hiện trong dữ liệu không nằm trong bảng xếp hạng.

## 6. Chỉ số đo lường (Key Performance Indicators)

| KPI | Ý nghĩa | Công thức |
| --- | --- | --- |
| Total Revenue | Tổng doanh thu | SUM(transaction_qty × unit_price) |
| Total Transactions | Tổng số giao dịch khác nhau | COUNT(DISTINCT transaction_id) |
| Total Quantity Sold | Tổng số lượng sản phẩm bán | SUM(transaction_qty) |
| Average Transaction Value | Giá trị trung bình mỗi giao dịch | Total Revenue / Total Transactions |
| Monthly Growth Rate | Tăng trưởng doanh thu so với tháng trước (%) | (Doanh thu tháng này − Doanh thu tháng trước) / Doanh thu tháng trước × 100% |
| Revenue Contribution | Tỷ trọng doanh thu của một nhóm (%) | Doanh thu nhóm / Tổng doanh thu của phạm vi so sánh × 100% |
| Average Daily Revenue | Doanh thu trung bình mỗi ngày bán hàng được ghi nhận | Total Revenue / Số ngày bán hàng được ghi nhận |
| Average Quantity per Transaction | Số sản phẩm trung bình mỗi giao dịch | Total Quantity Sold / Total Transactions |
| Average Selling Price | Đơn giá bán trung bình có trọng số theo số lượng | Total Revenue / Total Quantity Sold |
| Average Transactions per Day | Số giao dịch trung bình mỗi ngày trong kỳ phân tích | Total Transactions / Số ngày trong kỳ phân tích |

### 6.1. Quy tắc tính toán

- Doanh thu của một bản ghi = `transaction_qty × unit_price`; chưa thể tính doanh thu thuần sau các khoản giảm trừ không được ghi nhận.
- Số giao dịch được tính theo mã giao dịch khác nhau; cần kiểm tra tính hợp lệ và phạm vi duy nhất của mã trước khi áp dụng.
- Số lượng sản phẩm khác với số giao dịch.
- KPI dạng tỷ lệ phải xử lý mẫu số bằng 0; trả về giá trị không xác định (NULL/blank), không tự gán bằng 0.
- Tháng đầu tiên không có dữ liệu tháng trước thì không tính Monthly Growth Rate. Cần lưu ý khi so sánh tháng chưa đầy đủ.
- Số ngày bán hàng được ghi nhận là số ngày khác nhau có giao dịch; số ngày trong kỳ phân tích là số ngày lịch thuộc kỳ được chọn. Cần phân biệt hai mẫu số này và kiểm tra các ngày thiếu dữ liệu.
- Khi so sánh chi nhánh hoặc sản phẩm, sử dụng cùng phạm vi thời gian và bộ lọc phù hợp; tỷ trọng doanh thu cần có mẫu số nhất quán với phạm vi so sánh.

## 7. Quyết định kinh doanh dự kiến (Expected Business Decisions)

Các tình huống dưới đây là giả thuyết minh họa, chưa phải kết quả phân tích thực tế.

| Nếu kết quả phân tích cho thấy... | Đề xuất xem xét | Điều kiện cần kiểm chứng thêm |
| --- | --- | --- |
| Giao dịch tập trung vào 8h–10h. | Xem xét tăng hoặc điều chỉnh nhân viên trong giờ cao điểm. | Năng suất phục vụ, lịch làm việc, tình trạng quá tải. |
| Một sản phẩm có số lượng bán cao. | Ưu tiên kiểm tra khả năng cung ứng sản phẩm. | Tồn kho, thời gian nhập hàng, tình trạng hết hàng. |
| Doanh thu buổi chiều thấp hơn các khung giờ có thể so sánh. | Thử nghiệm chương trình khuyến mãi. | Chi phí, biên lợi nhuận, hiệu quả thử nghiệm. |
| Một chi nhánh có doanh thu thấp hơn các chi nhánh còn lại. | Tìm hiểu thêm về hoạt động của chi nhánh. | Giờ mở cửa, quy mô, chi phí và điều kiện kinh doanh. |
| Giá trị trung bình mỗi giao dịch thấp so với kỳ hoặc chi nhánh đối chiếu. | Thử nghiệm bán combo cà phê và bánh. | Giá combo, chi phí, lợi nhuận và phản hồi khách hàng. |

Doanh thu thấp không đồng nghĩa với hiệu quả kinh doanh kém. Các đề xuất cần được kiểm chứng trước khi triển khai.

## 8. Sản phẩm đầu ra (Expected Deliverables)

| Deliverable | File | Công cụ |
| --- | --- | --- |
| Tài liệu xác định bài toán | `docs/01_business_understanding.md` | Markdown |
| Dữ liệu đã làm sạch | `data/processed/cleaned_sales.csv` | Excel / Power Query |
| Script định nghĩa cấu trúc cơ sở dữ liệu | `sql/schema.sql` | PostgreSQL |
| Truy vấn phân tích | `sql/analysis.sql` | SQL |
| Phân tích khám phá dữ liệu | `notebooks/eda.ipynb` | Python / Jupyter |
| Dashboard tương tác | `dashboard/coffee_sales.pbix` | Power BI |
| Báo cáo và giới thiệu project | `README.md` | Markdown / GitHub |






