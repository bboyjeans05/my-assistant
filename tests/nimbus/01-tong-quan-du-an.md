# Nimbus Mart - Tổng quan dự án

*Trang Confluence của team Product, cập nhật lần cuối 20/11/2026 bởi Linh (Product Manager)*

## Nimbus Mart là gì

Nimbus Mart là app giao hàng tạp hóa trong 30 phút tại Hà Nội và TP.HCM. Hàng được lấy từ các "dark store" (kho nhỏ không mở cửa cho khách) đặt trong bán kính 2 km quanh khu dân cư.

## Mục tiêu năm 2027

- Tăng số đơn mỗi ngày từ 18.000 lên 40.000.
- Giữ tỷ lệ đơn giao đúng 30 phút trên 92% (hiện tại 87%).
- Mở thêm 25 dark store, nâng tổng số lên 60.
- Giảm tỷ lệ huỷ đơn do hết hàng từ 6% xuống dưới 3%.

## Khách hàng

- Khách hàng chính: hộ gia đình trẻ ở nội thành, đặt 2 đến 3 lần mỗi tuần.
- Giá trị đơn trung bình: 245.000 đồng.
- 70% đơn đặt trong khung 17h đến 21h.

## Nền tảng

- App mobile iOS và Android, viết bằng Flutter.
- Backend gồm nhiều service .NET 8 chạy trên Kubernetes (AWS EKS).
- Dữ liệu chính trên PostgreSQL, giao tiếp giữa các service qua Kafka.

## Đội ngũ

| Người | Vai trò |
|---|---|
| Linh | Product Manager, quyết định thứ tự ưu tiên tính năng |
| Minh | Backend lead, phụ trách dispatch-service và order-service |
| Hoà | Backend, phụ trách payment-service |
| Phúc | Mobile lead (Flutter) |
| Trang | QA lead |
| Quân | DevOps, quản lý hạ tầng EKS và pipeline CI/CD |
| Nga | Data analyst, làm báo cáo KPI giao hàng |

Tech lead mới sẽ tham gia từ 24/11/2026 để thay anh Tuấn (đã chuyển sang dự án khác).

## Lộ trình quý 1/2027

1. Thuật toán dispatch mới để tăng tỷ lệ giao đúng giờ.
2. Thanh toán qua ví MoMo và ZaloPay.
3. Tính năng "đặt lịch giao" theo khung giờ.
