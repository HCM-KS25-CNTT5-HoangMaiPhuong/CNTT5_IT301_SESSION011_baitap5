"""Chương trình menu dòng lệnh hàng đợi thanh toán MoMo. Chạy: python main.py"""
from thanh_toan import make_queue, money, submit, process, bench_drain, memory_report

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== MOMO - HÀNG ĐỢI THANH TOÁN =====")
    print("1. Xem hàng đợi")
    print("2. Gửi yêu cầu")
    print("3. Xử lý yêu cầu")
    print("4. Đo ba cách cài hàng đợi")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    queue = make_queue()

    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            print("MoMo cảm ơn bạn!")
            break

        if choice == "1":
            # Chức năng 1: Xem toàn bộ hàng đợi theo thứ tự gửi
            for request_code, phone, amount in queue.requests:
                print(f"{request_code} | {phone} | {money(amount)}")
            print(f"Đang chờ: {len(queue.requests)} yêu cầu")

        elif choice == "2":
            # Chức năng 2: Gửi yêu cầu thanh toán mới
            phone_text = input("Số điện thoại: ")
            amount_text = input("Số tiền: ")
            try:
                request_code, _, amount = submit(queue, phone_text, amount_text)
                print(f"Đã nhận {request_code}: {money(amount)}.")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "3":
            # Chức năng 3: Xử lý tối đa k yêu cầu đầu hàng
            k_text = input("Số yêu cầu cần xử lý: ")
            try:
                processed_requests = process(queue, k_text)
                for request_code, _, amount in processed_requests:
                    print(f"Đã xử lý {request_code}: {money(amount)}")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "4":
            # Chức năng 4: Đo thời gian lấy hết hàng đợi và bộ nhớ cấu trúc
            rows = bench_drain(SIZES)
            print("n | list.pop(0) (ms) | LinkedQueue (ms) | deque (ms)")
            for size, list_ms, linked_ms, deque_ms in rows:
                print(f"{size} | {list_ms:.1f} | {linked_ms:.1f} | {deque_ms:.1f}")
            largest_size = SIZES[-1]
            list_bytes, deque_bytes = memory_report(largest_size)
            print(f"{largest_size} phần tử: list {list_bytes} byte, deque {deque_bytes} byte")

        elif choice == "5":
            # Chức năng 5: Thoát chương trình
            print("MoMo cảm ơn bạn!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
