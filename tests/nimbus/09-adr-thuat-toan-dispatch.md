# ADR-012: Thuật toán dispatch theo lô (batching)

*Trạng thái: Đã duyệt, 30/11/2026. Người viết: Minh. Người duyệt: Linh, tech lead.*

## Bối cảnh

Thuật toán hiện tại (nearest idle) gán mỗi đơn cho shipper rảnh gần nhất. Giờ cao điểm (17h đến 21h), shipper rảnh gần nhất thường ở xa, khiến tỷ lệ giao đúng 30 phút chỉ đạt 87%.

## Quyết định

Chuyển sang thuật toán batching:
- Gom tối đa 2 đơn cho một shipper nếu hai địa chỉ giao lệch hướng nhau dưới 30 độ tính từ dark store và cách nhau dưới 800 m.
- Đơn chờ tối đa 90 giây để tìm đơn ghép. Quá 90 giây thì gán đơn lẻ như cũ.
- Chỉ bật trong giờ cao điểm. Ngoài giờ cao điểm giữ nearest idle.

## Kết quả mô phỏng

Mô phỏng của Nga trên dữ liệu tháng 10: tỷ lệ giao đúng giờ tăng từ 87% lên khoảng 90%. Số km trung bình mỗi đơn giảm 18%.

## Hệ quả

- Không đủ để đạt mục tiêu 92%. Cần cải thiện thêm khâu đóng gói ở dark store.
- dispatch-service cần đọc thêm toạ độ giao hàng từ order-service qua event `order.confirmed` (đã có sẵn).
- Triển khai dần: thử ở dark store Cầu Giấy trước 2 tuần, rồi mới mở rộng.
