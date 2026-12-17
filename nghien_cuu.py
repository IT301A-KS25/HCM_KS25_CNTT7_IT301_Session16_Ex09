"""Nghiên cứu mở rộng: viết lại report_fast bằng defaultdict và Counter, so sánh 3 cách."""
import timeit
from collections import Counter, defaultdict

from bao_cao_giao_dich import report_fast, workload


def report_defaultdict(transactions, k):
    """Cách 2: defaultdict tự tạo [0, 0] khi khóa chưa có, không cần setdefault."""
    if not isinstance(k, int) or k < 1:
        raise ValueError("Ngưỡng phải là số nguyên từ 1 trở lên")

    stats = defaultdict(lambda: [0, 0])
    
    for customer, amount in transactions:
        record = stats[customer.strip().upper()]
        if amount > 0:
            record[0] += 1
            record[1] += amount
    
    return [(code, count, total) for code, (count, total) in stats.items() if count >= k]


def report_counter(transactions, k):
    """Cách 3: Counter đếm số giao dịch hợp lệ và cộng tổng tiền."""
    if not isinstance(k, int) or k < 1:
        raise ValueError("Ngưỡng phải là số nguyên từ 1 trở lên")

    codes = [customer.strip().upper() for customer, amount in transactions]
    first_seen = dict.fromkeys(codes)
    counts = Counter()
    totals = Counter()

    for code, (customer, amount) in zip(codes, transactions):
        if amount > 0:
            counts[code] += 1
            totals[code] += amount
    
    return [(code, counts[code], totals[code]) for code in first_seen if counts[code] >= k]


def main():
    """Chạy cả 3 cách trên 400.000 giao dịch: kiểm tra bằng nhau, đo thời gian, in top 3."""
    data = workload(400000)
    k = 3

    result_dict = report_fast(data, k)
    result_default = report_defaultdict(data, k)
    result_counter = report_counter(data, k)
    
    print("Ba cách cho kết quả bằng nhau:",
          result_dict == result_default == result_counter)

    for name, func in (("dict + setdefault", report_fast),
                       ("defaultdict", report_defaultdict),
                       ("Counter", report_counter)):
        seconds = min(timeit.repeat(lambda: func(data, k), number=1, repeat=3))
        print(f"{name:18s}: {seconds * 1000:.1f} ms")

    top3 = Counter(customer.strip().upper()
                   for customer, amount in data).most_common(3)
    
    print("3 khách nhiều giao dịch nhất:")
    
    for code, count in top3:
        print(f"  {code}: {count} giao dịch")


if __name__ == "__main__":
    main()
