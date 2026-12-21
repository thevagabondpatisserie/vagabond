# Bộ thông báo cho Sales và link theo dõi shipper của tiệm

Đề xuất 21/12/2026, đọc trên main ce9acad (v922). Chưa code, chờ anh chọn.

## Tóm tắt cho anh

- Hiện Sales mới nhận tin khi có việc ở đầu đơn (đơn web, đặt bàn, sỉ, thiết kế riêng) và khi tài xế Ahamove huỷ. Phần giao hàng gần như im lặng: shipper bấm **Không giao được** thì không ai được báo, đơn trễ khung giờ không ai được báo, giao xong cũng không báo.
- Em đề xuất 13 tin cho Sales, chia theo nhịp một ngày giao hàng. Để nhóm không loãng (anh đã gom 138 loại xuống 34), tin "đã giao" và tổng kết đi dạng **gộp**, chỉ tin cần xử lý ngay mới đi từng đơn.
- Link theo dõi shipper của tiệm: **làm được**. Một link chung cho mọi đơn giao, kể cả đơn gọi Ahamove, GreenSM. Bản đồ vị trí shipper chạy được khi shipper để màn Chuyến của tôi mở; điện thoại khoá màn thì link vẫn hiện trạng thái và "còn mấy điểm nữa tới lượt anh/chị".
- Anh cần chọn: (1) làm link theo dõi mức nào, (2) bật sẵn những tin nào.

## 1. Đang có gì (đọc trong code)

Tin Zalo cho nhóm Bán hàng đã có: đơn web mới, đơn web đã trả, đơn web treo, đặt bàn, tiệc, thiết kế riêng, đơn sỉ, gọi món tại bàn, hoàn tiền xong, bánh có sẵn hôm nay, bánh ngày mai còn thiếu, tài xế Ahamove huỷ, tài xế GreenSM huỷ đơn của quầy, thông tin hoá đơn sai.

Tin gửi khách (Cài đặt trợ lý trả lời khách, đang tắt mặc định): xác nhận đơn, đã nhận tiền, đã gọi xe kèm link, tài xế huỷ, đã giao xong, bánh sẵn sàng tại cửa hàng. Chỉ áp cho đơn lên từ Chat tư vấn khách.

Chỗ hở trên màn Vận đơn:
- Shipper tiệm bấm **Nhận đơn** (đơn chuyển Đang giao): không có tin gì cho khách, không có link.
- Shipper bấm **Không giao được**: chỉ đổi trạng thái, không báo Sales.
- Đơn gọi GreenSM từ Vận đơn: tài xế huỷ không ai biết (chỉ Ahamove có báo huỷ).
- Đẩy trạng thái sang Pancake lỗi: chỉ ghi vào ghi chú đơn.
- Giao xong không có ảnh: không nhắc.

## 2. Bộ tin cho Sales (nội bộ, nhóm Zalo Bán hàng)

Kiểu tin theo bảng đã gom: **Việc cần làm** (có link bấm vào làm luôn), **Cảnh báo khẩn**, **Bản tin**.

### Trước ngày giao (chuẩn bị)

| Mã | Tin | Khi nào | Kiểu | Bật sẵn? |
|---|---|---|---|---|
| S1 | Đơn ngày mai thiếu thông tin giao | 17:00: đơn giao tận nơi ngày mai thiếu địa chỉ định vị được, khung giờ, số người nhận | Việc cần làm, gộp một tin | Có |
| S2 | Đơn ngày mai chưa thanh toán | 17:00: đơn chuyển khoản chưa thấy tiền về, cần gọi khách | Việc cần làm, gộp một tin | Có |
| S3 | Đơn hôm nay chưa xếp người giao | 07:30: đơn giao hôm nay chưa có shipper hoặc chưa gọi xe | Việc cần làm, gộp một tin | Có |

### Trong ngày giao (đang chạy)

| Mã | Tin | Khi nào | Kiểu | Bật sẵn? |
|---|---|---|---|---|
| S4 | Sắp tới giờ mà chưa có người giao | Còn 60 phút tới đầu khung giờ, vận đơn vẫn Chờ giao | Cảnh báo khẩn, từng đơn | Có |
| S5 | Đơn sắp trễ hoặc đã trễ khung giờ | Còn 15 phút hết khung giờ mà chưa Đã giao; kèm shipper đang giữ, còn mấy điểm trước | Cảnh báo khẩn, từng đơn | Có |
| S6 | Shipper báo Không giao được | Ngay khi bấm; kèm lý do, việc: gọi khách hẹn lại | Cảnh báo khẩn, từng đơn | Có |
| S7 | Tài xế hãng huỷ (mở rộng sang GreenSM) | Hãng báo huỷ, vận đơn về Chờ giao | Việc cần làm, từng đơn | Có (gộp vào tin Ahamove đang có) |
| S8 | Gọi xe 15 phút chưa có tài xế nhận | Ahamove, GreenSM còn đang tìm tài xế | Việc cần làm, từng đơn | Có |
| S9 | Khách tự lấy quá giờ chưa tới | Bánh đã ra quầy, quá khung giờ 60 phút | Việc cần làm, gộp | Có |
| S10 | Đã giao xong | Shipper hoặc quầy bấm Giao xong | Bản tin, **gộp 30 phút một tin** (mã đơn, khách, giờ giao, người giao, có ảnh hay chưa) | Tuỳ anh |
| S11 | Giao xong thiếu ảnh hoặc chưa đẩy được sang Pancake | Ngay sau Giao xong | Việc cần làm, gộp | Có |

### Cuối ngày

| Mã | Tin | Khi nào | Kiểu | Bật sẵn? |
|---|---|---|---|---|
| S12 | Tổng kết giao hàng hôm nay | 21:30: số đơn giao, đúng giờ, trễ, không giao được, đơn còn treo chưa bấm Đã giao | Bản tin, một tin | Có |
| S13 | Tiền thu hộ (COD) chưa nộp | 21:30: shipper còn giữ tiền COD chưa xác nhận nộp (đọc từ Đối soát COD đang có) | Việc cần làm, gộp theo shipper | Có |

Ghi chú:
- Theo luật anh đã chốt: tin không hiện số tiền đơn, chỉ ghi "có thu hộ, xem trên vận đơn"; link mở màn app, không mở Desk.
- Không làm tin đính chính kiểu "đơn trễ nay đã giao" (anh dặn 10/11). Đơn đã trễ rồi giao xong sẽ nằm trong S10 và S12.
- (Bỏ ý tích nhóm, xem mục 2b.)

## 2b. Gửi tới đúng người, link mở đúng đơn và đúng nút (anh chốt 21/12)

Gửi: qua Zalo riêng từng người, đúng màn Cài đặt > Nhận tin việc qua Zalo (đã có, nhân viên nối Zalo một lần). Không tích nhóm.
- Tin của một đơn gửi người đang giữ đơn đó: Sales lên đơn hoặc Sales phụ trách; đơn đã có shipper thì gửi cả shipper khi việc là của shipper.
- Đơn chưa có ai phụ trách: gửi Sales đang trong ca của điểm bán đó.
- Quá hạn chưa ai bấm: lên quản lý Sales (theo luật nhắc lại anh đã chốt 14/12).
- Bản tin (S10, S12) mỗi người tự tắt được trong màn Nhận tin việc qua Zalo.

Link: mỗi tin mở THẲNG đúng đơn, nút cần bấm nằm đầu màn. Tin gộp nhiều đơn mở danh sách đúng những đơn đó, mỗi dòng có nút riêng.

| Tin | Bấm link mở ra | Nút đầu màn |
|---|---|---|
| S1 thiếu thông tin giao | Danh sách đơn ngày mai thiếu thông tin, ô thiếu tô đỏ | Sửa địa chỉ, Chọn khung giờ, Gọi khách |
| S2 chưa thanh toán | Danh sách đơn ngày mai chưa thấy tiền | Gửi lại QR, Gọi khách |
| S3 chưa xếp người giao | Màn Vận đơn lọc đúng các đơn đó | Giao cho shipper, Gọi xe |
| S4 sắp tới giờ chưa có người giao | Đúng vận đơn | Giao cho shipper, Gọi xe |
| S5 sắp trễ, đã trễ | Đúng vận đơn, hiện shipper và còn mấy điểm | Gọi shipper, Gọi khách, Gửi khách tin báo trễ |
| S6 không giao được | Đúng vận đơn, lý do shipper ghi | Gọi xe lại, Đổi giờ giao, Gọi khách |
| S7 tài xế hãng huỷ | Đúng vận đơn | Gọi xe lại, Giao cho shipper tiệm |
| S8 gọi xe 15 phút chưa có tài xế | Đúng vận đơn | Đổi hãng xe, Giao cho shipper tiệm |
| S9 khách tự lấy quá giờ | Đúng đơn | Gọi khách, Gửi khách tin nhắc |
| S10 đã giao (gộp) | Danh sách đơn vừa giao, có ảnh | Không cần nút (bản tin) |
| S11 thiếu ảnh, chưa đẩy Pancake | Đúng vận đơn | Thêm ảnh giao, Đẩy lại Pancake |
| S12 tổng kết | Màn tổng kết giao hàng hôm nay | Không cần nút |
| S13 COD chưa nộp | Đối soát COD lọc đúng shipper | Xác nhận đã nộp |

Mẫu tin S6:

> VIỆC CẦN LÀM | Giao hàng. Đơn VGB2612D0042 không giao được: khách không nghe máy (shipper ghi 14:20). Khung giờ 14h - 16h.
> Mở đơn: https://app.thevagabondpatisserie.com/bep?vd=VD-2026-00042

Mở link là thẳng tới vận đơn đó, ba nút Gọi xe lại, Đổi giờ giao, Gọi khách nằm trên cùng. Link kiểu này đã có sẵn trong app (mã QR trên phiếu vận đơn dùng đúng đường này), em chỉ thêm phần đưa nút lên đầu theo lý do của tin.

Cùng luật này áp cho tin cũ: nhiều tin hiện mở màn chung (ví dụ tin Bếp kiểm lệnh sản xuất mở /san-xuat chứ không mở đúng các lệnh còn treo). Em đề xuất rà lại cả bảng 34 loại tin theo luật "một tin, một link tới đúng bản ghi và đúng nút", làm ở việc riêng.

## 3. Tin gửi khách thêm

| Mã | Tin | Khi nào |
|---|---|---|
| K1 | Shipper tiệm đang giao, kèm link theo dõi | Shipper tiệm bấm Nhận đơn hoặc Bắt đầu chuyến |
| K2 | Bánh sắp tới (tuỳ chọn) | Shipper vừa giao xong điểm trước, đơn này là điểm kế tiếp |
| K3 | Xin lỗi, hẹn lại giờ giao | Sales bấm sau khi gọi khách (không tự gửi, vì cần Sales nói chuyện trước) |

Tin "Đã gọi xe" đang có đổi sang dùng link của tiệm (mục 4), để khách luôn nhận một kiểu link dù tiệm giao hay hãng giao.

Giới hạn: tin tự gửi chỉ tới được khách nhắn qua Chat tư vấn khách (Facebook, Instagram trong 24 giờ, Zalo 7 ngày). Đơn lên trên Pancake thì máy không nhắn được: trên Vận đơn có nút **Sao chép link theo dõi** để Sales dán vào Pancake.

## 4. Link theo dõi shipper của tiệm

Dạng link (anh chốt 21/12): `delivery.thevagabondpatisserie.com/<mã ngẫu nhiên>`, tên miền riêng, không đi qua order. Ảnh vẽ trước: duyet-trang-delivery.jpg (4 trạng thái).

Tên miền mới cần anh làm hai bước một lần: thêm bản ghi DNS `delivery` trỏ về site, và thêm tên miền ở Frappe Cloud > site > Domains. App đã có sẵn chỗ định tuyến từng tên miền (app, erp, order), em thêm delivery vào đó. Khách mở không cần đăng nhập. Mã ngẫu nhiên dài nên không đoán được, link hết hạn 24 giờ sau khi giao.

Khách thấy:
- Mã đơn, các món (không có giá), khung giờ nhận.
- Các bước: Đã xác nhận, Bánh đã đóng hộp, Shipper đang giao, Đã giao (kèm ảnh giao).
- "Còn 2 điểm giao nữa là tới lượt anh/chị" (lấy từ thứ tự trong chuyến đã xếp).
- Nút Gọi tiệm (hotline), không lộ số riêng của shipper.
- Đơn gọi Ahamove, GreenSM: thêm nút "Xem tài xế trên Ahamove" mở link của hãng.

### Ba mức làm

| | A. Link trạng thái | B. A + bản đồ vị trí shipper (em đề xuất) | C. App riêng cho shipper |
|---|---|---|---|
| Khách thấy | Các bước + còn mấy điểm + ảnh giao | Thêm chấm vị trí shipper trên bản đồ, "cập nhật lúc 14:32" | Như B, vị trí liên tục |
| Shipper phải làm | Như hiện nay (Nhận đơn, Giao xong) | Để màn Chuyến của tôi mở trên giá đỡ điện thoại; app giữ màn sáng | Cài app, cấp quyền vị trí nền |
| Khi khoá màn | Không ảnh hưởng | Vị trí dừng, link tự quay về như A, ghi "vị trí gần nhất lúc ..." | Vẫn chạy |
| Riêng tư | Không có vị trí | Chỉ hiện bản đồ khi đơn này là điểm kế tiếp; trước đó chỉ hiện "còn N điểm" để khách không thấy shipper đi giao nhà khác; tắt vị trí khi chuyến xong | Như B |
| Công | 1 PR | 1 PR (gồm A) | Lớn, chưa đáng ở quy mô hiện tại |

Lý do không hứa vị trí liên tục với web app: iPhone dừng định vị của trang web khi khoá màn hoặc chuyển app. Mức B chấp nhận điều đó và luôn có phương án dự phòng là trạng thái + thứ tự điểm, nên khách không bao giờ thấy trang trống.

## 5. Cách làm và thứ tự

- Một PR gồm: link theo dõi (mức anh chọn), K1-K3, S1-S13. Tin mới cho khách mặc định tắt như các tin cũ; tin nội bộ gửi Zalo riêng người phụ trách đơn.
- Sau deploy: sổ tay mục "Link theo dõi đơn và tin giao hàng cho Sales", bản tin việc cần làm cho Sales (nối Zalo riêng nếu chưa nối) và shipper (để màn Chuyến của tôi mở khi chạy).

## Anh cần chọn

1. Link theo dõi: A, B (em đề xuất) hay chưa làm.
2. S10 "Đã giao xong" gộp 30 phút: gửi sẵn hay để mỗi người tự bật.
3. Có bỏ tin nào trong S1-S13, hoặc thêm tin nào Sales đang cần mà em chưa thấy.

## 6. Tin mẫu từng loại (dữ liệu giả)

Khuôn giống tin đang chạy: dòng đầu biểu tượng + loại tin + việc, các dòng gạch đầu, Hạn, Mở. Link là đường dự kiến, mở đúng đơn hoặc đúng danh sách.

### Tin cho Sales, shipper (Zalo riêng)

**S1** (17:00, gửi Sales phụ trách từng đơn)
```
✅ VIỆC CẦN LÀM: 3 đơn giao ngày mai 22/12 còn thiếu thông tin giao
- VGB2612D0042 (chị Lan): địa chỉ chưa định vị được
- VGB2612D0047 (anh Hùng): chưa chọn khung giờ
- VGB2612D0051 (chị Mai): thiếu số người nhận
Hạn: 19:00 hôm nay
Mở: https://app.thevagabondpatisserie.com/bep?ds=van-don-thieu&ngay=2026-12-22
```

**S2** (17:00)
```
✅ VIỆC CẦN LÀM: 2 đơn giao ngày mai chưa thấy tiền chuyển khoản
- VGB2612D0044 (chị Hoa), khung 9h - 11h
- VGB2612D0049 (anh Tuấn), khung 15h - 17h
Gửi lại mã QR hoặc gọi khách xác nhận.
Hạn: 20:00 hôm nay
Mở: https://app.thevagabondpatisserie.com/bep?ds=chua-tra&ngay=2026-12-22
```

**S3** (07:30, gửi Sales trong ca)
```
✅ VIỆC CẦN LÀM: 6 đơn giao hôm nay chưa có người giao
- Sớm nhất: VGB2612D0042, khung 9h - 11h, phường Bến Thành
- 5 đơn khác từ 11h tới 19h
Hạn: 08:30
Mở: https://app.thevagabondpatisserie.com/bep?ds=chua-giao-ai&ngay=2026-12-22
```

**S4**
```
🚨 CẢNH BÁO: Đơn VGB2612D0042 còn 60 phút tới giờ giao mà chưa có người giao
- Khung giờ 14h - 16h, giao phường Bến Thành
- Có thu hộ (COD), số tiền xem trên vận đơn
Mở đơn: https://app.thevagabondpatisserie.com/bep?vd=VD-2026-00042
```
(Mở ra có sẵn nút Giao cho shipper, Gọi xe.)

**S5**
```
🚨 CẢNH BÁO: Đơn VGB2612D0042 sắp trễ, còn 15 phút hết khung 14h - 16h
- Shipper Minh đang giữ, còn 2 điểm giao trước đơn này
- Vị trí shipper cập nhật lúc 15:41
Mở đơn: https://app.thevagabondpatisserie.com/bep?vd=VD-2026-00042
```
(Nút: Gọi shipper, Gọi khách, Gửi khách tin báo trễ.)

**S6**
```
🚨 CẢNH BÁO: Đơn VGB2612D0042 không giao được
- Shipper Minh ghi lúc 14:20: khách không nghe máy, đã gọi 3 lần
- Khung giờ 14h - 16h, bánh đang trên xe
Mở đơn: https://app.thevagabondpatisserie.com/bep?vd=VD-2026-00042
```
(Nút: Gọi khách, Đổi giờ giao, Gọi xe lại.)

**S7**
```
✅ VIỆC CẦN LÀM: Tài xế GreenSM huỷ đơn VGB2612D0042
- Huỷ lúc 13:52, vận đơn đã về Chờ giao
- Khung giờ 14h - 16h
Hạn: ngay
Mở đơn: https://app.thevagabondpatisserie.com/bep?vd=VD-2026-00042
```
(Nút: Gọi xe lại, Giao cho shipper tiệm.)

**S8**
```
✅ VIỆC CẦN LÀM: Gọi Ahamove 15 phút chưa có tài xế nhận đơn VGB2612D0042
- Gọi xe lúc 13:30, khung giờ 14h - 16h
Hạn: ngay
Mở đơn: https://app.thevagabondpatisserie.com/bep?vd=VD-2026-00042
```
(Nút: Đổi hãng xe, Giao cho shipper tiệm.)

**S9**
```
✅ VIỆC CẦN LÀM: 2 đơn khách tự lấy đã quá giờ hẹn 60 phút
- VGB2612D0045 (chị Ngọc), hẹn 10h - 11h tại The Vagabond Quận 1
- VGB2612D0050 (anh Bảo), hẹn 11h - 12h tại The Vagabond Quận 1
Hạn: 13:00
Mở: https://app.thevagabondpatisserie.com/bep?ds=cho-khach-lay
```
(Mỗi dòng có nút Gọi khách, Gửi khách tin nhắc.)

**S10** (gộp 30 phút)
```
📊 BẢN TIN: Đã giao 4 đơn (14:00 - 14:30)
- VGB2612D0042 (chị Lan), 14:31, Minh, có ảnh
- VGB2612D0043 (anh Khoa), 14:12, Ahamove, có ảnh
- VGB2612D0046 (chị Thảo), 14:20, Minh, chưa có ảnh
- VGB2612D0048 (anh Duy), 14:25, tại quầy Quận 1
Mở: https://app.thevagabondpatisserie.com/bep?ds=da-giao&ngay=2026-12-22
```

**S11**
```
✅ VIỆC CẦN LÀM: 1 đơn đã giao còn thiếu ảnh lúc giao
- VGB2612D0046 (chị Thảo), giao 14:20, shipper Minh
Hạn: 18:00 hôm nay
Mở đơn: https://app.thevagabondpatisserie.com/bep?vd=VD-2026-00046
```
(Gửi shipper giữ đơn. Nút: Thêm ảnh giao. Lỗi đẩy Pancake thì có nút Đẩy lại Pancake, gửi Sales.)

**S12** (21:30, gửi quản lý Sales)
```
📊 BẢN TIN: Giao hàng hôm nay 22/12
- 38 đơn giao: 33 đúng giờ, 3 trễ, 2 không giao được
- Shipper tiệm 21 đơn, Ahamove 12, GreenSM 5
- Còn 1 đơn chưa bấm Đã giao: VGB2612D0055
Mở: https://app.thevagabondpatisserie.com/bep?ds=tong-ket-giao&ngay=2026-12-22
```

**S13** (21:30, gửi từng shipper và quản lý Sales)
```
✅ VIỆC CẦN LÀM: Còn tiền thu hộ chưa nộp quầy
- Shipper Minh: 3 đơn thu hộ chưa xác nhận nộp
Số tiền xem trên màn Đối soát COD.
Hạn: trước khi ra ca hôm nay
Mở: https://app.thevagabondpatisserie.com/bep?ds=doi-soat-cod&shipper=minh
```

### Tin gửi khách (Chat tư vấn khách)

**K1** Shipper tiệm nhận đơn
```
Dạ bánh đơn VGB2612D0042 đã lên xe, shipper của tiệm đang giao tới chị ạ. Chị theo dõi đơn tại đây: https://delivery.thevagabondpatisserie.com/k7Qm2xPa. Shipper sẽ gọi chị khi tới nơi, chị để ý điện thoại giúp tiệm nha.
```

**Đã gọi xe** (tin đang có, đổi sang link của tiệm)
```
Dạ bánh đơn VGB2612D0042 đã có tài xế Ahamove nhận giao ạ. Chị theo dõi đơn tại đây: https://delivery.thevagabondpatisserie.com/k7Qm2xPa. Tài xế sẽ gọi chị khi tới nơi, chị để ý điện thoại giúp tiệm nha.
```

**K2** Bánh sắp tới
```
Dạ shipper vừa giao xong điểm trước, đơn của chị là điểm kế tiếp, khoảng 10 - 15 phút nữa tới ạ. Chị xem vị trí shipper tại đây: https://delivery.thevagabondpatisserie.com/k7Qm2xPa
```

**K3** Hẹn lại (Sales bấm sau khi gọi khách)
```
Dạ tiệm xin lỗi chị, shipper chưa liên lạc được nên chưa giao được bánh đơn VGB2612D0042. Tiệm hẹn giao lại lúc 17h - 18h hôm nay như chị đã đồng ý ạ. Chị theo dõi đơn tại đây: https://delivery.thevagabondpatisserie.com/k7Qm2xPa
```
