# Phân tích và thiết kế: báo cáo giao dịch VPBank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem số giao dịch | Lựa chọn "1" (chuỗi) | Đang có 10 giao dịch. | Không có dữ liệu nhập nên không có lỗi |
| 2. Thêm giao dịch | Mã khách (chuỗi), số tiền (chuỗi) | Đã thêm giao dịch của KH03. (mã đã viết hoa, bỏ khoảng trắng) | Sai mã (KX03, KH1, KH1234567, KH12a4): Lỗi: Mã khách phải là KH và 2 đến 6 chữ số. Sai tiền (0, -3, 1.5, rỗng, chữ): Lỗi: Số tiền phải là số nguyên dương |
| 3. Báo cáo | Ngưỡng k (chuỗi, đổi sang số nguyên) | Mỗi khách một dòng KH01: 3 giao dịch, 1.000.000đ; không ai đạt thì Không có khách nào đạt ngưỡng. | k sai (0, -1, 2.5, abc, rỗng): Lỗi: Ngưỡng phải là số nguyên từ 1 trở lên. Giao dịch lỗi đứng đầu (KH03 đầu tiên có tiền 0): không tính vào số giao dịch nhưng KH03 vẫn đứng thứ ba |
| 4. Đo bản cũ/bản mới | Lựa chọn "4" | Bảng n | bản cũ (ms) | bản mới (ms) với n = 2000, 4000, 8000 | Không có |
| 5. Thoát | Lựa chọn "5" | Đã xuất báo cáo. Tạm biệt! rồi dừng vòng lặp | Gõ khác 1-5: Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5. rồi hiện lại menu | 

## 2. Luồng chương trình
transactions = make_transactions()
lặp mãi:
    in menu, đọc lựa chọn
    nếu "1": in len(transactions)
    nếu "2": đọc mã khách, đọc số tiền
             thử add_transaction  -> thành công: in "Đã thêm..."
                                   -> ValueError: in "Lỗi: <thông báo>"
    nếu "3": đọc ngưỡng
             thử parse_k rồi report_fast -> ValueError: in "Lỗi: ..." (quay lại menu)
             rows rỗng -> in "Không có khách nào đạt ngưỡng."
             ngược lại mỗi dòng in "<mã>: <số> giao dịch, <tiền>đ"
    nếu "4": benchmark((2000, 4000, 8000)) rồi in bảng
    nếu "5": in lời chào rồi thoát vòng lặp
    còn lại: in "Lựa chọn không hợp lệ..."

## 3. Số đo trên máy của bạn

| n | bản cũ (ms) | bản mới (ms) |
|---|---|---|
| 2000 | 466.69 | 2.76 |
| 4000 | 1226.68 | 3.26 |
| 8000 | 3357.45 | 3.24 |

## 4. Phân tích report_slow
Gọi n là số giao dịch, m là số khách khác nhau.

Chỗ duyệt thứ nhất (gom danh sách khách):

python
for customer, amount in transactions:        
    if code not in customers:                
        customers.append(code)
code not in customers trông chỉ là một dòng, nhưng với list Python phải so sánh từng phần tử từ đầu đến cuối. Khách mới thì so hết m phần tử mới biết "chưa có".
Tổng số phép so sánh tối đa khoảng n × m.

Chỗ duyệt thứ hai (tính số giao dịch và tổng tiền cho từng khách):

python
for code in customers:                      
    for customer, amount in transactions:   
        if customer.strip().upper() == code and amount > 0:
Đúng m × n phép so sánh, mỗi phép còn gọi thêm strip() và upper() tạo chuỗi mới.

Big-O: n·m + m·n = O(n·m). Trong dữ liệu đo, m = n/4 nên là O(n²). Với n = 400.000 thì khoảng 400.000 × 100.000 × 2 = 8 × 10¹⁰ phép so sánh, vì vậy chạy hàng giờ.

## 5. Thiết kế report_fast
Ý tưởng: dùng bảng băm (dict) với khóa là mã khách. Mỗi khách có một bản ghi [số giao dịch hợp lệ, tổng tiền]. Đi qua dữ liệu đúng một lượt, tới giao dịch nào thì cập nhật bản ghi của khách đó ngay.

Vì sao nhanh: dict băm (hash) mã khách ra vị trí lưu trữ, nên tìm "khách này đã có chưa" và lấy bản ghi ra chỉ mất thời gian gần như không đổi O(1), không phải quét cả danh sách.

Các bước:

Kiểm tra k; sai thì báo cùng thông báo như bản cũ.
stats = {}. Với mỗi giao dịch: chuẩn hóa mã (strip().upper()).
record = stats.setdefault(code, [0, 0]): khách chưa có thì tạo [0, 0], đã có thì lấy bản ghi cũ. Bước này chạy kể cả khi giao dịch lỗi để khách giữ đúng vị trí lần xuất hiện đầu tiên (dict nhớ thứ tự thêm vào).
Nếu amount > 0 thì record[0] += 1 và record[1] += amount.
Duyệt stats.items() giữ khách có count >= k.

Big-O: một lượt qua n giao dịch, mỗi giao dịch O(1) trung bình, cộng thêm lượt lọc qua m khách: O(n + m) = O(n). Bộ nhớ O(m).

## 6. Nghiên cứu mở rộng
collections.defaultdict: là dict nhưng khi đọc một khóa chưa có thì tự tạo giá trị mặc định bằng hàm được truyền vào (ở đây lambda: [0, 0]). Nhờ vậy viết stats[code] là đủ, không cần setdefault. Điểm khác nhỏ: setdefault(code, [0, 0]) tạo list [0, 0] mới ở mỗi lần gọi dù không dùng đến, còn defaultdict chỉ tạo khi khóa thật sự chưa có.

collections.Counter: là dict chuyên đếm. Counter(iterable) đếm số lần xuất hiện của mỗi phần tử; khóa chưa có trả về 0 chứ không báo lỗi. most_common(n) trả n phần tử xuất hiện nhiều nhất dạng (phần tử, số lần).

Kết quả python nghien_cuu.py (400.000 giao dịch, k = 3, lấy tốt nhất trong 3 lần chạy):

Cách	Thời gian
dict + setdefault (report_fast)	93.2 ms
defaultdict	90.1 ms
Counter	229.0 ms
Ba cách cho kết quả bằng nhau (True).
defaultdict nhỉnh hơn setdefault một chút (đúng như lý thuyết ở trên).
Cách Counter chậm hơn khoảng 2,5 lần vì phải đi nhiều lượt (chuẩn hóa mã, dựng thứ tự, đếm, cộng tiền). Ngoài ra Counter chỉ đếm giao dịch hợp lệ nên không nhớ khách chỉ có giao dịch lỗi; phải dùng thêm dict.fromkeys để giữ đúng thứ tự xuất hiện lần đầu.
Top 3 khách nhiều giao dịch nhất (most_common(3)): KH00000, KH00001, KH00002, mỗi khách 4 giao dịch. Dữ liệu workload chia đều nên mọi khách đều có 4 giao dịch (hòa), và most_common khi hòa sẽ giữ thứ tự xuất hiện.