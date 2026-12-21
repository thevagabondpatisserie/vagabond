# Bộ tin vận hành: Kế toán trưởng

Đề xuất 21/12/2026, đọc trên main ce9acad (v922). Chưa code, chờ anh chọn. Cùng khuôn anh đã duyệt cho Sales: gửi Zalo riêng tới đúng người giữ việc, mỗi tin một link mở thẳng đúng hồ sơ, nút cần bấm nằm đầu màn, mỗi loại tin có một tin ví dụ.

## Tóm tắt cho anh

- **Chỗ hở lớn nhất:** Hồ sơ thanh toán nhà cung cấp làm trên app (màn Hồ sơ thanh toán) **không gửi tin nào** ở mọi bước: Thu mua gửi kế toán, kế toán gửi giám đốc, giám đốc duyệt, bị từ chối, đã chuyển tiền. Kế toán và giám đốc chỉ biết khi tự mở app. Tin "Phiếu chi chờ duyệt" đang có chỉ chạy cho phiếu chi APP lập trên Desk; link Desk được đổi sang màn Thanh toán chung, không mở đúng phiếu.
- **Link chưa mở đúng hồ sơ:** gần như mọi tin kế toán mở màn chung (Hồ sơ thanh toán, Thanh toán nội bộ, Hoàn tiền, Đề xuất món, Công thức, Hợp đồng...) hoặc không có link. Màn kế toán chưa có kiểu link `?mo=<mã>` như phiếu kho, thiết bị, ứng viên đã có.
- **Gửi chưa đúng người:** Zalo riêng hiện gửi MỌI tin của bộ phận cho MỌI người phòng Kế toán (như tin nối Zalo kế toán anh chụp 21/12). Có tin "đã xong" lẽ ra phải tới người lập (Thu mua, người đề nghị chi) thì lại tới kế toán.
- **Em đề xuất:** 22 tin chia 5 nhóm (mục 3), trọng tâm là lúc đổi trạng thái và lúc có hồ sơ cần duyệt. Đường "gửi đúng người" và "mở đúng phiếu, nút lên đầu" làm chung một lần với bộ tin Sales.

## 1. Đang có gì (đọc trong mã, chưa đối chiếu số tin thật trên site)

| Tin đang có | Gửi ai | Link hiện tại | Vấn đề |
|---|---|---|---|
| Phiếu chi APP đổi bước (chờ giám đốc, đã duyệt, trả lại, đã chi) | Cả phòng Kế toán, Ban giám đốc | Desk `/app/payment-entry/...`, máy đổi sang màn Thanh toán chung | Không mở đúng phiếu; chỉ chạy cho phiếu đi đường Desk |
| Hồ sơ thanh toán trên app | Không ai | Không có | **Không có tin ở bước nào** |
| Đề nghị chi chuyển bước, bị trả lại | Cả phòng Kế toán | Màn Thanh toán nội bộ (chung) | Người duyệt kế tiếp và người lập không được báo riêng |
| Đề nghị chi đã chi | Kế toán (vào nhật ký 22:00) | Màn chung | Người lập mới là người cần biết tiền đã đi |
| Phiếu trả trước chờ kiểm, khoản trả trước ngoài ERP | Kế toán | Hồ sơ thanh toán / Công nợ phải trả (chung) | Không mở đúng phiếu |
| Hoàn tiền khách chờ chi (hoàn tiền, hoàn cọc, đơn web quầy từ chối) | Kế toán | `/hoan-tien`, `/bep`, không có link | Ba đường, ba kiểu link, không mở đúng yêu cầu |
| Đề xuất món mới, đề xuất công thức chờ tạo mã | Kế toán | Màn chung | Không mở đúng phiếu |
| Giá hợp đồng sỉ dưới sàn chờ duyệt | Kế toán | Không có link | Không biết bấm vào đâu |
| Kiểm quỹ lệch quá 2 triệu, tệp đối soát tải tay, lô chi | Giám đốc | Màn chung hoặc không | GĐ duyệt xong kế toán không được báo lại |
| Dự chi đợt 10, 20 đã soạn | Thu mua (mã `tm_du_chi`; chủ đề ghi `kho` chỉ ảnh hưởng nhóm cũ lọc theo chủ đề) | Màn chung | Bước kế toán soát, GĐ duyệt đợt không có tin |
| Tiền vào, ra chưa gắn chứng từ, nộp NH chưa khớp, đối soát (gộp 09:00) | Kế toán | Màn chung | Mỗi dòng không bấm được vào đúng giao dịch |
| Cảnh báo hoá đơn (kẹt ghi sổ, HĐĐT sót, giữ ngày cũ, trùng) | Kế toán | Có tin không link, tin trùng mở Doanh số | Không mở đúng danh sách đơn cần xử |
| Khách trả OnePay, quầy cà thẻ cho phiếu đòi nợ | Kế toán | Không có link | Trả dư cần hoàn mà không có nút |

## 2. Gửi tới đúng người, link mở đúng hồ sơ và đúng nút

Gửi qua Zalo riêng (màn Cài đặt > Nhận tin việc qua Zalo, đã có). Không tích nhóm.

Ai là "người giữ việc":
- Hồ sơ đã có người đụng: gửi đúng người đó. Ví dụ giám đốc duyệt xong thì tin "chờ chuyển tiền" tới đúng kế toán đã kiểm hồ sơ đó; bị từ chối thì tới đúng người lập.
- Hồ sơ mới chưa ai nhận: gửi người giữ mảng. Em đề xuất thêm 4 ô chọn người trong Cài đặt kế toán: **Công nợ nhà cung cấp**, **Tiền và đối soát**, **Hoá đơn bán ra**, **Giá sỉ** (món mới, công thức thuộc Kế toán giá thành). Ô trống thì gửi mọi người phòng Kế toán như hiện nay.
- Quá hạn chưa ai bấm: theo luật nhắc anh chốt 14/12. Tới hạn nhắc người giữ, quá 1 ngày lên kế toán trưởng, quá 3 ngày lên giám đốc.
- Bản tin (B) mỗi người tự tắt được.

Link: `https://app.thevagabondpatisserie.com/<màn>?mo=<mã hồ sơ>`. Mở ra là đúng hồ sơ, nút của bước hiện tại nằm trên cùng. Tin gộp nhiều dòng mở danh sách đúng những dòng đó (`?ds=...`), mỗi dòng có nút riêng. Mở link chỉ để xem, không tự duyệt. Hồ sơ đã sang bước khác thì màn nói rõ "Hồ sơ này đã được X duyệt lúc HH:MM", không hiện nút cũ.

## 3. Bộ tin đề xuất

### A. Hồ sơ thanh toán nhà cung cấp (đổi trạng thái)

| Mã | Tin | Khi nào | Gửi ai | Mở ra | Nút đầu màn |
|---|---|---|---|---|---|
| A1 | Hồ sơ chờ kế toán kiểm | Thu mua bấm Gửi | Người giữ mảng Công nợ | Đúng hồ sơ | Xác nhận hợp lệ, Trả lại, Xem hoá đơn |
| A2 | Hồ sơ chờ giám đốc duyệt | Kế toán bấm Xác nhận hợp lệ | Giám đốc | Đúng hồ sơ | Duyệt, Từ chối |
| A3 | Giám đốc đã duyệt, chờ chuyển tiền | GĐ bấm Duyệt | Kế toán đã kiểm hồ sơ | Đúng hồ sơ | Thêm vào lô chi, Đính uỷ nhiệm chi |
| A4 | Hồ sơ bị trả lại hoặc từ chối | Kế toán hoặc GĐ bấm | Người lập (Thu mua) | Đúng hồ sơ, lý do ở đầu | Sửa và gửi lại |
| A5 | Đã chuyển tiền, khớp sao kê | Máy khớp SePay | Người lập (Thu mua) | Đúng hồ sơ | Bản tin khi máy đã tự gửi thư báo nhà cung cấp; Việc cần làm kèm nút Gửi lại thư CHỈ khi thư chưa gửi hoặc gửi lỗi (`_tu_gui_thu_bao`) |
| A6 | Hồ sơ chờ quá hạn | Chờ kế toán hoặc GĐ quá 1 ngày, hoặc tới ngày đợt chi 10, 20 mà chưa duyệt | Bậc nhắc như mục 2 | Danh sách đúng các hồ sơ đó | Duyệt từng dòng |

Phiếu chi APP đi đường Desk dùng chung A2 tới A5, đổi link sang app.

### B. Chi nội bộ, hoàn tiền, trả trước (hồ sơ cần duyệt)

| Mã | Tin | Khi nào | Gửi ai | Mở ra | Nút đầu màn |
|---|---|---|---|---|---|
| B1 | Đề nghị chi chờ bạn duyệt | Phiếu sang bước duyệt kế tiếp | Đúng người duyệt bước đó (quản lý, kế toán, GĐ) | Đúng phiếu | Duyệt, Trả lại |
| B2 | Đề nghị chi bị trả lại | Người duyệt bấm Trả lại | Người lập | Đúng phiếu, lý do ở đầu | Sửa và gửi lại |
| B3 | Đề nghị chi đã chi | Khớp sao kê | Người lập (thay vì kế toán) | Đúng phiếu | Không cần nút |
| B4 | Yêu cầu hoàn tiền khách chờ chi (tiền tiệm chi) | Sales gửi, quầy từ chối đơn web đã trả, hoặc hoàn cọc mà cọc nằm ở tài khoản công ty | Người giữ mảng Tiền | Đúng yêu cầu | Đính uỷ nhiệm chi, Xác nhận đã hoàn |
| B4b | Hoàn cọc từ tài khoản cá nhân giám đốc đã chuyển, chờ ghi sổ | Giám đốc bấm Đã chuyển trả (D4) | Người giữ mảng Tiền | Đúng phiếu hoàn cọc | Ghi sổ (máy tự ghi được thì chỉ là bản tin, như `kt_hoan_coc_xong` hiện nay) |
| B5 | Phiếu trả trước nhà cung cấp chờ kiểm | Thu mua gửi | Người giữ mảng Công nợ | Đúng phiếu | Xác nhận hợp lệ, Trả lại |
| B6 | Kiểm quỹ lệch quá 2 triệu chờ GĐ | Kế toán lưu kiểm quỹ | Giám đốc | Đúng phiếu kiểm quỹ | Duyệt, Yêu cầu kiểm lại |
| B7 | GĐ đã duyệt hoặc trả lại kiểm quỹ, tệp đối soát tải tay | GĐ bấm | Người lập phiếu đó | Đúng phiếu | Không cần nút |
| B8 | Đợt dự chi 10, 20 chờ soát, chờ duyệt | Thu mua gửi đợt, kế toán soát xong | Kế toán, rồi GĐ | Đúng đợt | Soát xong, Duyệt cả đợt |

### C. Giá sỉ cần kế toán duyệt

Đề xuất món mới, đề xuất công thức, nhật ký kho kèm giá vốn, dữ liệu hao hụt chuyển sang bộ Kế toán giá thành (03-ke-toan-gia-thanh.md).

| Mã | Tin | Khi nào | Gửi ai | Mở ra | Nút đầu màn |
|---|---|---|---|---|---|
| C1 | Giá hợp đồng sỉ dưới sàn chờ duyệt | Sales gửi | Người giữ mảng Danh mục | Đúng hợp đồng, dòng dưới sàn tô đỏ | Duyệt giá, Trả lại |
| C2 | Kết quả duyệt gửi người đề xuất | Kế toán bấm | Người gửi phiếu (Sales, Bếp, Marketing) | Đúng phiếu | Không cần nút (tin này đã có cho món mới, thêm cho giá sỉ) |

### D. Tiền và đối soát (giữ giờ gộp 09:00, cảnh báo đi ngay)

| Mã | Tin | Khi nào | Gửi ai | Mở ra | Nút đầu màn |
|---|---|---|---|---|---|
| D1 | Việc tiền buổi sáng (gộp) | 09:00: tiền vào, ra chưa gắn chứng từ, nộp NH chưa khớp, đối tác chưa chuyển, giao dịch thiếu đơn, bill lệch | Người giữ mảng Tiền | Mỗi dòng mở đúng giao dịch, danh sách đúng các dòng đó | Gắn chứng từ, Tạo bút toán |
| D2 | Tiền về lệch số đối tác báo, phí cao hơn hợp đồng | Ngay | Người giữ mảng Tiền | Đúng đợt đối soát | Ghi nhận chênh lệch, Hỏi đối tác |
| D3 | Thư giả danh đối tác bị chặn | Ngay | Người giữ mảng Tiền | Đúng thư | Không cần nút |
| D4 | Khách trả OnePay, quầy cà thẻ phiếu đòi nợ | Ngay, máy đã ghi phiếu thu | Người giữ mảng Tiền | Đúng phiếu thu hoặc phiếu đòi nợ | Tạo hoàn tiền (khi trả dư) |
| D5 | Thư đối soát chưa về | 12:30, nhắc 18:30 | Người giữ mảng Tiền | Đúng đối tác | Tải tay tệp đối soát |

### E. Hoá đơn bán ra (cảnh báo khẩn)

| Mã | Tin | Khi nào | Gửi ai | Mở ra | Nút đầu màn |
|---|---|---|---|---|---|
| E1 | Kẹt ghi sổ cuối ngày | 20, 45 phút sau giờ chạy, 07:30 | Người giữ mảng Hoá đơn | Danh sách đơn kẹt theo lý do | Ghi sổ lại, Sửa thông tin hoá đơn |
| E2 | Đã ghi sổ chưa xuất hoá đơn điện tử | 23:55 | Người giữ mảng Hoá đơn | Đúng các tờ còn sót | Xuất lại |
| E3 | Hoá đơn ngày cũ bị giữ | Khi chuỗi cuối ngày giữ | Người giữ mảng Hoá đơn | Đúng ngày cũ còn nợ đối soát | Mở đối soát ngày đó |
| E4 | Đơn có hoá đơn trùng | 02:00 | Người giữ mảng Hoá đơn | Đúng các đơn trùng (thay vì Doanh số) | Không tự huỷ: liệt kê để kế toán xử |
| E5 | Hoá đơn đầu vào tắc nhịp, trùng | 08:25, gộp vào D1 | Người giữ mảng Công nợ | Đúng hoá đơn mua | Dựng lại chứng từ |

### F. Bản tin (giữ như hiện nay, chỉ đổi người nhận và link)

Phiếu chi đã chi trong ngày (22:00), hợp đồng vừa điều chỉnh. Nhật ký kho kèm giá vốn và dữ liệu hao hụt chuyển sang Kế toán giá thành. Mỗi người tự tắt được.

Không làm: tin đính chính "đã xử lý xong" cho cảnh báo (anh dặn 10/11), tin số tiền đơn khách cho người ngoài kế toán.

## 4. Tin mẫu từng loại (dữ liệu giả)

Khuôn giống tin đang chạy. Tin kế toán, giám đốc được mang số tiền (luật v613); tin gửi Thu mua, Sales cũng ghi số vì chính họ lập hồ sơ.

**A1** (gửi người giữ mảng Công nợ)
```
✅ VIỆC CẦN LÀM: Hồ sơ thanh toán APP-261221-000031 chờ kế toán kiểm
- Nhà cung cấp Mẫu A, 3 hoá đơn, 12.450.000 đ
- Thu mua gửi lúc 10:15, trả trong đợt 20/12
Hạn: 17:00 hôm nay
Mở hồ sơ: https://app.thevagabondpatisserie.com/ho-so-thanh-toan?mo=APP-261221-000031
```
(Nút: Xác nhận hợp lệ, Trả lại, Xem hoá đơn.)

**A2** (gửi giám đốc)
```
✅ VIỆC CẦN LÀM: Hồ sơ APP-261221-000031 chờ giám đốc duyệt
- Nhà cung cấp Mẫu A, 12.450.000 đ, 3 hoá đơn
- Kế toán Mẫu B đã kiểm hợp lệ lúc 11:02
Mở hồ sơ: https://app.thevagabondpatisserie.com/ho-so-thanh-toan?mo=APP-261221-000031
```
(Nút: Duyệt, Từ chối.)

**A3** (gửi đúng kế toán đã kiểm)
```
✅ VIỆC CẦN LÀM: Hồ sơ APP-261221-000031 giám đốc đã duyệt, chờ chuyển tiền
- Nhà cung cấp Mẫu A, 12.450.000 đ
- Giám đốc duyệt lúc 14:20
Mở hồ sơ: https://app.thevagabondpatisserie.com/ho-so-thanh-toan?mo=APP-261221-000031
```
(Nút: Thêm vào lô chi, Đính uỷ nhiệm chi.)

**A4** (gửi người lập)
```
✅ VIỆC CẦN LÀM: Hồ sơ APP-261221-000031 bị trả lại
- Kế toán Mẫu B ghi: hoá đơn 0001234 thiếu chữ ký cơ quan thuế
- Sửa xong bấm Gửi lại
Mở hồ sơ: https://app.thevagabondpatisserie.com/ho-so-thanh-toan?mo=APP-261221-000031
```

**A5** (gửi người lập; máy đã tự gửi thư)
```
📊 BẢN TIN: Hồ sơ APP-261221-000031 đã chuyển tiền
- 12.450.000 đ cho nhà cung cấp Mẫu A, sao kê khớp lúc 15:05
- Thư báo thanh toán đã tự gửi tới nhà cung cấp lúc 15:06
Mở hồ sơ: https://app.thevagabondpatisserie.com/ho-so-thanh-toan?mo=APP-261221-000031
```
Khi thư gửi lỗi hoặc nhà cung cấp chưa có email thì đổi thành ✅ VIỆC CẦN LÀM, ghi lý do lỗi, nút Gửi lại thư.

**A6** (quá hạn, gửi kế toán trưởng)
```
🚨 CẢNH BÁO: 2 hồ sơ thanh toán chờ kế toán kiểm quá 1 ngày
- APP-261219-000027, nhà cung cấp Mẫu C, 4.200.000 đ, chờ từ 19/12
- APP-261219-000028, nhà cung cấp Mẫu D, 8.900.000 đ, chờ từ 19/12
Mở: https://app.thevagabondpatisserie.com/ho-so-thanh-toan?ds=APP-261219-000027,APP-261219-000028
```

**B1** (gửi đúng người duyệt bước kế tiếp)
```
✅ VIỆC CẦN LÀM: Đề nghị chi TTNB-26-12-00045 chờ bạn duyệt
- 1.850.000 đ, mua dụng cụ vệ sinh tủ đông
- Người lập: Mẫu E (Kho), gửi lúc 09:40
Mở phiếu: https://app.thevagabondpatisserie.com/danh-sach-thanh-toan-noi-bo?mo=TTNB-26-12-00045
```
(Nút: Duyệt, Trả lại.)

**B2** (gửi người lập)
```
✅ VIỆC CẦN LÀM: Đề nghị chi TTNB-26-12-00045 bị trả lại
- Kế toán Mẫu B ghi: thiếu ảnh hoá đơn mua
Mở phiếu: https://app.thevagabondpatisserie.com/danh-sach-thanh-toan-noi-bo?mo=TTNB-26-12-00045
```

**B3** (gửi người lập)
```
📊 BẢN TIN: Đề nghị chi TTNB-26-12-00045 đã chi
- 1.850.000 đ, sao kê khớp lúc 16:10
Mở phiếu: https://app.thevagabondpatisserie.com/danh-sach-thanh-toan-noi-bo?mo=TTNB-26-12-00045
```

**B4**
```
✅ VIỆC CẦN LÀM: Hoàn tiền khách HT-2026-00112 chờ chi
- 650.000 đ, đơn VGB2612W0088, khách huỷ trước giờ làm bánh
- Sales Mẫu F gửi lúc 13:30
Hạn: trong ngày
Mở yêu cầu: https://app.thevagabondpatisserie.com/hoan-tien?mo=HT-2026-00112
```
(Nút: Đính uỷ nhiệm chi, Xác nhận đã hoàn.)

**B4b**
```
📊 BẢN TIN: Giám đốc đã chuyển trả cọc HC-26-12-0006, đã ghi sổ
- 1.500.000 đ từ tài khoản cá nhân giám đốc, đơn VGB2612T0012
Mở phiếu: https://app.thevagabondpatisserie.com/hoan-coc?mo=HC-26-12-0006
```

**B5**
```
✅ VIỆC CẦN LÀM: Phiếu trả trước APP-261221-000033 chờ kế toán kiểm
- Nhà cung cấp Mẫu G, 5.000.000 đ, trả trước đơn mua PO-26-12-0102
Mở phiếu: https://app.thevagabondpatisserie.com/ho-so-thanh-toan?mo=APP-261221-000033
```

**B6** (gửi giám đốc)
```
✅ VIỆC CẦN LÀM: Kiểm quỹ tiền mặt lệch 2.300.000 đ chờ giám đốc duyệt
- Máy 18.500.000 đ, đếm 16.200.000 đ
- Kế toán ghi lý do: phiếu chi tạm ứng chưa nhập
Mở phiếu: https://app.thevagabondpatisserie.com/quy-tien-mat-cong-ty?mo=KQ-26-12-0007
```
(Nút: Duyệt, Yêu cầu kiểm lại.)

**B7** (gửi người lập)
```
📊 BẢN TIN: Giám đốc đã duyệt kiểm quỹ KQ-26-12-0007
- Duyệt lúc 20:15, ghi chú: bổ sung phiếu tạm ứng trong ngày mai
Mở phiếu: https://app.thevagabondpatisserie.com/quy-tien-mat-cong-ty?mo=KQ-26-12-0007
```

**B8**
```
✅ VIỆC CẦN LÀM: Đợt dự chi 20/12 chờ kế toán soát
- 14 nhà cung cấp, tổng 186.400.000 đ
- Thu mua gửi lúc 16:00
Hạn: 17:00 ngày 19/12
Mở đợt: https://app.thevagabondpatisserie.com/du-chi-cong-no?mo=DC-26-12-02
```

**C1**
```
✅ VIỆC CẦN LÀM: Giá hợp đồng sỉ dưới sàn chờ duyệt
- Quán Mẫu I, 2 món dưới sàn (croissant thấp hơn sàn 4.000 đ)
- Sales Mẫu F gửi lúc 11:20
Mở hợp đồng: https://app.thevagabondpatisserie.com/hop-dong?mo=HD-SI-26-0012
```
(Nút: Duyệt giá, Trả lại.)

**C2** (gửi Sales)
```
📊 BẢN TIN: Giá hợp đồng sỉ HD-SI-26-0012 đã được duyệt
- Kế toán Mẫu B duyệt lúc 14:00, áp từ đơn sau
Mở hợp đồng: https://app.thevagabondpatisserie.com/hop-dong?mo=HD-SI-26-0012
```

**D1** (09:00, gộp)
```
✅ VIỆC CẦN LÀM: Việc tiền sáng 21/12 (6 việc)
- 3 khoản tiền vào chưa gắn chứng từ, lớn nhất 4.800.000 đ
- 1 khoản tiền ra chưa có chứng từ: 2.150.000 đ
- 1 phiếu nộp tiền mặt chưa thấy về: 10.000.000 đ, nộp 18/12
- 1 bill thẻ lệch báo cáo Shinhan
Mở: https://app.thevagabondpatisserie.com/sao-ke-chua-co-chung-tu?ds=sang-2026-12-21
```
(Mở ra mỗi dòng có nút Gắn chứng từ hoặc Tạo bút toán.)

**D2**
```
🚨 CẢNH BÁO: Tiền về lệch số đối tác báo chuyển
- Đối tác Mẫu J báo 12.300.000 đ, ngân hàng nhận 12.180.000 đ
- Lệch 120.000 đ, đợt 20/12
Mở đợt: https://app.thevagabondpatisserie.com/doi-soat?mo=DS-26-12-0041
```

**D3**
```
🚨 CẢNH BÁO: Thư tự xưng đối tác Mẫu J bị chặn
- Không có chữ ký số đúng tên miền, máy không nhận số liệu
Mở thư: https://app.thevagabondpatisserie.com/doi-soat?mo=THU-26-12-0210
```

**D4**
```
📊 BẢN TIN: Khách trả thẻ OnePay cho phiếu đề nghị thanh toán DNTT-26-12-0033
- Đã ghi phiếu thu 3.200.000 đ, trả dư 200.000 đ cần hoàn
Mở phiếu: https://app.thevagabondpatisserie.com/cong-no-phai-thu?mo=DNTT-26-12-0033
```
(Nút: Tạo hoàn tiền 200.000 đ.)

**D5**
```
✅ VIỆC CẦN LÀM: Thư đối soát Mẫu J ngày 20/12 chưa về
- Dự kiến về trước 12:00, nhắc lại 18:30 nếu vẫn chưa có
Mở: https://app.thevagabondpatisserie.com/doi-soat?mo=DT-MAU-J
```
(Nút: Tải tay tệp đối soát.)

**E1**
```
🚨 CẢNH BÁO: 4 đơn ngày 20/12 kẹt ghi sổ (lúc 00:45)
- 2 đơn thiếu mã số thuế khách lấy hoá đơn
- 1 đơn chưa thấy tiền chuyển khoản
- 1 đơn món chưa có giá vốn
Mở: https://app.thevagabondpatisserie.com/don-con-treo?ngay=2026-12-20
```
(Mở ra nhóm theo lý do, mỗi dòng có nút Sửa thông tin hoá đơn hoặc Ghi sổ lại.)

**E2**
```
🚨 CẢNH BÁO: 3 tờ đã ghi sổ ngày 21/12 chưa có hoá đơn điện tử
Mở: https://app.thevagabondpatisserie.com/cai-dat-cuoi-ngay?ds=hddt-sot-2026-12-21
```
(Nút: Xuất lại.)

**E3**
```
🚨 CẢNH BÁO: Hoá đơn ngày 18/12 bị giữ, chưa phát hành
- Còn 2 giao dịch đối tác ngày 18/12 chưa đối soát
Mở: https://app.thevagabondpatisserie.com/doi-soat?ngay=2026-12-18
```

**E4**
```
🚨 CẢNH BÁO: 1 đơn có hai hoá đơn bán hàng (doanh thu tính đôi)
- Đơn VGB2612D0051: 2 hoá đơn cùng ngày 20/12
Mở: https://app.thevagabondpatisserie.com/doanh-so?trung=2026-12-20
```
(Không có nút huỷ tự động: kế toán tự xử theo luật không sửa chứng từ đã ghi sổ.)

**E5** (gộp vào D1 lúc 09:00 nếu anh đồng ý)
```
✅ VIỆC CẦN LÀM: 2 hoá đơn mua vào chưa dựng được chứng từ
- Nhà cung cấp Mẫu K, hoá đơn 0005678: chưa khớp đơn mua
- Nhà cung cấp Mẫu L, hoá đơn 0009012: trùng chứng từ
Mở: https://app.thevagabondpatisserie.com/hoa-don-mua?ds=0005678,0009012
```

Ghi chú: mã chứng từ, đường màn trong mẫu (DXM, KQ, DC, DS...) là dạng dự kiến để anh hình dung, lúc code sẽ theo mã thật của từng doctype.

## 5. Cách làm và thứ tự

- Một PR, làm chung với PR bộ tin Sales phần "gửi đúng người" (hàm gửi nhận thêm người giữ việc) và "mở đúng phiếu" (`?mo=` cho từng màn, nút của bước hiện tại lên đầu). Làm một lần, hai bộ phận dùng chung.
- Phần riêng kế toán: tin A1 tới A6 cho Hồ sơ thanh toán (hiện chưa có), đổi link Desk sang app, đổi người nhận các tin "đã chi", "đã duyệt" về người lập, 4 ô người giữ mảng, `?mo=` cho 7 màn: Hồ sơ thanh toán, Thanh toán nội bộ, Hoàn tiền, Quỹ tiền mặt, Dự chi, Hợp đồng, Đối soát.
- Không đổi tin nào đang gửi cho nhóm Zalo cũ khi chưa ai nối riêng.
- Sau deploy: sổ tay mục "Tin việc kế toán qua Zalo riêng", bản tin cho Kế toán (chọn người giữ 4 mảng), Thu mua và người hay lập đề nghị chi (nối Zalo riêng nếu chưa nối).

## Anh cần chọn

1. Người nhận hồ sơ mới: 4 ô người giữ mảng trong Cài đặt (em đề xuất), hay gửi mọi người phòng Kế toán như nay.
2. Có làm luôn tin cho Thu mua, người lập đề nghị chi và giám đốc trong các bước của hồ sơ (A2, A4, A5, B1-B3, B6-B7) không. Em đề xuất có, vì đó là người giữ việc ở bước đó.
3. Bỏ hay thêm tin nào kế toán đang cần mà em chưa thấy.
