# Quy trình release backend

*Trang Confluence của team DevOps, người viết: Quân, cập nhật 15/11/2026*

## Lịch release

- Release định kỳ vào **thứ 5 hằng tuần, sau 22h**, khi lượng đơn thấp.
- Code freeze lúc 12h thứ 4. Sau giờ này chỉ merge bugfix đã được QA duyệt.
- QA chạy regression trọn ngày thứ 4 trên môi trường staging.

## Các bước

1. Mỗi service có một branch `release/YYYY-MM-DD` tạo từ `main`.
2. Pipeline GitLab CI build image, đẩy lên ECR, deploy lên staging.
3. Trang (QA lead) xác nhận regression đạt trên kênh #release.
4. Quân bấm deploy production bằng Argo CD, theo thứ tự: catalog, payment, order, dispatch, notification, api-gateway.
5. Theo dõi dashboard Grafana "Order funnel" trong 30 phút sau release.

## Hotfix

- Hotfix được deploy ngoài lịch nếu lỗi ảnh hưởng thanh toán hoặc làm đơn không tạo được.
- Người sửa lỗi nhắn trên #deploy, cần Quân hoặc tech lead duyệt.

## Rollback

- Argo CD giữ 5 phiên bản gần nhất, rollback bằng một lệnh.
- Migration database phải tương thích ngược để rollback không làm hỏng dữ liệu.

## On-call

- Lịch on-call xoay vòng theo tuần giữa Minh, Hoà và Quân.
- Cảnh báo đi qua PagerDuty. Người on-call phải phản hồi trong 15 phút.
