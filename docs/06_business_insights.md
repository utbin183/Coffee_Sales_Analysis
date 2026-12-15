# Coffee Shop Sales Analysis — Business Insights

**Maven Roasters | January–June 2023**

**Đối tượng:** chủ doanh nghiệp, quản lý bán hàng, quản lý chi nhánh và quản lý vận hành.  
**Mục tiêu:** chuyển kết quả SQL, Python và Power BI thành nhận định, đề xuất hành động và kế hoạch đo lường.  
**Phạm vi:** 181 ngày, 3 chi nhánh, 80 SKU, 9 danh mục; dữ liệu mô phỏng từ Maven Analytics.

## 1. Executive Summary

| KPI toàn kỳ | Kết quả |
|---|---:|
| Tổng doanh thu ghi nhận | 698,812.33 |
| Tổng giao dịch theo ID | 149,116 |
| Tổng sản phẩm bán | 214,470 |
| Giá trị bình quân mỗi giao dịch | 4.69 |
| Đơn giá bán bình quân gia quyền | 3.26 |
| Số lượng bình quân mỗi giao dịch | 1.44 |
| Doanh thu bình quân/ngày | 3,860.84 |
| Giao dịch bình quân/ngày | 823.85 |

Ba ưu tiên kinh doanh đề xuất:

1. **Đáp ứng nhu cầu tăng trưởng:** doanh thu tháng 6 cao hơn tháng 1 103.83%; phần lớn chênh lệch doanh thu tháng 5–6 đến từ số giao dịch tăng theo phân rã số học. Theo dõi khả năng phục vụ và cung ứng, không mặc định tăng trưởng do marketing.
2. **Bảo đảm nguồn cung nhóm sản phẩm chủ lực:** Coffee và Tea đóng góp 66.74% doanh thu; Top 5 SKU có lượng bán khá sát nhau. Kiểm tra tình trạng hết hàng và biên lợi nhuận trước khi điều chỉnh danh mục.
3. **Kiểm tra vận hành buổi sáng:** cả hai nguồn đang có đều xác định giờ đỉnh 10:00–10:59, với khoảng 36% giao dịch tập trung từ 08:00–10:59. Xác minh dữ liệu giờ và đo thời gian chờ/năng suất trước khi thử điều chỉnh ca làm.



## 2. Revenue & Growth Insights

### Insight 01 — Tăng trưởng doanh thu và ảnh hưởng độ dài tháng (BQ01)

**Nguồn:** `monthly_sales.csv`, dữ liệu CSV tham chiếu, Page 1 — Monthly Revenue Trend / Monthly Revenue Growth.

| Tháng | Số ngày | Doanh thu | Giao dịch | MoM | Doanh thu/ngày |
|---|---:|---:|---:|---:|---:|
| January | 31 | 81,677.74 | 17,314 | — | 2,634.77 |
| February | 28 | 76,145.19 | 16,359 | -6.77% | 2,719.47 |
| March | 31 | 98,834.68 | 21,229 | +29.80% | 3,188.22 |
| April | 30 | 118,941.08 | 25,335 | +20.34% | 3,964.70 |
| May | 31 | 156,727.76 | 33,527 | +31.77% | 5,055.73 |
| June | 30 | 166,485.88 | 35,352 | +6.23% | 5,549.53 |
| **Tổng** | **181** | **698,812.33** | **149,116** | — | **3,860.84** |


- **Key Finding:** Doanh thu tháng 6 đạt 166,485.88, tăng 103.83% so với tháng 1. Mặc dù tổng doanh thu tháng 2 giảm 6.77%, doanh thu trung bình mỗi ngày vẫn tăng 3.21%.
- **Business Implication:** Hoạt động bán hàng có xu hướng tăng trưởng tích cực. Không nên đánh giá hiệu quả kinh doanh chỉ dựa trên tổng doanh thu tháng.
- **Recommendation:** Theo dõi doanh thu và số giao dịch trung bình mỗi ngày, đồng thời đánh giá khả năng cung ứng và phục vụ khi nhu cầu tăng.



### Insight 02 — Thành phần đóng góp vào tăng trưởng (BQ08)

**Nguồn:** `monthly_sales.csv`; phân rã đối xứng từ Revenue = N × A, với N là số ID giao dịch và A là doanh thu bình quân/ID.

| Thành phần tháng 5–6 | Giá trị |
|---|---:|
| Doanh thu tháng 5 | 156,727.76 |
| Doanh thu tháng 6 | 166,485.88 |
| Chênh lệch | 9,758.12 |
| Giao dịch tháng 5–6 | 33,527 → 35,352 |
| Giá trị bình quân/ID tháng 5–6 | 4.6747 → 4.7094 |
| Hiệu ứng số giao dịch | 8,562.95 (87.75%) |
| Hiệu ứng giá trị giao dịch | 1,195.17 (12.25%) |

- **Key Finding:** Phần tăng doanh thu tháng 5–6 gắn chủ yếu với số ID giao dịch nhiều hơn; mức tăng giá trị bình quân/ID đóng góp nhỏ hơn.
- **Business Implication:** Việc duy trì khả năng xử lý giao dịch khi nhu cầu tăng đáng được ưu tiên kiểm tra, đồng thời vẫn có thể tìm cơ hội tăng giá trị bán.
- **Recommendation:** Tách dashboard theo số giao dịch và giá trị bình quân/ID, tiếp tục theo dõi theo cửa hàng và danh mục.


Công thức: transaction effect = `(N1−N0) × (A1+A0)/2`; value effect = `(A1−A0) × (N1+N0)/2`. Kết quả phân rã cho thấy mức đóng góp của từng yếu tố vào tăng trưởng doanh thu, nhưng chưa xác định được nguyên nhân tăng trưởng.

## 3. Store Performance Insights

### Insight 03 — Doanh thu giữa ba chi nhánh tương đối cân bằng (BQ04)

**Nguồn:** `store_sales.csv`, CSV tham chiếu, Page 1–2.

| Chi nhánh | Doanh thu | Tỷ trọng | Giao dịch | Giá trị TB/ID | Số lượng bán |
|---|---:|---:|---:|---:|---:|
| Hell's Kitchen | 236,511.17 | 33.84% | 50,735 | 4.66 | 71,737 |
| Astoria | 232,243.91 | 33.23% | 50,599 | 4.59 | 70,991 |
| Lower Manhattan | 230,057.25 | 32.92% | 47,782 | 4.81 | 71,742 |




- **Key Finding:** Doanh thu phân bố khá đồng đều. Lower Manhattan có đặc điểm số giao dịch thấp hơn nhưng giá trị/ID cao hơn, đáng được tìm hiểu thay vì gắn nhãn hoạt động kém.
- **Business Implication:** Quyết định phân bổ ngân sách chỉ theo thứ hạng doanh thu có thể bỏ qua chi phí, quy mô, giờ hoạt động và cơ cấu sản phẩm.
- **Recommendation:** So sánh thêm giao dịch/ngày/giờ mở cửa, cơ cấu SKU, chi phí và giá trị bán bình quân; tìm hiểu liệu có cơ hội tăng số giao dịch tại Lower Manhattan.


### Insight 04 — Giá trị bình quân giao dịch theo tháng và chi nhánh (BQ07)

**Nguồn:** `monthly_sales.csv`, `monthly_store_sales.csv` (kết quả tham chiếu được ghi trong tài liệu bước 05), tính lại từ CSV.

| Tháng | Giá trị bình quân/ID toàn chuỗi |
|---|---:|
| Tháng 1 | 4.7174 |
| Tháng 2 | 4.6546 |
| Tháng 3 | 4.6556 |
| Tháng 4 | 4.6947 |
| Tháng 5 | 4.6747 |
| Tháng 6 | 4.7094 |

| Chi nhánh | Bình quân/ID toàn kỳ | Bình quân/ID June |
|---|---:|---:|
| Astoria | 4.5899 | 4.5960 |
| Hell's Kitchen | 4.6617 | 4.7185 |
| Lower Manhattan | 4.8147 | 4.8199 |

- **Key Finding:** Giá trị bình quân/ID toàn chuỗi biến động trong biên hẹp khoảng 4.65–4.72; Astoria thấp hơn hai cửa hàng còn lại trong tháng 6. Điều này có thể liên quan đến cơ cấu mặt hàng hoặc giá bán, chưa chứng minh khách hàng chi tiêu ít hơn mỗi lượt mua.
- **Business Implication:** Phân tích sâu SKU, số lượng/ID và đơn giá ở Astoria; cân nhắc thử nghiệm gợi ý mua thêm cà phê/bánh hoặc combo sau khi có dữ liệu hóa đơn nhiều sản phẩm và chi phí.
- **Recommendation:** Đo giá trị hóa đơn, tỷ lệ mua kèm và lợi nhuận gộp trên nhóm thử nghiệm so với đối chứng. Không dùng ID giao dịch đơn SKU để khẳng định tỷ lệ mua kèm.

## 4. Product Performance Insights

### Insight 05 — Coffee và Tea là hai nguồn doanh thu chính

**Nguồn:** `category_sales.csv`, CSV tham chiếu, Page 1 — Revenue by Category.

| Danh mục | Doanh thu | Tỷ trọng |
|---|---:|---:|
| Coffee | 269,952.45 | 38.63% |
| Tea | 196,405.95 | 28.11% |
| Bakery | 82,315.64 | 11.78% |
| Drinking Chocolate | 72,416.00 | 10.36% |
| Coffee beans | 40,085.25 | 5.74% |
| Branded | 13,607.00 | 1.95% |
| Loose Tea | 11,213.60 | 1.60% |
| Flavours | 8,408.80 | 1.20% |
| Packaged Chocolate | 4,407.64 | 0.63% |


- **Business Implication:** Doanh thu tập trung đáng kể vào hai danh mục này; gián đoạn cung ứng có thể tạo rủi ro đối với doanh thu.
- **Recommendation:** Ưu tiên kiểm tra tồn kho, thời gian nhập và mức độ sẵn có của Coffee/Tea; vẫn đánh giá vai trò danh mục phụ theo lợi nhuận và nhu cầu.


### Insight 06 — Top 5 SKU có lượng bán sát nhau (BQ02)

**Nguồn:** `product_sales.csv`, CSV tham chiếu, Page 2.

| Hạng | SKU | Sản phẩm | Số lượng |
|---:|---:|---|---:|
| 1 | 50 | Earl Grey Rg | 4,708 |
| 2 | 59 | Dark chocolate Lg | 4,668 |
| 3 | 54 | Morning Sunrise Chai Rg | 4,643 |
| 4 | 38 | Latte | 4,602 |
| 5 | 44 | Peppermint Rg | 4,564 |

- **Analysis:** Chênh lệch đầu–cuối nhóm là 144 đơn vị, bằng 3.16% lượng bán của hạng 5. Tổng Top 5 là 23,185 đơn vị, chiếm 10.81% lượng bán toàn kỳ.
- **Key Finding:** Không có một SKU vượt trội rõ rệt trong nhóm dẫn đầu; xếp hạng sát nhau, nên không tập trung cung ứng chỉ SKU đứng đầu.
- **Recommendation:** Kiểm tra nhu cầu từng SKU theo cửa hàng và khung giờ; ưu tiên nhóm dẫn đầu, xem xét mức dự trữ dựa trên biến động bán và thời gian giao hàng.


### Insight 07 — Sản phẩm bán ít cần được điều tra, không tự động loại bỏ (BQ05)

| Hạng thấp | SKU | Sản phẩm | Số lượng |
|---:|---:|---|---:|
| 1 | 19 | Dark chocolate | 118 |
| 2 | 18 | Spicy Eye Opener Chai | 122 |
| 3 | 10 | Guatemalan Sustainably Grown | 134 |
| 4 | 14 | Earl Grey | 142 |
| 5 | 7 | Jamacian Coffee River | 146 |



- **Analysis:** Earl Grey Rg bán nhiều gấp khoảng 39.9 lần Dark chocolate, nhưng đây là các SKU có thể khác quy cách, giá và danh mục.
- **Key Finding:** Nhóm bán ít là đối tượng kiểm tra thêm, không đủ căn cứ để kết luận nhu cầu thấp, tồn kho dư hay thua lỗ.
- **Recommendation:** So sánh SKU cùng danh mục/quy cách, doanh thu, giá, biên lợi nhuận, số cửa hàng có bán và tình trạng sẵn hàng. Chỉ thử điều chỉnh danh mục sau khi kiểm tra thêm.


## 5. Time & Operations Insights

### Insight 08 — Nhu cầu ghi nhận tập trung vào buổi sáng (BQ03) — TẠM THỜI

**Nguồn:** Kết quả phân tích SQL và Power BI. Số liệu theo giờ đang được đối chiếu.

| Chỉ số | CSV tham chiếu |	Power BI Dashboard |
|---|---:|---:|
| Giờ đỉnh | 10:00–10:59 | 10:00–10:59 |
| Giao dịch giờ đỉnh | 18,545 | 18,550 |
| Giao dịch 08:00–10:59 | 53,963 | 53,977 |
| Tỷ trọng 08:00–10:59 | 36.19% | 36.20% |

Phân tích dưới đây sử dụng **chỉ số CSV tham chiếu**: 18,545/149,116 = 12.44% ở giờ đỉnh; 53,963/149,116 = 36.19% trong ba giờ 08–10. Trong CSV tham chiếu, cả ba cửa hàng có số giao dịch cao nhất vào giờ 10; ảnh Heatmap local cũng cho cùng thứ hạng giờ đỉnh.

- **Key Finding:** Nhu cầu ghi nhận tập trung vào một khoảng giờ ngắn, có thể tạo áp lực vận hành. Không đồng nghĩa số khách đến hoặc thời gian chờ đã tăng.
- **Recommendation:** Sau khi đối chiếu giờ, đo tải công việc thực tế trước 08:00 và trong 08:00–10:59; thử bố trí ca lệch giờ hoặc chuẩn bị nguyên liệu trước giờ bận nếu đo được tình trạng quá tải.



### Insight 09 — Buổi chiều là một giả thuyết thử nghiệm, chưa phải vấn đề đã chứng minh (BQ06) — TẠM THỜI

**Nguồn:** `daypart_sales.csv` theo định nghĩa giờ của bước 05; tính lại từ CSV tham chiếu.

| Daypart | Khoảng giờ | Giao dịch | Doanh thu | Tỷ trọng doanh thu |
|---|---|---:|---:|---:|
| Early | 00:00–05:59 | 0 | 0.00 | 0.00% |
| Morning | 06:00–11:59 | 81,751 | 388,288.67 | 55.56% |
| Afternoon | 12:00–16:59 | 44,427 | 204,720.83 | 29.30% |
| Evening | 17:00–23:59 | 22,938 | 105,802.83 | 15.14% |

Early không có bản ghi trong CSV tham chiếu nhưng có 8 giao dịch 05:00 trên dashboard local; không coi 0 là kết quả chung của hai nguồn.

- **Key Finding:** Tổng giao dịch/doanh thu buổi chiều thấp hơn buổi sáng trong CSV tham chiếu. Các khung có độ dài khác nhau; doanh thu thấp có thể do số giờ mở cửa hoặc các điều kiện khác. Không đủ căn cứ kết luận khuyến mãi cần thiết.
- **Recommendation:** Xác minh giờ mở cửa, chuẩn hóa doanh thu và giao dịch trên giờ mở cửa/cửa hàng/ngày; nếu còn cơ hội tăng nhu cầu và lợi nhuận, thử khuyến mãi có đối chứng ở khung giờ phù hợp.


### Insight 10 — So sánh ngày trong tuần cần chuẩn hóa số lần xuất hiện

**Nguồn:** `weekday_sales.csv`, CSV tham chiếu, Page 3 — Revenue by Day of Week.

| Thứ | Số ngày | Doanh thu | Doanh thu/ngày | Giao dịch/ngày |
|---|---:|---:|---:|---:|
| Monday | 26 | 101,677.28 | 3,910.66 | 832.42 |
| Tuesday | 26 | 99,455.94 | 3,825.23 | 815.46 |
| Wednesday | 26 | 100,313.54 | 3,858.21 | 819.62 |
| Thursday | 26 | 100,767.78 | 3,875.68 | 832.85 |
| Friday | 26 | 101,373.00 | 3,898.96 | 834.65 |
| Saturday | 25 | 96,894.48 | 3,875.78 | 820.40 |
| Sunday | 26 | 98,330.31 | 3,781.93 | 811.38 |


- **Key Finding:** Sau chuẩn hóa, Chủ nhật mới có doanh thu/ngày thấp nhất; thứ Sáu có giao dịch/ngày cao nhất. Vì vậy doanh thu và nhu cầu phục vụ có thể tạo ra thứ hạng khác nhau.
- **Recommendation:** Bổ sung KPI bình quân/ngày theo thứ vào Tooltip hoặc biểu đồ vận hành; không dùng tổng doanh thu để lập lịch nhân viên một cách máy móc.


## 6. Action Plan & Success Metrics

Kế hoạch dưới đây đề xuất các hoạt động cải thiện kinh doanh và chỉ số đánh giá hiệu quả sau triển khai.

| Ưu tiên | Hành động đề xuất | Người phụ trách đề xuất | Thời điểm | Chỉ số thành công / điều kiện |
|---|---|---|---|---|
| P0 | Thống nhất nguồn dữ liệu và đối chiếu số giao dịch theo giờ tại từng chi nhánh. | Data Analyst | Trước khi công bố | Từng nhóm khớp, lưu kết quả audit; không chỉ so tổng |
| P1 | Đo tải công việc giờ sáng, thử điều chỉnh ca nếu có quá tải | Quản lý vận hành | 1–2 tuần Đo chỉ số ban đầu, sau đó thử nghiệm | Thời gian chờ giảm; năng suất/giờ công và lợi nhuận không xấu đi |
| P1 | Kiểm tra mức độ sẵn có Coffee/Tea và Top 5 SKU | Quản lý cung ứng | 1–2 tuần khảo sát | Giảm tỷ lệ hết hàng, hàng bỏ không tăng, biên lợi nhuận phù hợp |
| P2 | Điều tra số giao dịch thấp hơn tại Lower Manhattan | Quản lý chi nhánh | 2–4 tuần | Giao dịch/giờ mở cửa, lợi nhuận/giờ và phản hồi khách |
| P2 | Phân tích SKU bán ít và cơ cấu giá trị giao dịch tại Astoria | Quản lý bán hàng | 2–4 tuần | Doanh thu, lợi nhuận/SKU, giá trị hóa đơn và tỷ lệ mua kèm sau bổ sung dữ liệu |
| P3 | Thử khuyến mãi buổi chiều nếu chuẩn hóa xác nhận cơ hội | Quản lý bán hàng | Sau P0 và thu thập chi phí/giờ mở cửa | Lợi nhuận tăng thêm dương so với đối chứng; không chỉ tăng doanh thu |

## 7. Data Limitations

| Dữ liệu thiếu | Không thể kết luận | Dữ liệu cần thu thập |
|---|---|---|
| Chi phí, giảm giá, hoàn tiền, thuế | Lợi nhuận, biên lợi nhuận, doanh thu thuần | COGS, chi phí vận hành, chiết khấu, hoàn tiền |
| Customer ID, receipt/order ID | Số khách duy nhất, tỷ lệ quay lại, giỏ hàng và tỷ lệ mua kèm | Khóa khách hàng/hóa đơn, dòng hàng |
| Tồn kho và danh mục đang bán | Hết hàng, tồn dư, SKU không xuất hiện là không có nhu cầu | Lịch sử tồn kho/nhập hàng, tình trạng SKU |
| Nhân viên, ca làm, thời gian phục vụ | Số nhân viên tối ưu, hiệu suất phục vụ thực tế | Giờ công, thời gian chờ, thời gian phục vụ |
| Giờ mở cửa | Nhu cầu chuẩn hóa theo giờ mở, kết luận nên đóng sớm | Lịch hoạt động từng cửa hàng |
| Marketing, đối chứng, kỳ lịch sử | Nguyên nhân tăng trưởng, hiệu quả khuyến mãi, mùa vụ năm | Chiến dịch, chi phí, đối chứng, dữ liệu nhiều năm |
| Khác biệt snapshot theo giờ | Xác nhận tuyệt đối các nhóm giờ của local dashboard | CSV, SQL export, DAX export cùng nguồn và hash |

Dataset có 181 ngày ghi nhận cho mỗi chi nhánh trong toàn kỳ, nhưng không có bằng chứng về số giờ mở cửa. Các kết luận chỉ mô tả dữ liệu quan sát được. Không xem tương quan hoặc phân rã số học là chứng minh nhân quả.

## 8. Kết luận

Trong sáu tháng đầu 2023 của Maven Roasters, doanh thu ghi nhận tăng mạnh, danh mục Coffee/Tea đóng vai trò chủ lực, doanh thu giữa chi nhánh tương đối cân bằng và nhu cầu giao dịch tập trung vào buổi sáng. Đề xuất ưu tiên là kiểm tra năng lực phục vụ giờ cao điểm, bảo đảm cung ứng sản phẩm chủ lực và tìm hiểu khác biệt về cơ cấu bán giữa các cửa hàng.

