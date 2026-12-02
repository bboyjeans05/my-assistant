# Transcript: Incident review - Trừ tiền hai lần

*Ngày 27/11/2026, 15:00. Có mặt: Hoà, Minh, Quân, Linh, tech lead.*

**Hoà:** Em tổng kết: từ 18/11 đến 25/11 có 143 đơn bị trừ tiền hai lần, tổng khoảng 35 triệu đồng. Đã hoàn tiền hết cho khách. Nguyên nhân đúng như dự đoán: cổng thanh toán đối tác phản hồi chậm hơn 30 giây, mình timeout rồi retry, trong khi đối tác vẫn xử lý giao dịch đầu.

**Tech lead:** Đối tác có hỗ trợ idempotency key không?

**Hoà:** Có anh, em đã xác nhận trong tài liệu API của họ. Gửi header `Idempotency-Key` thì họ không xử lý trùng trong 24 giờ.

**Quân:** Em đề xuất tăng timeout lên 45 giây luôn, vì p99 của đối tác tuần này là 38 giây.

**Minh:** Tăng timeout thì order-service phải chờ lâu hơn, nhưng vì luồng thanh toán đi qua Kafka nên không chặn request của app. Ổn.

**Linh:** Chị cần cam kết là không lặp lại. Khi nào xong?

**Hoà:** Em làm idempotency key và tăng timeout trong release thứ 5 tuần này (4/12).

### Quyết định

- Dùng `Idempotency-Key` cho mọi lệnh thu tiền gửi tới đối tác, lấy theo mã đơn.
- Tăng timeout gọi cổng thanh toán từ 30 lên 45 giây, giữ retry 2 lần.
- Thêm cảnh báo khi một đơn có hơn 1 giao dịch thành công.

### Rủi ro còn lại

- Chưa có automation test cho luồng thanh toán, mọi thay đổi đều phải test tay.
- Chỉ có Hoà hiểu payment-service. Nếu Hoà nghỉ thì không ai xử lý được sự cố thanh toán.

### Việc cần làm

- Hoà: idempotency key và timeout, hạn 4/12.
- Quân: cảnh báo giao dịch trùng trên Grafana, hạn 5/12.
- Tech lead: tìm người thứ hai học payment-service để giảm rủi ro phụ thuộc một người.
