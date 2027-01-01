# Tin Zalo nội bộ: phân loại và tin Việc cần làm (v802)

Anh Việt 13/12/2026 (trả lời câu hỏi bài trợ lý lúc 13:02, mục 2 "Nhắc việc đã giao"): quy hoạch lại
tin Zalo nội bộ theo hướng dọn tin ngày 23/11, thêm loại "Việc cần làm" gắn với việc thật trong app.
Đọc một lần là biết ai làm, làm gì, ở đâu, trước mấy giờ, và có một link mở đúng chỗ làm.

Ghi chú nguồn: tệp đề xuất dọn tin 23/11 (danh-sach-tin-zalo-23-11-2026.md, "chờ anh trả lời 5 câu
mục D") KHÔNG tìm thấy trong repo, thư mục dự án và thư mục Drive lưu trữ Claude lúc làm PR này.
Tài liệu này dựng theo lời anh tóm tắt trong tin 13/12. Anh gửi lại tệp đó thì đối chiếu bổ sung.

## Gom 138 loại về 34 loại (v817, anh chốt 14/12/2026)

- Hộp Chọn tin nhận chỉ còn 34 loại, mỗi loại tách theo bộ phận (`<loại>_<bộ phận>`, ví dụ `v11_kho`).
  Danh mục ở `vagabond/tin_gop.py`, máy chọn nhóm theo `ma_tin in tin_nhan or GOP[ma_tin] in tin_nhan`.
  Bản vá v817 KHÔNG mở rộng tin nhóm đang nhận (rà trước phát hành #779, 15/12): nhóm tích đủ mọi mã nguồn
  của một loại thì đổi sang mã gom; tích một phần thì giữ nguyên các mã nguồn đó (`tin_gop.doi_tin_nhan`),
  hộp chọn hiện "Đang nhận một phần", bấm thì nhận cả loại. Mã lạ giữ nguyên để kiem_bo_loc báo.
- Tin gộp theo giờ (`tin_gop.GIO_GOM`, hàm `kenh_zalo.xa_tin_gom` mỗi 5 phút): kho 06:00, kế toán 09:00,
  yêu cầu mua 09:00 và 15:00, nhật ký kho, bếp, thu mua và "đã chi" 22:00, bản tin tối giám đốc 23:50.
  Tin con nằm ở trạng thái "Hoãn gom" tới giờ.
- Phiếu kho "đã xong" không còn báo từng phiếu (anh chốt điểm 1). Đơn web vẫn báo từng đơn (điểm 4).
- Bậc nhắc (điểm 2): tới hạn nhắc người làm, quá 1 ngày lên quản lý, quá 3 ngày lên giám đốc.
  Kiểm kê bậc hai 48 lên 72 giờ (bản vá nâng dòng đang 48); ứng viên quá 72 giờ báo Ban giám đốc.
  Tin ứng viên 72 giờ (`bgd_ung_vien_qua_han`, `kenh_zalo.CHI_KHI_TICH`) chỉ tới nhóm đã tích rõ mã tin hoặc `v18_bgd`;
  nhóm để trống Tin nhận không nhận, bản vá không tự tích. Không nhóm nào chọn thì không gửi Zalo, hồ sơ nằm ở màn Ứng viên.
  Tin chỉ có vị trí, thời gian chờ và đường mở hồ sơ, không họ tên, số điện thoại, email.
- Kế hoạch đầy đủ: /mnt/project-files/nhac-viec/ke-hoach-gom-tin-zalo-13-12-2026.md (thư mục dự án).

## Tắt nhật ký cuối ngày ở nhóm Zalo (v1382, anh Việt 01/01/2027)

- Nguyên văn: "Em hãy tắt hết mấy cái tin này đi chứ nó nhiều tin rối quá" (bản tin Nhật ký kho cuối ngày chia nhiều phần).
- 13 mã nguồn của loại b2 (`tin_gop.NHAT_KY`) không tới nhóm nào, chỉ vào chuông app của bộ phận (`VAN_VAO_CHUONG`).
  Nhóm để trống Tin nhận cũng không nhận (`kenh_zalo.CHI_KHI_TICH`). Nhóm tự tích lại thì nhận gộp 22:00 như cũ.
- Bản vá `v1381_tat_nhat_ky_nhom`: bỏ tích; nhóm chỉ có nhật ký thì tắt nhóm (để trống là nhận tất cả); tin đang giữ chờ 22:00 chuyển sang chuông.
- Người nối Zalo riêng không đổi. Ca chốt `thu_tat_nhat_ky_1381` (khung và bench).

## Rút 6 loại tin khỏi nhóm (v1071, anh Việt chọn 26/12/2026 "Rút 6 loại, giữ đơn web")

- Rút khỏi mọi nhóm: bàn đã chuyển khoản, đặt bàn đã xác nhận, đã huỷ (`tin_gop.RUT_KHOI_NHOM`). Kẹt ghi sổ, đơn chưa ghi sổ chỉ nhóm
  Kế toán (nhóm tích `c1_kt`) nhận (`tin_gop.CHI_KE_TOAN`). Bản vá v1071 tách mã gom thành các mã nguồn còn lại, không mở rộng tin nhóm nào.
- Yêu cầu sản xuất: nhóm chỉ nhận ngay khi tin tổng 20:30 không kịp nêu (`tin_kho.ycsx_bao_nhom`, `bao(..., vao_nhom=0)`).
- Tin trong `tin_gop.VAN_VAO_CHUONG` không nhóm nào nhận thì sổ tin có một dòng trạng thái "Trong app": không gửi Zalo, chỉ chuông đọc.
  Tin khác không nhóm nào tích thì vẫn im như trước.
- Phiếu nhập chờ đếm và hàng chuyển tới chưa nhận gom 10:00, 16:00. Bánh có sẵn nhiều nhất 2 tin mỗi ngày (09:00, 15:00).
- Đơn web mới vẫn báo từng đơn.

## Bốn nhóm tin

| Nhóm | Dùng khi | Người nhận | Câu chữ | Dừng khi |
|---|---|---|---|---|
| Việc cần làm | Có một người, một nhóm phải làm một việc cụ thể trên app | Nhóm bộ phận phải làm | `VIỆC CẦN LÀM \| Ở đâu. [Trước HH:MM ...,] động từ + việc.` rồi một dòng `Mở ...: link` | Việc xong theo nghiệp vụ (không phải mở link), đã huỷ, đổi người; máy đọc lại ngay trước khi gửi |
| Cảnh báo khẩn | Sai lệch cần can thiệp ngay (tiền, két, tồn âm, đơn treo) | Người có quyền xử lý | Giữ như hiện tại, không gộp, gửi cả trong giờ im | Khi điều kiện hết (nếu tin có hàm kiểm lại) |
| Bản tin chỉ để biết | Số liệu, việc đã xong, báo cáo định kỳ | Quản lý, Ban giám đốc | Ngắn, không giục ai làm gì | Không có (gửi một lần) |
| Lỗi kỹ thuật | Máy hỏng: email, hộp thư đối soát, tệp đọc lỗi | Người phụ trách kỹ thuật | Lỗi gì, ở đâu, cách xem log | Khi hết lỗi |

Luật tin Việc cần làm (đã chạy cho hai loại ở v802):
- Không có căn cứ thì không ghi hạn. Hạn chỉ lấy từ hạn của việc giao (Giao việc tự động).
- Một việc mở đúng việc, đúng bước. Nhiều việc mở màn Việc được nhắc với đúng tập đã báo
  (`/viec-duoc-nhac?loai=..&ds=..`), máy chủ lọc theo quyền người mở và trạng thái hiện tại.
- Không đưa về Desk hay trang chủ. Chưa đăng nhập thì đăng nhập xong quay lại đúng link.
- Mở link chỉ để xem: không tạo, không duyệt, không đánh dấu xong.
- Đường dẫn chỉ mang mã chứng từ nội bộ, không tên khách, số tiền, số điện thoại.
- Chống trùng theo loại việc, bước, tập việc, mốc nhắc và nhóm nhận. Mỗi việc nhắc một lần.
- Ngay trước khi gửi (kể cả gửi lại sau lỗi mạng, xả giờ im) máy đọc lại: chỉ nhắc phần chưa xong,
  đúng người hiện tại; xong hết thì bỏ tin.
- Không có nhóm nhận hay gửi lỗi: việc vẫn nằm trên app, lỗi ghi Error Log cho kỹ thuật.
- Một việc không vừa nhận tin Việc cần làm vừa nhận tin Cảnh báo.

## Mẫu tin trước và sau (dữ liệu giả)

Việc của ca, trước:
```
✅ VIỆC CẦN LÀM: Việc sắp tới hạn 21:45, Ca tối
- Lau tủ bánh (Người Mẫu A)
- Đổ rác (Người Mẫu B)
- Tắt đèn bảng hiệu
- Điểm làm: d1
Mở: https://app.vi-du.test/bep/cham-cong
```
Sau, nhiều việc:
```
VIỆC CẦN LÀM | Điểm Mẫu A, Ca tối. Trước 21:45 hôm nay, làm xong 3 việc của ca và bấm Đã xong trên app: Lau tủ bánh (Người Mẫu A), Đổ rác (Người Mẫu B), Tắt đèn bảng hiệu.
Mở danh sách việc để đánh dấu: https://app.vi-du.test/viec-duoc-nhac?loai=cv&ds=VC-26-12-00011,VC-26-12-00012,VC-26-12-00013
```
Sau, một việc:
```
VIỆC CẦN LÀM | Điểm Mẫu A, Ca tối. Trước 21:45 hôm nay, Người Mẫu A làm xong việc Lau tủ bánh và bấm Đã xong trên app.
Mở việc để đánh dấu: https://app.vi-du.test/viec-duoc-nhac?loai=cv&ds=VC-26-12-00011
```

Hàng chuyển kho chưa xác nhận, trước (mỗi phiếu một tin, link về Desk):
```
✅ VIỆC CẦN LÀM: Hàng chuyển tới chưa được xác nhận nhận
- Phiếu PDC-2026-00901: Kho Tổng sang Kho Mẫu A, ghi sổ lúc 08:00 13/12
- Kho Kho Mẫu A mở Hàng chuyển về kho tôi, đếm rồi bấm Xác nhận.
Mở: https://app.vi-du.test/app/stock-entry/PDC-2026-00901

✅ VIỆC CẦN LÀM: Hàng chuyển tới chưa được xác nhận nhận
- Phiếu PDC-2026-00902: Kho Tổng sang Kho Mẫu A, ghi sổ lúc 08:00 13/12
- Kho Kho Mẫu A mở Hàng chuyển về kho tôi, đếm rồi bấm Xác nhận.
Mở: https://app.vi-du.test/app/stock-entry/PDC-2026-00902

✅ VIỆC CẦN LÀM: Hàng chuyển tới chưa được xác nhận nhận
- Phiếu PDC-2026-00903: Kho Tổng sang Kho Mẫu A, ghi sổ lúc 08:00 13/12
- Kho Kho Mẫu A mở Hàng chuyển về kho tôi, đếm rồi bấm Xác nhận.
Mở: https://app.vi-du.test/app/stock-entry/PDC-2026-00903
```
Sau, một tin cho mỗi kho nhận (tối đa 8 phiếu một tin, không ghi hạn vì chưa có quy định giờ):
```
VIỆC CẦN LÀM | Kho Mẫu A. Đếm hàng và xác nhận số thực nhận cho 3 phiếu chuyển tới đã quá 2 giờ: PDC-2026-00901 (từ Kho Tổng), PDC-2026-00902 (từ Kho Tổng), PDC-2026-00903 (từ Kho Tổng).
Mở danh sách để đếm hàng: https://app.vi-du.test/viec-duoc-nhac?loai=dc&ds=PDC-2026-00901,PDC-2026-00902,PDC-2026-00903
```

## Phương án chờ anh chốt (CHƯA bật gì)

1. Nhịp nhắc lại 1, 3, 7 ngày cho việc còn mở: hiện mỗi việc chỉ nhắc một lần.
2. Mốc cắt lịch sử: việc, phiếu cũ hơn mốc thì không nhắc (hiện kho dùng cửa sổ 2 tới 48 giờ).
3. Giờ gửi bản tin cho quản lý (gộp các bản tin chỉ để biết vào một tin mỗi ngày).
4. Kênh mới cho Việc cần làm (ví dụ tin riêng từng người thay nhóm bộ phận).
5. Báo cáo gộp cho anh thay vì một tin mỗi việc xong: một tin cuối ngày "Việc đã giao: N xong,
   M trễ, K không làm được, link màn Công việc". Màn Công việc đã có chip Xong, Quá hạn, Không làm
   được cho người giao theo dõi trong app.

Không gỡ cảnh báo nào đang chạy. Lịch báo PR và các luồng Nhân sự đang làm giữ nguyên.

## Chuyển dần các tin còn lại

Sau v802 còn 77 tin loại Việc cần làm chờ chuyển mẫu. Thứ tự đề xuất theo nhóm (một PR mỗi nhóm):
1. Kho: phiếu nhập chờ đếm, kiểm kê chờ duyệt, phiếu huỷ chờ ghi sổ, yêu cầu điều chuyển treo.
2. Bếp: kế hoạch chưa chốt, lệnh chưa ghi nhận, yêu cầu sản xuất mới.
3. Kế toán, Ban giám đốc: phiếu chi chờ duyệt, tiền chưa gắn chứng từ, đề nghị chi.
4. Bán hàng: đơn web treo, đặt bàn chờ xác nhận, đơn thiết kế riêng.
5. Nhân sự còn lại: hồ sơ ứng viên quá hạn, kỳ công chưa khoá.

Mỗi tin khi chuyển cần: hàm kiểm lại (DIEU_KIEN), hàm soạn lại (SOAN_LAI), một loại tập trên màn
Việc được nhắc có lọc quyền, và ca kiểm theo vai.

## Bảng 138 loại tin hiện có

Sinh bằng `python3 cong_cu/bang_tin_zalo.py` (đọc danh mục kenh_zalo.TIN và dò mã nguồn).
"Kiểm lại trước khi gửi" là mã trong kenh_zalo.DIEU_KIEN. Cột Link mở dò tự động, ô "Chưa dò được"
phải đọc tay khi chuyển tin đó. Nhóm đề xuất lấy theo loại tin hiện tại (viec, canh_bao, thong_bao,
ban_tin) và tiền tố ht_; anh có thể đổi nhóm từng dòng.

| Mã | Bộ phận | Tin | Gửi khi | Nhóm đề xuất | Kiểm lại trước khi gửi | Link mở | Mẫu Việc cần làm |
|---|---|---|---|---|---|---|---|
| bgd_bao_cao_ngay | Ban giám đốc | Báo cáo cuối ngày (23:30) | 23:30 mỗi tối: doanh thu, giảm giá, sửa huỷ, điểm cần để ý. Nhóm nhận đừng đặt giờ im lúc 23:30. | Bản tin | Không | Chưa dò được, đọc tay | Không áp dụng |
| bgd_app_cho_duyet | Ban giám đốc | Phiếu chi chờ giám đốc duyệt | Kế toán đã kiểm phiếu chi trả nhà cung cấp, chờ giám đốc duyệt. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| bgd_brief_cho_duyet | Ban giám đốc | Thiết kế chờ giám đốc duyệt | Marketing đã duyệt bản thiết kế bao bì hoặc video, chờ giám đốc duyệt cuối. | Việc cần làm | brief_con_mo | app /brief-thiet-ke?mo= (đúng brief) | Gửi riêng đúng người (v949) |
| bgd_giam_gia_app | Ban giám đốc | Giảm giá Food App chờ giám đốc duyệt | Marketing gửi đợt giảm giá trên GrabFood, ShopeeFood: món, mức giảm, lãi còn lại. | Việc cần làm | giam_gia_app_con_mo | app /giam-gia-food-app?mo= (đúng đợt) | Gửi riêng đúng người (v958) |
| bgd_ke_hoach_cho_duyet | Ban giám đốc | Ngân sách marketing chờ giám đốc duyệt | Marketing lập kế hoạch có ngân sách, hoặc tăng ngân sách đã duyệt. | Việc cần làm | ke_hoach_mkt_con_mo | app /ke-hoach-marketing?mo= (đúng kế hoạch) | Gửi riêng đúng người (v954) |
| bgd_lo_chi | Ban giám đốc | Lô chi chờ duyệt lệnh trên MB | Kế toán bấm Gửi BGĐ trên lô chi đã duyệt: tổng tiền theo nhóm nhà cung cấp, chờ giám đốc duyệt lệnh trên MB. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| bgd_tien_cuoi_ngay | Ban giám đốc | Tiền cuối ngày (23:35) | 23:35 mỗi tối: số dư từng tài khoản, từng két, tiền vào ra trong ngày, khoản chi lớn nhất. | Bản tin | Không | app /tien-hien-co | Không áp dụng |
| bgd_ket_lech | Ban giám đốc | Két lệch tiền mặt khi chốt ca | Ngay khi chốt ca: tiền mặt lệch từ 50.000 đ, hoặc ca mở quá 24 giờ mới chốt. | Cảnh báo khẩn | Không | app /tien-hien-co | Không áp dụng |
| bgd_kiem_quy_lech | Ban giám đốc | Kiểm quỹ lệch quá 2 triệu, chờ giám đốc duyệt | Ngay khi kế toán kiểm quỹ tiền mặt công ty mà lệch quá 2.000.000 đ: số máy, số đếm, lý do. | Việc cần làm | Không | app /quy-tien-mat-cong-ty | Chờ chuyển |
| bgd_tien_tuan | Ban giám đốc | Bản tin tiền tuần (thứ Hai 08:00) | Thứ Hai 08:00: dòng tiền tuần trước, công nợ, phiếu chi chờ chuyển tiền, tiền khách gửi trước, dự báo 30 ngày. | Bản tin | Không | app /tong-quan-tai-chinh | Không áp dụng |
| bgd_diem_sang_tuan | Ban giám đốc | Điểm sáng trong tuần (thứ Sáu 08:00) | Doanh thu bảy ngày, bánh tăng mạnh, lời khách khen, đơn đã giao, việc đội làm được. | Bản tin | Không | app /hom-nay-giam-doc | Không áp dụng |
| bgd_lai_lo_thang | Ban giám đốc | Lãi lỗ tháng (ngày 05, 08:00) | Ngày 05 hằng tháng: doanh thu, giá vốn, chi phí, lãi ròng tháng trước, so với tháng liền trước. | Bản tin | Không | app /lai-lo-thang | Không áp dụng |
| bgd_ds_tai_tay | Ban giám đốc | Tệp đối soát tải tay chờ giám đốc duyệt | Ngay khi có người tải tay tệp đối soát, hoặc thư đối tác không chữ ký số đang chờ duyệt. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| bgd_kiem_ke_qua_han | Ban giám đốc | Phiếu kiểm kê chờ duyệt quá lâu (bậc 2) | Phiếu kiểm kê Chờ duyệt quá bậc hai (mặc định 48 giờ) mà quản lý kho chưa ghi sổ. | Việc cần làm | Không | Desk /app/phieu-kiem-ke (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| hd_ket_ghi_so | Hoá đơn, kế toán | Kẹt ghi sổ, kẹt hoá đơn cuối ngày | 20 và 45 phút sau giờ chạy cuối ngày, và 07:30 sáng hôm sau, còn đơn chưa ghi sổ. | Cảnh báo khẩn | Không | Chưa dò được, đọc tay | Không áp dụng |
| hd_don_chua_ghi_so | Hoá đơn, kế toán | Đơn chưa ghi sổ còn sót lúc 23:55 | 23:55 mỗi ngày, còn đơn bán chưa ghi sổ được. | Cảnh báo khẩn | Không | app /don-con-treo | Không áp dụng |
| hd_hddt_sot | Hoá đơn, kế toán | Đã ghi sổ mà chưa xuất hoá đơn điện tử | 23:55 mỗi ngày, còn tờ đã ghi sổ mà chưa có hoá đơn điện tử. | Cảnh báo khẩn | Không | app /cai-dat-cuoi-ngay | Không áp dụng |
| hd_giu_ngay_cu | Hoá đơn, kế toán | Hoá đơn ngày cũ bị giữ lại, không phát hành | Khi chuỗi cuối ngày giữ hoá đơn lại vì còn nợ ngày cũ chưa đối soát. | Cảnh báo khẩn | Không | app /cai-dat-cuoi-ngay | Không áp dụng |
| hd_trung | Hoá đơn, kế toán | Đơn có hoá đơn trùng (doanh thu tính đôi) | 02:00 mỗi đêm, có đơn mang từ hai hoá đơn bán hàng trở lên. | Cảnh báo khẩn | Không | app /doanh-so | Không áp dụng |
| hd_dau_vao | Hoá đơn, kế toán | Hoá đơn đầu vào m-invoice tắc nhịp hoặc trùng | 08:25 mỗi sáng, hoá đơn mua vào chưa dựng được chứng từ hoặc có chứng từ trùng. | Cảnh báo khẩn | Không | app /hoa-don-mua | Không áp dụng |
| kt_tra_truoc_erp | Hoá đơn, kế toán | Khoản trả trước chờ duyệt | Thu mua gửi một khoản đã trả trước khi lên ERP, chờ kế toán duyệt. | Việc cần làm | cho_duyet_truoc_erp | app /cong-no-phai-tra | Chờ chuyển |
| kt_cong_thuc_cho | Hoá đơn, kế toán | Phiếu đề xuất công thức chờ lên mã | Bếp gửi phiếu đề xuất công thức (bánh mới hoặc điều chỉnh), chờ Kế toán tạo mã và công thức. | Việc cần làm | Không | app /cong-thuc | Chờ chuyển |
| kt_mon_moi_cho | Hoá đơn, kế toán | Đề xuất món mới chờ tạo mã | Một nhân viên gửi đề xuất món mới (tên, nhóm, giá, thành phần), chờ Kế toán duyệt và tạo mã. | Việc cần làm | Không | app /de-xuat-mon-moi | Chờ chuyển |
| kt_hoan_tien | Hoá đơn, kế toán | Yêu cầu hoàn tiền chờ chi | Sales gửi yêu cầu hoàn tiền cho khách, chờ kế toán chuyển khoản. | Việc cần làm | Không | app /hoan-tien | Chờ chuyển |
| kt_de_nghi_chi | Hoá đơn, kế toán | Đề nghị chi chờ duyệt hoặc bị trả lại | Đề nghị chi chuyển sang bước duyệt kế tiếp, hoặc bị trả về người lập. | Việc cần làm | Không | app /danh-sach-thanh-toan-noi-bo | Chờ chuyển |
| kt_tra_truoc_kiem | Hoá đơn, kế toán | Phiếu trả trước chờ kiểm | Có phiếu trả trước nhà cung cấp chờ kế toán kiểm tra. | Việc cần làm | Không | app /ho-so-thanh-toan | Chờ chuyển |
| kt_diem_het_han | Hoá đơn, kế toán | Điểm khách hết hạn: máy tự dừng vì chạm trần | 05:00 sáng, số khách tới hạn đốt điểm vượt mức an toàn nên máy chưa đốt. | Việc cần làm | Không | app /bep | Chờ chuyển |
| kt_hop_dong_dc | Hoá đơn, kế toán | Hợp đồng vừa điều chỉnh | Sales vừa chốt một lần điều chỉnh hợp đồng so với bản gốc. | Bản tin | Không | app /hop-dong | Không áp dụng |
| kt_don_hom_truoc | Hoá đơn, kế toán | Đơn hôm trước máy đã tự chuyển sang hôm nay để ghi sổ | Đơn Sales, bill quầy hôm trước nay đã đủ điều kiện: máy tự ghi sổ và xuất hoá đơn ngày mới. Chỉ để biết. | Bản tin | Không | app /don-con-treo | Không áp dụng |
| kt_xuat_huy_gia_von | Hoá đơn, kế toán | Xuất huỷ đã ghi sổ, kèm giá vốn | Phiếu xuất huỷ vừa ghi sổ: kho, lý do, tên hàng và giá vốn đã trừ. | Bản tin | Không | Chưa dò được, đọc tay | Không áp dụng |
| kt_kiem_ke_lech | Hoá đơn, kế toán | Kiểm kê đã ghi sổ, kèm giá trị chênh lệch | Kiểm kê vừa điều chỉnh tồn: tên hàng lệch và giá trị chênh lệch đã vào sổ. | Bản tin | Không | Desk /app/stock-reconciliation (đổi sang màn app nếu có bản đồ) | Không áp dụng |
| kt_hd_mua_thay_the | Hoá đơn, kế toán | Hoá đơn mua đã ghi sổ mà hết hiệu lực | Hoá đơn nhà cung cấp đã thay hoặc huỷ, bên mình đã ghi sổ hay dùng chi tiền. | Việc cần làm | Không | app /doi-chieu-mua | Chờ chuyển |
| kt_tien_chua_gan | Hoá đơn, kế toán | Tiền vào tài khoản công ty chưa gắn chứng từ (08:00) | 08:00 mỗi sáng: khoản tiền vào tài khoản chính công ty quá 24 giờ mà chưa thuộc đơn hay phiếu nào. | Việc cần làm | Không | app /sao-ke-chua-co-chung-tu | Chờ chuyển |
| kt_tien_ra_chua_gan | Hoá đơn, kế toán | Tiền ra khỏi tài khoản công ty chưa có chứng từ (08:00) | 08:00 mỗi sáng: khoản tiền ra khỏi tài khoản chính công ty quá 24 giờ mà chưa thuộc phiếu chi, bút toán nào. | Việc cần làm | Không | app /sao-ke-chua-co-chung-tu | Chờ chuyển |
| kt_nop_nh_chua_khop | Hoá đơn, kế toán | Tiền mặt đã nộp ngân hàng chưa thấy về (08:10) | 08:10 mỗi sáng: phiếu nộp tiền mặt vào ngân hàng quá 2 ngày mà SePay chưa báo tiền về tài khoản. | Việc cần làm | Không | app /quy-tien-mat-cong-ty | Chờ chuyển |
| kt_app_da_duyet | Hoá đơn, kế toán | Phiếu chi giám đốc đã duyệt, chờ chuyển tiền | Giám đốc vừa duyệt phiếu chi; kế toán chuyển khoản rồi xác nhận đã chuyển. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| kt_app_tra_lai | Hoá đơn, kế toán | Phiếu chi bị trả lại | Phiếu chi bị trả về người lập, kèm người trả và lý do. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| kt_app_da_chi | Hoá đơn, kế toán | Phiếu chi đã chuyển tiền và ghi sổ | Kế toán xác nhận đã chuyển tiền, phiếu chi đã ghi sổ. | Bản tin | Không | Chưa dò được, đọc tay | Không áp dụng |
| kt_de_nghi_chi_da_chi | Hoá đơn, kế toán | Đề nghị chi đã chi xong | Khoản chi của đề nghị chi đã khớp sao kê ngân hàng, người lập biết tiền đã đi. | Bản tin | Không | app /danh-sach-thanh-toan-noi-bo | Không áp dụng |
| kt_du_lieu_hao_hut | Hoá đơn, kế toán | Dữ liệu để tính hao hụt (thứ Hai 08:00) | Thứ Hai 08:00: bánh bán chưa có lệnh, lệnh không cân, kho bếp lâu chưa kiểm kê, giá lệch kho. | Bản tin | Không | app /du-lieu-hao-hut | Không áp dụng |
| kt_the_onepay | Hoá đơn, kế toán | Khách trả thẻ OnePay cho phiếu đề nghị thanh toán | Khách quét mã trên phiếu và trả thẻ thành công; máy đã ghi sổ phiếu thu. Trả dư thì tin ghi số cần hoàn. | Bản tin | Không | Chưa dò được, đọc tay | Không áp dụng |
| kt_ds_thu_gia_danh | Hoá đơn, kế toán | Thư đối soát giả danh đối tác bị chặn | Ngay khi hộp thư doisoat@ nhận thư tự xưng đối tác mà không có chữ ký số đúng tên miền: không nhận số liệu. | Cảnh báo khẩn | Không | Chưa dò được, đọc tay | Không áp dụng |
| kt_ds_thieu_thu | Hoá đơn, kế toán | Báo cáo đối tác quá hạn chưa về (08:30) | 08:30 mỗi sáng: báo cáo quá 2 tới 3 ngày làm việc chưa về. Mỗi báo cáo nhắc một lần. | Việc cần làm | ds_thieu_thu | Chưa dò được, đọc tay | Chờ chuyển |
| kt_ds_lech_tien | Hoá đơn, kế toán | Tiền về lệch số đối tác báo chuyển (08:30) | 08:30 mỗi sáng: tiền về lệch từ ngưỡng trong Cài đặt mà máy không tìm ra lý do. Mỗi đợt nhắc một lần. | Việc cần làm | Không | Chưa dò được, đọc tay | Không áp dụng |
| kt_ds_chua_thay_tien | Hoá đơn, kế toán | Chưa thấy tiền đối tác chuyển về (08:30) | 08:30 mỗi sáng: đối tác báo đã chuyển quá 2 ngày làm việc mà chưa thấy tiền. Mỗi đợt nhắc một lần. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| kt_ds_phi_cao | Hoá đơn, kế toán | Đối tác thu phí cao hơn biểu phí hợp đồng | Ngay khi báo cáo Shinhan POS có giao dịch bị thu phí cao hơn biểu phí khai trong Cài đặt. | Cảnh báo khẩn | Không | Chưa dò được, đọc tay | Không áp dụng |
| kt_ds_don_thieu_erp | Hoá đơn, kế toán | Giao dịch đối tác đã thu mà ERP chưa có đơn (08:30) | 08:30 mỗi sáng: giao dịch bán trong báo cáo đối tác ngày hôm qua chưa nối được với đơn hay bill nào. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| kt_ds_bill_lech | Hoá đơn, kế toán | Bill thẻ, sàn không khớp báo cáo đối tác (08:30) | 08:30 mỗi sáng: bill chọn thẻ, sàn mà báo cáo đối tác không có, sai mã chuẩn chi hoặc lệch tiền. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| bh_don_web_treo | Bán hàng, cửa hàng | Đơn web treo quá 30 phút chưa vào Pancake | Đơn đặt bánh trên web quá 30 phút mà chưa tạo được trên Pancake. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| bh_don_web_da_tra | Bán hàng, cửa hàng | Đơn web khách đã thanh toán online | Khách trả web xong (chuyển khoản hoặc thẻ): mã đơn, cách trả, COD trên Pancake đã giảm chưa. | Bản tin | Không | Chưa dò được, đọc tay | Không áp dụng |
| bh_ton_web_loi | Bán hàng, cửa hàng | Lỗi kiểm tồn khi khách đặt web | Phép kiểm tồn bánh lỗi lúc khách đặt; Sales kiểm lại tồn trước khi xác nhận. | Cảnh báo khẩn | Không | Chưa dò được, đọc tay | Không áp dụng |
| bh_ahamove_huy | Bán hàng, cửa hàng | Tài xế Ahamove huỷ hoặc giao thất bại | Tài xế huỷ hoặc giao không được, vận đơn về Chờ giao để phân công lại. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| bh_goi_mon_tai_ban | Bán hàng, cửa hàng | Khách gọi món tại bàn qua QR | Khách quét QR trên bàn và gọi món; quầy nhận đơn trên màn Tính tiền trong 10 phút. | Việc cần làm | goi_mon_cho | Chưa dò được, đọc tay | Chờ chuyển |
| bh_weborder_moi | Bán hàng, cửa hàng | Đơn giao của quầy đã trả tiền, chờ xác nhận | Khách đặt qua tab Tại quầy trên web và đã trả online; quầy xác nhận ở màn Đơn giao của quầy. | Việc cần làm | weborder_cho | Chưa dò được, đọc tay | Chờ chuyển |
| bh_weborder_tx_huy | Bán hàng, cửa hàng | Tài xế GreenSM huỷ đơn giao của quầy | Tài xế huỷ chuyến sau khi nhận; đơn về Đã xác nhận, quầy bấm Tìm tài xế mới ở màn Đơn giao của quầy. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| bh_ban_da_chuyen_khoan | Bán hàng, cửa hàng | Bàn đã chuyển khoản, bill tự chốt | Khách chuyển khoản đủ tiền bill tạm tính (tại bàn hoặc quầy); hệ thống tự chốt bill, quầy không thu nữa. | Bản tin | Không | Chưa dò được, đọc tay | Không áp dụng |
| bh_khach_can_tro_giup | Bán hàng, cửa hàng | Khách cần trợ giúp tại bàn | Khách bấm chuông trên trang bàn: gọi nhân viên, xin tính tiền, xin nước đá; quầy tới bàn rồi bấm Đã tới bàn. | Việc cần làm | tro_giup_cho | Chưa dò được, đọc tay | Chờ chuyển |
| bh_dat_ban | Bán hàng, cửa hàng | Đặt bàn mới | Khách vừa gửi yêu cầu đặt bàn, chờ cửa hàng xác nhận. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| bh_dat_ban_xac_nhan | Bán hàng, cửa hàng | Đặt bàn đã xác nhận | Quản lý vừa xác nhận một đặt bàn: ngày giờ, tên, số điện thoại, số khách. | Bản tin | Không | Chưa dò được, đọc tay | Không áp dụng |
| bh_dat_ban_huy | Bán hàng, cửa hàng | Đặt bàn đã huỷ | Quản lý vừa huỷ một đặt bàn, kèm lý do đã báo khách. | Bản tin | Không | Chưa dò được, đọc tay | Không áp dụng |
| bh_dat_ban_sap_toi | Bán hàng, cửa hàng | Đặt bàn còn 3 giờ mà chưa xác nhận | Mỗi 15 phút: yêu cầu đặt bàn còn chờ xác nhận khi chỉ còn 3 giờ tới giờ khách đến. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| bh_thong_tin_hd_sai | Bán hàng, cửa hàng | Thông tin xuất hoá đơn sai, đơn chưa ghi sổ | m-invoice từ chối thông tin người mua (email, mã số thuế, tên): đơn nào, sai chỗ nào để Sales sửa. | Cảnh báo khẩn | Không | Desk /app/sales-invoice (đổi sang màn app nếu có bản đồ) | Không áp dụng |
| bh_tiec | Bán hàng, cửa hàng | Đăng ký tiệc mới | Khách vừa đăng ký vé tiệc, chờ cửa hàng xác nhận. | Việc cần làm | tiec_cho | Chưa dò được, đọc tay | Chờ chuyển |
| bh_tkr_moi | Bán hàng, cửa hàng | Đơn thiết kế riêng mới, chờ cọc | Khách vừa đặt bánh thiết kế riêng trên web: mã đơn, tác phẩm, size, ngày cần, khách. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| bh_tkr_da_coc | Bán hàng, cửa hàng | Đơn thiết kế riêng đã nhận cọc | Tiền cọc đã về tài khoản, máy lập phiếu thu chờ kế toán ghi sổ; Sales gọi xác nhận với khách. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| bh_tkr_tu_van | Bán hàng, cửa hàng | Khách nhờ tư vấn bánh thiết kế riêng | Khách để lại tên, số điện thoại và tác phẩm quan tâm, chờ Sales gọi tư vấn. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| bh_si_dang_ky | Bán hàng, cửa hàng | Quán đăng ký đặt bánh sỉ | Quán cà phê, khách sạn, nhà hàng đăng ký trên trang Bánh sỉ: tên, loại hình, lượng mỗi tuần, số Zalo. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| bh_si_don_moi | Bán hàng, cửa hàng | Đơn sỉ web mới | Khách sỉ vừa đặt trên web: mã đơn, ngày giao, món và số lượng; trả cuối kỳ hay chờ chuyển khoản. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| bh_si_da_tt | Bán hàng, cửa hàng | Đơn sỉ web đã nhận tiền | Tiền đơn sỉ trả trước đã về, máy lập phiếu thu chờ kế toán ghi sổ; Sales xác nhận ngày giao. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| bh_pancake_lech_tong | Bán hàng, cửa hàng | Đơn web lệch tổng tiền trên Pancake | Tổng tiền trên Pancake khác số máy chủ chốt; Sales kiểm trước khi gửi mã QR. | Cảnh báo khẩn | Không | Chưa dò được, đọc tay | Không áp dụng |
| bh_ahamove_phi | Bán hàng, cửa hàng | Không lấy được phí giao Ahamove | Trang đặt bánh không tính được phí giao vì Ahamove không trả lời. | Cảnh báo khẩn | Không | Chưa dò được, đọc tay | Không áp dụng |
| bh_don_web_moi | Bán hàng, cửa hàng | Đơn web mới đã vào Pancake | Khách vừa đặt trên web: giờ nhận, món, tổng tiền, miễn phí giao hay không. | Bản tin | Không | Desk /app/material-request/new (đổi sang màn app nếu có bản đồ); Desk /app/vagabond-don-web (đổi sang màn app nếu có bản đồ) | Không áp dụng |
| bh_hoan_tien_xong | Bán hàng, cửa hàng | Đã hoàn tiền cho khách | Kế toán đã chuyển xong tiền hoàn, Sales báo khách. | Bản tin | Không | app /hoan-tien | Không áp dụng |
| bh_banh_thieu_ngay_mai | Bán hàng, cửa hàng | Bánh khách đặt ngày mai còn thiếu | 17:00 và 21:00 (sửa được): món khách đặt ngày mai mà tồn và bếp đã lên chưa đủ. | Việc cần làm | Không | Desk /app/material-request/new (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| bh_mon_moi | Bán hàng, cửa hàng | Đề xuất món mới: đã có mã hoặc bị trả lại | Kế toán tạo mã cho món mới, hoặc trả lại đề xuất kèm lý do: tên món, mã, người đề xuất. Giá bán xem trên app. | Bản tin | Không | app /de-xuat-mon-moi | Không áp dụng |
| bh_banh_co_san | Bán hàng, cửa hàng | Bánh có sẵn hôm nay, kèm ảnh bánh | Nhiều nhất 2 tin mỗi ngày, từ 09:00 và từ 15:00, khi số bán được đổi: ảnh từng bánh, số còn. | Bản tin | Không | app /kiem-banh | Không áp dụng |
| bep_cong_thuc_tra_lai | Bếp | Kế toán trả lại phiếu đề xuất công thức | Kế toán trả phiếu đề xuất công thức về bếp kèm câu hỏi: tên bánh, câu kế toán hỏi. | Việc cần làm | Không | app /cong-thuc | Chờ chuyển |
| bep_mon_moi | Bếp | Đề xuất món mới: đã có mã hoặc bị trả lại | Kế toán tạo mã cho món Bếp đề xuất, hoặc trả lại kèm lý do: tên món, mã, người đề xuất. | Việc cần làm | Không | app /de-xuat-mon-moi | Chờ chuyển |
| bep_ke_hoach_sx | Bếp | Kế hoạch sản xuất hôm nay (05:00) | 05:00 sáng, kế hoạch sản xuất trong ngày đã sẵn, bếp đọc rồi chốt. | Việc cần làm | Không | app /lap-ke-hoach-san-xuat | Chờ chuyển |
| bep_tkr_da_coc | Bếp | Đơn thiết kế riêng đã cọc, lên lịch bếp | Khách đã cọc bánh thiết kế riêng: tác phẩm, size, trang trí, ngày giờ cần bánh, ghi chú cho bếp. | Bản tin | Không | Chưa dò được, đọc tay | Không áp dụng |
| bep_si_don | Bếp | Đơn sỉ web cần làm | Đơn sỉ đã chắc chắn làm (khách trả cuối kỳ, hoặc trả trước đã xong): mã đơn, ngày giao, món và số lượng. | Bản tin | Không | Chưa dò được, đọc tay | Không áp dụng |
| bep_lenh_sx_xuat_nvl | Bếp | Lệnh sản xuất đã xuất nguyên liệu | Phiếu sản xuất vừa ghi sổ: thành phẩm và nguyên liệu đã trừ kho. | Bản tin | Không | Desk /app/stock-entry (đổi sang màn app nếu có bản đồ) | Không áp dụng |
| bep_hang_tra_thieu | Bếp | Hàng chuyển đi bị nhận thiếu, đã trả lại kho bếp | Cửa hàng khai nhận thiếu, máy đã lập phiếu trả phần thiếu về kho bếp; bếp kiểm lại, hỏng thì lập phiếu huỷ. | Cảnh báo khẩn | Không | Desk /app/stock-entry (đổi sang màn app nếu có bản đồ) | Không áp dụng |
| bep_ycsx_moi | Bếp | Yêu cầu sản xuất mới | Nhóm nhận ngay yêu cầu GẤP (cần hôm nay) hoặc gửi sau 20:30; yêu cầu khác xem ở chuông app và tin tổng 20:30. | Việc cần làm | Không | Desk /app/material-request (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| bep_ycsx_huy | Bếp | Yêu cầu sản xuất bị huỷ | Yêu cầu sản xuất đã gửi bếp vừa bị huỷ, bếp bỏ khỏi kế hoạch. | Bản tin | Không | Desk /app/material-request (đổi sang màn app nếu có bản đồ) | Không áp dụng |
| bep_ycsx_ngay_mai | Bếp | Tổng yêu cầu sản xuất cho ngày mai (20:30) | 20:30 mỗi tối, một tin mỗi bếp: cộng món và số lượng của các yêu cầu cần ngày mai. | Việc cần làm | Không | Desk /app/material-request (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| bep_thieu_nvl_ngay_mai | Bếp | Thiếu nguyên liệu cho yêu cầu ngày mai (20:45) | 20:45 mỗi tối, một tin mỗi bếp: nguyên liệu trong kho bếp không đủ làm theo công thức. | Việc cần làm | Không | Desk /app/material-request/new (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| bep_san_luong_ngay | Bếp | Sản lượng cuối ngày từng bếp, kèm ảnh bảng (21:00) | 21:00 mỗi tối, một ảnh mỗi bếp: yêu cầu hôm nay, số đã làm, món còn thiếu. | Bản tin | Không | Desk /app/work-order (đổi sang màn app nếu có bản đồ) | Không áp dụng |
| bep_lenh_chua_xong | Bếp | Lệnh sản xuất quá ngày chưa ghi hoàn tất (08:00) | 08:00 mỗi sáng: lệnh sản xuất từ hôm qua trở về trước chưa ghi làm xong, kho chưa có hàng. | Việc cần làm | Không | Desk /app/work-order (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| bep_du_lieu_hao_hut | Bếp | Dữ liệu sản xuất cần ghi đủ (thứ Hai 08:00) | Thứ Hai 08:00, từng bếp: bánh bán chưa có lệnh, lệnh không ghi số cân thật, kho bếp lâu chưa kiểm kê. | Việc cần làm | Không | app /san-xuat | Chờ chuyển |
| bep_kiem_ke_sang | Bếp | Kiểm kê sáng: 10 món cần đếm (07:30) | 07:30 mỗi sáng, một tin mỗi kho bếp: tên các món máy chia đếm hôm nay, hạn 11:00. | Việc cần làm | Không | app /kiem-ke | Chờ chuyển |
| bep_chua_chot_ke_hoach | Bếp | Kế hoạch sản xuất quá giờ chưa chốt | Quá 07:00 (sửa được) mà kế hoạch hôm nay chưa ra lệnh nào. | Việc cần làm | Không | Desk /app/production-plan (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| bep_chua_ghi_nhan | Bếp | Lệnh hôm nay chưa ghi nhận sản lượng | Quá 22:00 (sửa được) còn lệnh hôm nay chưa ghi số làm ra, một tin mỗi bếp. | Việc cần làm | Không | Desk /app/work-order (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| tm_yeu_cau_mua | Thu mua | Yêu cầu mua hàng mới | Bộ phận vừa lập yêu cầu mua: tên hàng, số lượng, ngày cần. | Việc cần làm | Không | Desk /app/material-request (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| tm_don_mua_moi | Thu mua | Đơn mua hàng vừa đặt | Đơn mua vừa ghi sổ: nhà cung cấp, ngày hẹn về, tên hàng, tổng tiền. | Bản tin | Không | Desk /app/purchase-order (đổi sang màn app nếu có bản đồ) | Không áp dụng |
| tm_don_mua_tre_hen | Thu mua | Đơn mua trễ hẹn chưa về đủ (08:00) | 08:00 mỗi sáng, đơn mua đã qua ngày hẹn mà hàng chưa về đủ. | Việc cần làm | Không | Desk /app/purchase-order (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| tm_gom_mua | Thu mua | Yêu cầu mua chờ gom thành đơn mua | 09:00 và 15:00 (sửa được): còn yêu cầu mua các bộ phận đã gửi mà thu mua chưa gom. | Việc cần làm | Không | Desk /app/material-request (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| tm_du_chi | Thu mua | Dự chi công nợ đợt 10 và 20 đã soạn | Ngày 7 và 17 (giờ sửa được): máy soạn sẵn đợt trả nhà cung cấp, thu mua thương lượng rồi gửi duyệt. | Việc cần làm | Không | app /du-chi-cong-no | Chờ chuyển |
| tm_hang_giao_du | Thu mua | Nhà cung cấp giao dư, chờ duyệt | Kho nhận hàng dư quá mức cho phép: món, số dư. Chọn nhập kho phần dư hoặc trả lại. | Việc cần làm | Không | app /don-mua-hang | Chờ chuyển |
| tm_hang_da_nhap | Thu mua | Hàng bạn đặt đã nhập kho | Ngay khi Kho ghi sổ phiếu nhập, báo riêng người đặt trong app: số nhận, phần còn thiếu, ảnh phiếu giao. | Bản tin | Không | app /don-mua-hang?mo=<đơn>, chỉ trong app, không vào Zalo | Không áp dụng |
| tm_lech_phieu_giao | Thu mua | Hoá đơn mua lệch hàng đã nhận (08:50) | 08:50 mỗi sáng, chỉ món lệch: phiếu giao, kho nhận, hoá đơn. Mỗi hoá đơn báo một lần. | Việc cần làm | Không | app /doi-chieu-mua | Chờ chuyển |
| kho_tra_hang_du | Kho | Trả nhà cung cấp phần giao dư | Thu mua không giữ phần giao dư: món, số lượng, lý do, Kho để riêng chờ giao trả. | Việc cần làm | Không | app /nhap-kho | Chờ chuyển |
| kho_nhap_cho_kiem | Kho | Phiếu nhập chờ kho đếm và ghi sổ | Phiếu nhập còn nháp chờ kho đếm hàng rồi ghi sổ, gom một tin lúc 10:00 và 16:00. | Việc cần làm | pnk_cho_dem | Desk /app/purchase-receipt (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| kho_da_nhap | Kho | Đã nhập hàng vào kho | Phiếu nhập vừa ghi sổ: tên hàng, số lượng, lệch so với đơn mua, hạn lô. | Bản tin | Không | Desk /app/purchase-receipt (đổi sang màn app nếu có bản đồ) | Không áp dụng |
| kho_da_chuyen | Kho | Đã chuyển hàng giữa kho | Phiếu điều chuyển vừa ghi sổ: kho đi, kho đến, tên hàng, số lượng. | Bản tin | Không | Desk /app/stock-entry (đổi sang màn app nếu có bản đồ) | Không áp dụng |
| kho_da_nhan_chuyen | Kho | Kho nhận đã xác nhận hàng điều chuyển | Kho nhận vừa xác nhận số thực nhận; nhận thiếu thì báo kèm dòng lệch. | Bản tin | Không | Desk /app/stock-entry (đổi sang màn app nếu có bản đồ) | Không áp dụng |
| kho_chuyen_chua_nhan | Kho | Hàng chuyển tới quá 2 giờ chưa xác nhận | Phiếu ghi sổ quá 2 giờ kho nhận chưa xác nhận, gom một tin lúc 10:00 và 16:00, mỗi phiếu nhắc một lần. | Việc cần làm | dc_chua_nhan | Việc được nhắc (đúng tập) | Đã chuyển (v802) |
| kho_ycdc_moi | Kho | Yêu cầu điều chuyển mới | Bộ phận vừa gửi yêu cầu chuyển hàng giữa kho: kho đi, kho đến, tên hàng, ngày cần. | Việc cần làm | Không | Desk /app/material-request (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| kho_ycdc_treo | Kho | Yêu cầu điều chuyển treo quá 2 ngày (08:00) | 08:00 mỗi sáng: yêu cầu điều chuyển đã gửi quá 2 ngày mà chưa chuyển xong. | Việc cần làm | Không | Desk /app/material-request (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| kho_nhan_thieu_ton | Kho | Nhận hàng không được vì kho xuất chưa đủ hàng | Kho nhận bấm xác nhận mà kho xuất chưa đủ hàng trên máy: tên hàng, kho, số lượng còn thiếu. | Cảnh báo khẩn | Không | Desk /app/material-request (đổi sang màn app nếu có bản đồ) | Không áp dụng |
| kho_huy_cho_ghi_so | Kho | Phiếu xuất huỷ chờ ghi sổ | Có phiếu xuất huỷ còn nháp chờ người có quyền ghi sổ. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| kho_da_huy | Kho | Đã xuất huỷ | Phiếu xuất huỷ vừa ghi sổ: kho, lý do, tên hàng, số lượng. | Bản tin | Không | Desk /app/stock-entry (đổi sang màn app nếu có bản đồ) | Không áp dụng |
| kho_xuat_noi_bo | Kho | Đã xuất dùng nội bộ | Phiếu xuất nội bộ vừa ghi sổ: mục đích, tên hàng, số lượng. | Bản tin | Không | Chưa dò được, đọc tay | Không áp dụng |
| kho_giao_si | Kho | Đã xuất giao khách sỉ | Phiếu giao hàng sỉ vừa ghi sổ: khách, kho, tên hàng, số lượng. | Bản tin | Không | Desk /app/delivery-note (đổi sang màn app nếu có bản đồ) | Không áp dụng |
| kho_kiem_ke_cho_duyet | Kho | Phiếu kiểm kê chờ duyệt | Phiếu kiểm kê vừa chuyển sang Chờ duyệt, kèm các dòng lệch. | Việc cần làm | Không | Desk /app/phieu-kiem-ke (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| kho_kiem_ke_da_ghi_so | Kho | Kiểm kê đã ghi sổ | Phiếu kiểm kê đã ghi sổ điều chỉnh tồn, kèm các dòng lệch. | Bản tin | Không | Desk /app/phieu-kiem-ke (đổi sang màn app nếu có bản đồ) | Không áp dụng |
| kho_kiem_ke_qua_han | Kho | Phiếu kiểm kê chờ duyệt quá hạn | Phiếu kiểm kê Chờ duyệt quá 24 giờ (sửa được), nhắc quản lý kho ghi sổ. | Việc cần làm | Không | Desk /app/phieu-kiem-ke (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| kho_chuyen_nvl_may_soan | Kho | Phiếu chuyển nguyên liệu máy soạn cho kế hoạch | 00:15 (sửa được): máy gửi phiếu chuyển nguyên liệu từ Kho tổng 307 sang kho bếp. | Việc cần làm | Không | Desk /app/material-request (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| kho_chuyen_nvl_chua_soan | Kho | Phiếu chuyển nguyên liệu quá giờ chưa soạn | Quá 05:00 (sửa được) phiếu chuyển nguyên liệu máy gửi hôm nay chưa chuyển hàng. | Việc cần làm | Không | Desk /app/material-request (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| kho_lo_sap_het_han | Kho | Lô sắp hết hạn trong 3 ngày (07:00) | 07:00 mỗi sáng, một tin mỗi kho: lô còn tồn mà hết hạn trong 3 ngày. | Việc cần làm | Không | Desk /app/batch (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| kho_ton_duoi_muc | Kho | Tồn kho dưới mức tối thiểu (07:00) | 07:00 mỗi sáng, một tin mỗi kho: món có tồn thấp hơn mức tối thiểu đã khai. | Việc cần làm | Không | Desk /app/material-request/new (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| kho_ton_quay_cuoi_ngay | Kho | Tồn bánh cuối ngày từng chi nhánh, kèm ảnh bảng (23:00) | 23:00 mỗi tối, một ảnh mỗi chi nhánh: đầu ngày, nhập, bán, hỏng, còn lại của từng bánh. | Bản tin | Không | Desk /app/vagabond-kiem-kho-diem (đổi sang màn app nếu có bản đồ) | Không áp dụng |
| kho_ton_am | Kho | Tồn âm trên máy (08:00) | 08:00 mỗi sáng: món đang âm kho, tức còn phiếu nhập hay sản xuất chưa ghi. | Việc cần làm | Không | Desk /app/query-report/Stock Balance (đổi sang màn app nếu có bản đồ) | Chờ chuyển |
| kho_kiem_ke_sang | Kho | Kiểm kê sáng Kho tổng: 10 món cần đếm (07:30) | 07:30 mỗi sáng: tên các món máy chia cho Kho tổng 307 đếm hôm nay, hạn 11:00. | Việc cần làm | Không | app /kiem-ke | Chờ chuyển |
| kho_hang_nam_im | Kho | Hàng nằm im 30 ngày (Thứ Hai 08:05) | Thứ Hai hằng tuần: nguyên liệu, bao bì còn tồn mà 30 ngày không xuất lần nào. | Bản tin | Không | Desk /app/query-report/Stock Balance (đổi sang màn app nếu có bản đồ) | Không áp dụng |
| ns_ung_vien_moi | Nhân sự | Hồ sơ ứng tuyển mới | Có người vừa nộp hồ sơ (web, mã QR hoặc quản lý thêm tay): tên, số điện thoại, vị trí, ca rảnh. | Việc cần làm | ung_vien_moi | Chưa dò được, đọc tay | Chờ chuyển |
| ns_ung_vien_qua_han | Nhân sự | Hồ sơ quá 24 giờ chưa ai gọi | Mỗi giờ: hồ sơ còn Mới nhận đã nộp quá 24 giờ, mỗi hồ sơ nhắc một lần. | Việc cần làm | ung_vien_moi | Chưa dò được, đọc tay | Chờ chuyển |
| ns_quen_cham | Nhân sự | Nhắc quên chấm công | Tới giờ ca mà chưa chấm vào, hoặc hết ca chưa chấm ra: tên người và ca, mỗi ca nhắc một lần cho mỗi đầu. | Việc cần làm | quen_cham | app /bep/cham-cong | Chờ chuyển |
| ns_viec_nhac | Nhân sự | Nhắc việc của ca sắp hết hạn | Trước hạn 15 hoặc 30 phút: việc còn Chưa làm, ai làm, ở đâu, trước mấy giờ, link mở đúng việc. | Việc cần làm | viec_chua_xong | Việc được nhắc (đúng tập) | Đã chuyển (v802) |
| ns_viec_khong | Nhân sự | Việc của ca không làm được | Nhân viên bấm Không làm được kèm lý do: tên việc, người báo, ca, lý do để quản lý xét. | Việc cần làm | Không | app /bep/cong-viec | Chờ chuyển |
| ns_viec_danh_gia | Nhân sự | Điểm hoàn thành việc dưới mức | Quản lý bấm Đưa vào đánh giá trên màn Điểm hoàn thành việc: danh sách người dưới mức điểm tháng. | Việc cần làm | Không | app /bep/diem-viec | Chờ chuyển |
| ns_khoa_ky | Nhân sự | Kỳ công chưa tự khoá được | Tới ngày tự khoá mà còn dòng Cần sửa, yêu cầu chờ duyệt: tên người, mỗi ngày một tin tới khi khoá. | Việc cần làm | Không | app /bep/bang-cham-cong | Chờ chuyển |
| ns_gui_luong | Nhân sự | Gửi tệp tính lương cho Phòng Nhân sự | Khoá kỳ xong: đã gửi tệp tính lương (người nhận, số người), hoặc lỗi kèm lý do để Kế toán bấm Gửi lại. | Việc cần làm | Không | app /bep/bang-cham-cong | Chờ chuyển |
| ns_bien_dong | Nhân sự | Phiếu biến động nhân sự chờ duyệt | Quản lý vừa đề xuất nghỉ việc, đổi lương, phụ cấp hay chức vụ của một người: chờ Kế toán hoặc giám đốc duyệt. | Việc cần làm | Không | app /bep/bien-dong-nhan-su | Chờ chuyển |
| ns_ho_so_qua_han | Nhân sự | Nhân viên quá hạn bổ sung hồ sơ (08:20) | Nhân viên quá hạn 30 ngày mà hồ sơ còn thiếu, nhắc lại mỗi 7 ngày: tên người, link mở đúng hồ sơ. | Việc cần làm | ho_so_qua_han | Việc được nhắc (đúng tập) | Đã chuyển (v943) |
| mkt_banh_cho_anh | Marketing | Bánh mới chờ ảnh trên web | Ngay khi có người bấm Đưa lên web, và 08:41 mỗi sáng còn bánh chưa có ảnh: khách chưa thấy các bánh này. | Việc cần làm | banh_cho_anh | Chưa dò được, đọc tay | Chờ chuyển |
| mkt_mon_moi | Marketing | Đề xuất món mới: đã có mã hoặc bị trả lại | Kế toán tạo mã cho món mới, hoặc trả lại đề xuất của Marketing kèm lý do: tên món, mã, người đề xuất. | Bản tin | Không | app /de-xuat-mon-moi | Không áp dụng |
| mkt_bao_cao_uu_dai | Marketing | Báo cáo ưu đãi Zalo (Thứ Hai 09:07) | Thứ Hai hằng tuần: tin đã gửi khách, mã đã phát và đã dùng, doanh thu từ mã, hiệu quả so với nhóm đối chứng. | Bản tin | Không | Chưa dò được, đọc tay | Không áp dụng |
| mkt_zalo_mau_loi | Marketing | Tin Zalo cho khách đang dừng vì lệch mẫu | Zalo từ chối tin của một kịch bản vì dữ liệu lệch mẫu đã duyệt; tin để chờ, báo một lần mỗi ngày. | Cảnh báo khẩn | Không | Chưa dò được, đọc tay | Không áp dụng |
| mkt_bai_cho_duyet | Marketing | Bài đăng chờ Marketing duyệt | Người soạn không có quyền duyệt vừa gửi một bài đăng mạng xã hội cho Marketing duyệt. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| mkt_bai_dang_den_gio | Marketing | Đến giờ đăng tay bài đăng | Bài đã duyệt và hẹn giờ tới giờ đăng: các kênh chưa tự đăng được chờ Marketing đăng tay. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| mkt_bai_gd_duyet | Marketing | Giám đốc duyệt hoặc trả lại bài đăng | Giám đốc vừa duyệt, đồng ý nội dung hoặc trả lại kèm góp ý một bài đăng gửi giám đốc duyệt. | Việc cần làm | Không | Chưa dò được, đọc tay | Chờ chuyển |
| mkt_brief | Marketing | Brief thiết kế tới lượt bạn | Brief mới, đổi yêu cầu, bản chờ duyệt, cần sửa, đã duyệt, tới hạn (08:20): gửi riêng đúng người giữ. | Việc cần làm | brief_con_mo | app /brief-thiet-ke?mo= (đúng brief) | Gửi riêng đúng người (v949) |
| mkt_banh_chup_xong | Marketing | Bánh chụp hình đã xong | Bếp vừa làm xong bánh xin để chụp hình, quay phim: gửi riêng người xin, kèm phiếu xuất dùng đã soạn sẵn. | Việc cần làm | Không | app /phieu-yeu-cau-san-xuat?mo= (đúng phiếu) | Gửi riêng đúng người (v1073) |
| mkt_ke_hoach | Marketing | Việc kế hoạch marketing của bạn | Việc mới giao, việc tới hạn (08:20, gom một tin), ngân sách duyệt hay trả lại: gửi riêng đúng người. | Việc cần làm | ke_hoach_mkt_con_mo | app /ke-hoach-marketing?mo= (đúng kế hoạch) | Gửi riêng đúng người (v954) |
| mkt_giam_gia_app | Marketing | Giảm giá Food App tới lượt bạn | Đợt giảm giá được duyệt (cần cài trên sàn) hay bị trả lại: gửi riêng đúng người lập. | Việc cần làm | giam_gia_app_con_mo | app /giam-gia-food-app?mo= (đúng đợt) | Gửi riêng đúng người (v958) |
| mkt_khach_si_hen | Marketing | Quán sỉ tới hẹn liên hệ | Quán mới giao cho bạn theo, quán tới ngày hẹn gọi lại (08:20, gom một tin): gửi riêng đúng người phụ trách. | Việc cần làm | tim_khach_si_con_mo | app /tim-khach-si?mo= (đúng quán) | Gửi riêng đúng người (v956) |
| mkt_meta_loi | Marketing | Đọc chi phí quảng cáo Meta bị dừng | Mã Meta hết hạn, thiếu quyền hoặc bị từ chối: số chi quảng cáo ngừng cập nhật. Mỗi lỗi báo một lần mỗi ngày. | Cảnh báo khẩn | Không | Chưa dò được, đọc tay | Không áp dụng |
| mkt_meta_goi_y | Marketing | Gợi ý quảng cáo Meta (Thứ Hai 08:17) | Thứ Hai: tối đa 3 gợi ý từ số 14 ngày (ngân sách chiến dịch, khung giờ tốn tiền, khung giờ tốt). | Bản tin | Không | Chưa dò được, đọc tay | Không áp dụng |
| ht_email_loi | Hệ thống | Email của tiệm không gửi được | Trong một giờ có từ 5 thư lỗi; báo lại sau 3 giờ nếu còn lỗi. | Lỗi kỹ thuật | Không | Chưa dò được, đọc tay | Không áp dụng |
| ht_phat_hanh | Hệ thống | Bản tin cập nhật app sau mỗi deploy | App vừa lên bản mới: thêm gì, bộ phận cần làm gì. | Bản tin | Không | Chưa dò được, đọc tay | Không áp dụng |
| ht_ds_hop_thu_loi | Hệ thống | Không đọc được hộp thư đối soát doisoat@ | Đọc hộp thư đối soát lỗi 2 lần liên tiếp (sai mật khẩu, hộp thư đầy, mất kết nối). | Lỗi kỹ thuật | Không | Chưa dò được, đọc tay | Không áp dụng |
| ht_ds_tep_loi | Hệ thống | Tệp đối soát đọc lỗi, cần sửa mẫu đọc | Ngay khi tệp trong thư đối tác đọc lỗi hoặc thư báo cáo không có tệp đọc được. | Lỗi kỹ thuật | Không | Chưa dò được, đọc tay | Không áp dụng |

