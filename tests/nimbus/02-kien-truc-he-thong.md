# Kiến trúc hệ thống Nimbus Mart

*Tài liệu kiến trúc do anh Tuấn (tech lead cũ) viết, tháng 9/2026*

## Các service chính

| Service | Việc làm | Owner | Lưu trữ |
|---|---|---|---|
| order-service | Tạo và quản lý đơn hàng | Minh | PostgreSQL `orders` |
| catalog-service | Danh mục sản phẩm và tồn kho theo từng dark store | Minh | PostgreSQL `catalog`, Redis cache |
| payment-service | Thu tiền qua thẻ, COD; sắp thêm MoMo, ZaloPay | Hoà | PostgreSQL `payments` |
| dispatch-service | Gán đơn cho shipper | Minh | PostgreSQL `dispatch`, Redis |
| notification-service | Gửi push và SMS cho khách | Phúc | không có DB riêng |
| api-gateway | Cổng vào duy nhất cho app mobile | Quân | không |

## Luồng đặt hàng

1. App gọi `api-gateway`, gateway chuyển sang `order-service` để tạo đơn ở trạng thái `PENDING_PAYMENT`.
2. `order-service` gọi `catalog-service` (HTTP, đồng bộ) để giữ hàng (reserve) trong dark store gần nhất.
3. `order-service` publish event `order.created` lên Kafka.
4. `payment-service` nhận `order.created`, thu tiền, rồi publish `payment.completed` hoặc `payment.failed`.
5. `order-service` nhận `payment.completed`, chuyển đơn sang `CONFIRMED` và publish `order.confirmed`.
6. `dispatch-service` nhận `order.confirmed` và gán shipper.
7. `notification-service` nhận `order.confirmed` và `shipper.assigned` để gửi push cho khách.

## Kafka

- Cluster Amazon MSK, 3 broker.
- Topic chính: `order.created`, `payment.completed`, `payment.failed`, `order.confirmed`, `shipper.assigned`.
- Mỗi topic 12 partition, giữ dữ liệu 7 ngày.

## Ghi chú

- `payment-service` gọi cổng thanh toán của bên thứ ba với timeout 30 giây và retry 2 lần.
- `dispatch-service` hiện dùng thuật toán "shipper rảnh gần nhất" (nearest idle).
- Tất cả service log ra Grafana Loki, metrics qua Prometheus.
