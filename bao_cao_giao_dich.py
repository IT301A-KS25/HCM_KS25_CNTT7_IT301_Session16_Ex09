"""Báo cáo khách hàng giao dịch nhiều lần trong ngày cho VPBank: bản cũ chậm và bản mới."""
import timeit


def make_transactions():
    """Có sẵn. Giao dịch mẫu: (mã khách, số tiền)."""
    return [("KH01", 500000), ("KH02", 120000), ("kh01 ", 300000), ("KH03", 0), ("KH02", 80000),
            ("KH01", 200000), ("KH04", 1000000), ("KH03", 50000), ("KH02", -5000), ("KH02", 70000)]


def report_slow(transactions, k):
    """Có sẵn. Bản cũ: (khách, số giao dịch hợp lệ, tổng tiền) của khách có ít nhất k giao dịch hợp lệ (số tiền > 0),
    theo thứ tự khách xuất hiện lần đầu (kể cả lần đầu là giao dịch lỗi). Ngưỡng sai báo ValueError."""
    if not isinstance(k, int) or k < 1:
        raise ValueError("Ngưỡng phải là số nguyên từ 1 trở lên")
    customers = []
    for customer, amount in transactions:
        code = customer.strip().upper()
        if code not in customers:
            customers.append(code)
    result = []
    for code in customers:
        count = total = 0
        for customer, amount in transactions:
            if customer.strip().upper() == code and amount > 0:
                count += 1
                total += amount
        if count >= k:
            result.append((code, count, total))
    return result


def report_fast(transactions, k):
    """Bản mới: cùng kết quả, cùng lỗi với report_slow, một lượt qua dữ liệu."""
    if not isinstance(k, int) or k < 1:
        raise ValueError("Ngưỡng phải là số nguyên từ 1 trở lên")

    stats = {}
    for customer, amount in transactions:
        code = customer.strip().upper()

        record = stats.setdefault(code, [0, 0])

        if amount > 0:
            record[0] += 1
            record[1] += amount

    return [(code, count, total) for code, (count, total) in stats.items() if count >= k]


def add_transaction(transactions, customer_text, amount_text):
    """Thêm giao dịch nhập tay; trả mã khách đã chuẩn hóa."""
    code = customer_text.strip().upper()
    digits = code[2:]  

    code_ok = code.startswith("KH") and 2 <= len(digits) <= 6 and digits.isascii() and digits.isdigit()
    
    if not code_ok:
        raise ValueError("Mã khách phải là KH và 2 đến 6 chữ số")

    amount_text = amount_text.strip()

    if not (amount_text.isascii() and amount_text.isdigit()) or int(amount_text) <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")

    transactions.append((code, int(amount_text)))

    return code


def parse_k(text):
    """Ngưỡng từ chuỗi nhập."""
    text = text.strip()

    if not (text.isascii() and text.isdigit()) or int(text) < 1:
        raise ValueError("Ngưỡng phải là số nguyên từ 1 trở lên")

    return int(text)


def workload(n):
    """Có sẵn. n giao dịch của n // 4 khách."""
    return [("KH%05d" % (i % (n // 4)), 1000 + i % 7) for i in range(n)]


def benchmark(sizes):
    """Mỗi n: (n, ms bản cũ, ms bản mới) với k = 3."""
    rows = []
    for n in sizes:
        data = workload(n)
        
        slow_ms = timeit.timeit(lambda: report_slow(data, 3), number=1) * 1000
        
        fast_ms = timeit.timeit(lambda: report_fast(data, 3), number=10) * 100
        rows.append((n, round(slow_ms, 2), round(fast_ms, 2)))
        
    return rows
