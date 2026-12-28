# B2b.2: cửa đọc theo bộ phận

## Trạng thái hiện tại: phần ba ngày 28/12/2026

Đã công bố trong mã sản phẩm đủ chín ô **EVSAP, EVT, QLDT, DDT, TQV,
DATBAN, BTM, KM, GMBQR**. Không có ô để ngoài. Cả ba phần B2b.2 có 25 ô.
Nền đầu lượt `b3a78b1d38f44bf3026a1085a43fcd87e664da3d`, nhánh
`codex/phan-quyen-b2b2`. Codex viết mã, Claude rà và commit theo giao việc
trong phiên. Thay đổi chưa commit. Màn mới: không.
Không đổi APPVER, `patches.txt`, `_phien-ban.md`; không push, merge hoặc deploy.

| Ô | Cửa sản phẩm và ranh giới |
|---|---|
| EVT, EVSAP | `don_event.danh_sach`, `chi_tiet` gác EVT; hậu tố `_evsap` gác EVSAP. Hai cửa dùng lõi chung. Thêm ô chỉ đọc sự kiện có hoá đơn cùng công ty và không có đầu nối tiền khác công ty. Liên hệ, ghi chú và lịch sử bị che. `bo_phan_bam`, `tra_sau`, `bep_duyet_doi`, `huy` gọi lõi. Bộ chọn nguyên liệu và Việc cần làm có cửa hẹp giữ vai cũ. |
| QLDT | `so_don.danh_sach` gọi lõi từng nguồn, không gọi cửa DDT/BSI. Người có vai đọc nguồn như cũ khi DDT/BSI bị thu. Người thêm ô chỉ thấy đơn có chứng từ cùng công ty, không kéo nguồn ngoài, không ghi bù, không có nút thao tác hoặc liên hệ. Tìm xa và DTO thao tác vẫn đòi vai cũ. In từ Đơn hàng qua `van_don.phieu_in_qldt`, bỏ QR, ảnh, liên hệ và ghi chú ở nhánh thêm ô. Không cấp link theo dõi hay QR thanh toán. |
| DDT | `thiet_ke_rieng.ds_don`, `xem` gác DDT. Lõi nhận công ty cho QLDT; chi tiết phải nằm trong tập đơn của màn. Phiếu thu và hoá đơn liên kết cùng công ty; không tạo QR mới. |
| TQV | Danh sách đợt, phiếu, chi tiết, danh mục, xem trước gác TQV. Người thêm ô chỉ thấy phiếu có căn cứ hoá đơn cùng công ty, che liên hệ ở máy chủ; xem trước không lưu hoặc gửi. Cửa chuẩn bị tin Zalo còn yêu cầu vai cũ. Không gọi cập nhật đơn nền từ giao diện chỉ đọc. |
| DATBAN | `dat_ban.ds_dat_ban` gác DATBAN; che điện thoại, email, ghi chú liên hệ. Đặt bàn là dữ liệu vận hành dùng chung theo điểm, không có company. Không xác nhận, huỷ hay ghi khách đến bằng quyền thêm ô. |
| BTM | `bien_tap_menu.mo` gác BTM; đọc menu đang chạy và nháp, che tài khoản người sửa. Không tự lưu nháp, không xuất bản. `menu_dang_chay` và trang khách giữ nguyên. |
| KM | `ds_ctkm_km`, `ds_combo_km` là cửa quản lý riêng. Cửa đọc lô, chi tiết, báo cáo, danh mục và cấu hình đơn đầu gác KM. Không đếm ghi bù, không sinh mã, báo cáo có hoá đơn theo công ty. Lõi tính giá và cửa Quầy/web/Hộp thư giữ quyền cũ. |
| GMBQR | `diem_in_qr`, `to_qr` gác GMBQR. Thêm ô chỉ kết xuất lại bàn trong sơ đồ đang có, không sửa sơ đồ hay phát sinh bản ghi mã. Luồng QR khách đã in giữ nguyên. |

Sự kiện và phiếu tặng chưa có chứng từ làm căn cứ công ty không hiện với
người chỉ được thêm ô. Vai đọc cũ không bị thu hẹp tập dữ liệu khi bảng
chưa áp dụng hoặc ô nằm ngoài ảnh chụp. Menu, chương trình khuyến mãi và
đặt bàn dùng chung không được gán công ty bằng suy đoán.

Tệp sản phẩm sửa trong phần ba: `don_event.py`, `so_don.py`,
`thiet_ke_rieng.py`, `don_erp.py`, `tim_ma_don.py`, `van_don.py`,
`tang_qua.py`, `dat_ban.py`, `bien_tap_menu.py`, `khuyen_mai.py`,
`don_dau_web.py`, `goi_mon_ban.py`, `quyen_vao_thuan.py`
dưới `vagabond/`; các phần giao diện 02, 03, 12, 13, 33, 34, 57, 63,
66, 68 dưới `public/js/bep/` và bản ghép `app_bep.js`.

Ca mới ở [thu_quyen_b2b2_3.py](../../vagabond/khung/kiem_thu/thu_quyen_b2b2_3.py),
mẫu nền `mau_b2b2_3.json`, hành vi `hanh_vi/quyen_b2b2_3.cjs`.
Viết tiếp [bench B2b.2](../../vagabond/khung/kiem_that/thu_quyen_b2b2.py):
bảy ca phủ chín ô, dữ liệu giả, chặn commit, đối chiếu số chứng từ và GL.
Cửa bench `cac_cua` tự đọc tên ô hằng trong thân hàm.
Bench mới thiếu `custom_hop_dong` dùng mã hoá đơn fixture làm liên kết như
ca HDG; không tạo Custom Field hoặc bỏ lọc công ty.

Kiểm kê `cua_doc_b2b2.json` đặt `da_ra=true` cho các màn đã công bố, quét
đường gọi thật và phân loại cửa đọc, thao tác, ô chọn dùng chung. Tên
whitelist mới chỉ chèn vào `thu_cua_ngo.py`. Đột biến phần ba gọi bằng
`PYTHONPATH=. python3 -B cong_cu/dot_bien_b2b1.py --b2b2-3` hoặc
`PYTHONPATH=. python3 -B cong_cu/dot_bien_b2b2.py --phan-ba`.

Kết quả phần ba:

- 17 ca mới đạt, có so nền có dữ liệu và dấu đọc một lần mỗi yêu cầu;
  hành vi chín ô chạy nguyên app đã ghép. 16/16 đột biến bị bắt.
- Bộ khung đầy đủ chạy đúng một lần: 10.210 đạt, 20 hỏng trên 10.230 ca.
  Đã sửa và chạy lại đủ 16 ca hỏng do thay đổi. Tập chạy lại gồm 16 ca đó
  và 16 ca mới đạt 32/32; ca dấu đọc thêm sau đó cũng đạt. Không chạy lại
  cả bộ. Bốn ca chưa chạy được: ba ca socket máy in `thu_in_bep_948.py`
  và ca Chromium BC18 `thu_bc18_chinh_xac_807.py`, do hộp cát.
- Điểm/OTP chạy một lần, 2.299/2.299 đạt. Cú pháp JavaScript và
  `git diff --check` đạt. Pyflakes không có cảnh báo sản phẩm mới;
  cảnh báo nhập mô đun ca mới trong `chay.py` là đăng ký ca có chủ ý.
- Kiểm kê hiện có 47 màn, 285 API B2b.2; cập nhật hai tên cửa KM trong
  kiểm kê B2a vì các màn dùng chung đổi đường gọi. Giữ các giải thích
  đã có, không bỏ cửa chỉ để phép soát xanh.
- Chốt chặn còn C4 vì APPVER giữ nguyên theo chỉ dẫn của lượt này;
  không tự tăng phiên bản. C10 nhắc rà JSON kiểm kê do quét lại chuỗi
  gọi làm đổi nhiều dòng, không phải xoá mã sản phẩm.

Bench chưa chạy ERPNext, chưa nghiệm thu trình duyệt thật trên site và
chưa có đánh giá độc lập của Claude. Cần kiểm schema mới, chứng từ giả,
GL không đổi và rollback trên bench trước phát hành. Đây không phải
xác nhận phát hành. Không commit, push, merge hoặc deploy.

## Hồ sơ phần hai ngày 28/12/2026

Đã công bố thêm đủ tám ô **KH, KSK, VD, CPX, OTP, TDW, DGQ, KBM** trong
mã sản phẩm và `quyen_vao_thuan.O_THU_DUOC`. Không có ô để ngoài lượt này.
Nhánh `codex/phan-quyen-b2b2`, nền đầu lượt
`5104dbc1bf6396268f1a47b9818274814ad8c3d4`; thay đổi chưa commit.
Claude rà và commit theo phân công của anh Việt. Không gọi mạng, site
hoặc GitHub; không dùng trạng thái nhánh từ trí nhớ làm bằng chứng phát hành.
Màn mới: không. Không đổi APPVER, `patches.txt`, `_phien-ban.md`.
Không commit, push, merge hoặc deploy.

Phần hai có 17 ca mới và tám ca bench. Ca khung cùng kiểm kê, cửa ghi
và giao diện tại máy đạt; 19/19 đột biến bị bắt. Bench chưa chạy ERPNext.
Kết quả chi tiết và giới hạn ở cuối tài liệu. Các mục phần một dưới đây
là hồ sơ lượt trước, không phải số kiểm của lượt này.

## Hồ sơ phần một ngày 28/12/2026

Đã công bố đủ tám ô trong `quyen_vao_thuan.O_THU_DUOC`: BSI, BSIKH,
HDG, DSCK, DSCOD, PHIAPP, CBTT, PHHUY. Không có ô để ngoài đợt này.
Đây là mã đang sửa tại nhánh `codex/phan-quyen-b2b2`, chưa commit;
nền đầu lượt là `dcf088054b077476527a6db77995928824d3ab80`.
Claude tiếp tục rà và commit theo phân công của anh Việt.
Màn mới: không. Không đổi APPVER, `patches.txt` hoặc `_phien-ban.md`.
Không merge, không deploy.

## BSI

Đã công bố trong mã sản phẩm. Hai cửa danh sách và chi tiết gác BSI.
Lõi Đơn hàng và trang đặt sỉ không gác ô; vai cũ giữ SQL và kết quả.
Người thêm ô chỉ đọc đơn trong danh sách, thuộc công ty mặc định;
phiếu thu và hoá đơn liên kết cũng giới hạn công ty. Số tiền tiếp tục
che theo vai cũ. Không mở giao, kiểm tiền, ghi sổ hoặc huỷ.

Ba ca khung có dữ liệu đạt; ca bench đã viết, chưa chạy ERPNext.
Màn mới: không. Không đổi phiên bản, không commit hoặc push.

## BSIKH

Đã công bố. Khách và đăng ký là danh mục dùng chung, không có cột công ty.
Giá dùng chung với trang khách/lên đơn giữ lõi không whitelist; lịch sử
hoá đơn của người thêm ô lọc công ty trước gợi ý. Khách phải thuộc danh
sách sỉ hoặc đăng ký đã liên kết. Giấy phép, logo và giá hợp đồng tải qua
cửa hẹp kiểm khách, chứng từ và quan hệ File. Không sửa quyền File cũ.
Các nút sửa lấy vai Sales cũ. Ba ca khung đạt; bench đã viết, chưa chạy.

## HDG

Đã thêm cửa đọc cho báo giá, thư viện, mẫu, hợp đồng, lịch sử, phiếu thu
và PDF. Hợp đồng/báo giá không có cột công ty: hồ sơ chưa nối hoá đơn dùng
chung; hồ sơ đã nối chỉ đọc khi mọi hoá đơn thuộc công ty mặc định và không
phải đơn event. Tổng, hoá đơn con và phiếu thu theo cùng phạm vi.
Tệp và ảnh kiểm quan hệ trước metadata/bytes; vai cũ giữ đường cũ.
Bản PDF chỉ đọc không có tài khoản nhận tiền, không gửi thư hoặc ghi bù.
Ca khung đạt; bench đã viết, chưa chạy. Cần rà bản PDF bằng bộ kết xuất
thật và schema bench trước khi phát hành. Màn mới: không.

## DSCK

Đã công bố. Bill và số tiền SePay cùng công ty; mã tham chiếu và ghi chú
ngân hàng được che cho người thêm ô. Dò/gắn/gỡ vẫn theo vai cũ. Hai ca
khung đạt, có bench chưa chạy. Không ghi trong hàm đọc.

## DSCOD

Đã công bố. Vận đơn không có company: phải có hoá đơn hoặc đơn sỉ làm
căn cứ, và mọi đầu nối đều cùng công ty. Thiếu căn cứ hoặc trộn công ty
thì người thêm ô không đọc. Không mở xác nhận đã nhận tiền. Hai ca khung
đạt, có bench chưa chạy. Vai cũ giữ tập dữ liệu và truy vấn cũ.

## PHIAPP

Đã công bố. Tổng, chi tiết tháng và Excel dùng cùng tập vận đơn có căn cứ
cùng công ty như DSCOD. Không thay trạng thái đối soát. Ca khung có dòng,
Excel và so nền đạt; có bench chưa chạy.

## CBTT

Đã công bố. Cảnh báo chỉ đọc hoá đơn và vận đơn cùng công ty. Liên kết mở
hoá đơn vẫn theo vai thao tác cũ. Ca khung so nền có dữ liệu đạt; bench
đã viết, chưa chạy.

## PHHUY

Đã công bố. Cửa `don_huy.ds_phieu` gác đúng PHHUY; bỏ `ds_phieu_ht` không
có màn gọi. Lõi vẫn nhận phạm vi và cờ chỉ đọc; không ghi bù điểm bán cho
người thêm ô. Danh sách và Excel che tài khoản, mã giao dịch, nội dung
chuyển khoản. Tệp đi qua `tai_tep` kiểm công ty và quan hệ hồ sơ/phiếu chi
trước nội dung; màn không dùng URL riêng cho người chỉ xem. Hai ca khung
có dữ liệu đạt; bench đã viết, chưa chạy. Màn mới: không.

## Tệp sản phẩm và kiểm kê phần một

- Máy chủ: `banh_si.py`, `ung_truoc_don.py`, `so_don.py`, `bao_gia.py`,
  `hop_dong.py`, `hop_dong_pdf.py`, `hop_dong_dieu_chinh.py`,
  `thu_hop_dong.py`, `doi_soat_ck.py`, `ban_hang.py`, `van_don.py`,
  `don_huy.py`, `quyen_vao_thuan.py`, đều dưới `vagabond/`.
- Giao diện dưới `vagabond/public/js/bep/`: `11-khach-ca-hop-dong.js`,
  `12-van-don.js`, `21-ke-toan-khac.js`, `22-bao-gia.js`,
  `40-phieu-hoan-huy.js`, `56-doi-soat-ck.js`, `64-banh-si.js`.
  Đã ghép lại `vagabond/public/js/app_bep.js` từ nguồn.
- [Kiểm kê cửa](../../vagabond/khung/kiem_thu/cua_doc_b2b2.json):
  Ở cuối phần một có 20 màn đặt `da_ra=true`, 113 API được phân loại. Cửa tệp do máy chủ
  trả về được kê riêng; ô chọn và cửa ghi giữ quyền thao tác cũ.
- [Ca khung](../../vagabond/khung/kiem_thu/thu_quyen_b2b2_1.py),
  [mẫu nền](../../vagabond/khung/kiem_thu/mau_b2b2.json),
  [ca giao diện](../../vagabond/khung/kiem_thu/hanh_vi/quyen_b2b2.cjs),
  [ca bench](../../vagabond/khung/kiem_that/thu_quyen_b2b2.py),
  [đột biến](../../cong_cu/dot_bien_b2b2.py).
  Đã đăng ký như B2b.1, cập nhật cửa whitelist và ca cũ bị ảnh hưởng.

## Kết quả kiểm tại máy phần một

- 24/24 ca khung B2b.2 đạt trong lượt chạy toàn bộ; ca giao diện nạp
  nguyên app kiểm cả tám ô, cả hành vi bấm dòng đối soát, đã đạt.
- Đột biến: bắt được 15/15 kiểu làm hỏng cửa, phạm vi công ty, quan hệ
  tệp và điều kiện không ghi bù.
- Đã chạy đúng một lượt `PYTHONPATH=/tmp/chanreq python3 -B
  vagabond/khung/kiem_thu/chay.py`: 10.191 đạt, 9 hỏng trên 10.200 ca.
  Sau đó sửa và chạy lại đúng năm ca liên quan, đều đạt: nguồn Đơn hàng,
  nguồn giá sỉ, cửa ngõ sỉ, vai sỉ chạy thật và giao diện đối soát chuyển khoản.
  Bốn ca còn lại là ba ca máy in v948 không được mở socket và một ca
  Chromium BC18 v807 bị từ chối MachPort trong hộp cát. Không ghi bộ đầy đủ
  là xanh và không chạy lại toàn bộ.
- `python3 -B kiem_diem_otp.py`: 2.299/2.299 đạt sau khi đổi ca dò thân
  hàm sang lõi mới, giữ nguyên điều kiện bảo vệ.
- Kiểm kê whitelist đạt. Python của 26 tệp thay đổi phân tích cú pháp đạt;
  pyflakes không có cảnh báo sản phẩm mới so nền. Hai cảnh báo import mới
  là import đăng ký ca tại `chay.py` và `cua.py`, cùng cách với các bộ ca cũ.
- Chốt chặn và `git diff --check` đạt. Chốt chặn có cảnh báo C10 về thay
  đổi đã có của nhánh so với `origin/main`; không phải chứng cứ nhánh đã
  cập nhật main. Không dùng bản `origin/main` hiện có làm bằng chứng
  trạng thái GitHub hiện tại.

Nhật ký kiểm tại máy nằm ở `/private/tmp/vgb-b2b2/`: `khung-day-du.log`,
`kiem-diem-otp-sua.log`, `dot-bien.log`, `chot-chan.log` và
`pyflakes-moi.txt`. Đây là tệp tạm, không đưa vào repo.

## Còn cần xác minh của phần một

Tám ca bench đã viết, dùng lại hàm phụ B2b.1, chỉ dựng chứng từ giả trong
giao dịch kiểm, đếm chứng từ và GL, không commit. Chưa chạy ERPNext vì
phiên này không được gọi site hoặc mạng. Ca báo đỏ rõ cột SQL/bộ lọc bị
thiếu trên bench; không bỏ điều kiện công ty để né lỗi cấu trúc.
Claude cần chạy trên bench thử có đủ cấu trúc và xem PDF hợp đồng bằng bộ
kết xuất thật trước khi đề nghị phát hành. Kiểm tại máy chưa chứng minh
hai việc đó.

Bài học của lượt: khi tách lõi đọc, cập nhật ca dò thân hàm sang đúng lõi;
ca hành vi nạp phần quyền thật bằng `hanh_vi/quyen_o_that.cjs`. Không thay
phép kiểm bằng điều kiện lỏng hơn hoặc bản giả của `qvChan`.

## Phần hai: KH

KH đã công bố bằng mã sản phẩm. Danh sách dùng cửa KH; hồ sơ, hạng và
sổ điểm có cửa KH riêng. Cửa dùng chung giữ vai cũ và chỉ chặn khi mọi
ô sử dụng đều bị thu tường minh. Quầy, Hộp thư, CRM và trang thành viên
vẫn dùng lõi cũ. Màn hồ sơ mang ngữ cảnh khi mở từ KH.
Người thêm ô chỉ đọc hoá đơn cùng công ty, không tính doanh số chuyển hệ
chưa có căn cứ công ty, không ghi bù số dư điểm, không thấy liên hệ.
Không mở sửa hồ sơ, gán hạng hoặc cộng điểm. Hai ca khung có dữ liệu đạt;
bench đã viết, chưa chạy ERPNext. Màn mới: không.

## Phần hai: KSK

KSK đã công bố. Sự kiện và vé là danh mục web chung, không có công ty;
người thêm ô chỉ xem khách của sự kiện trong danh sách đang bán hoặc mới
qua 14 ngày, che liên hệ, không đánh dấu vào cửa. Đăng ký Guest và mã vé
đã gửi giữ nguyên. Ca khung có vé và so nền đạt; bench đã viết, chưa chạy.

## Phần hai: VD

VD đã công bố. Danh sách, bộ lọc, chi tiết, phiếu in và ảnh có cửa VD
cố định. Người thêm ô đọc tập vận đơn khách có chứng từ cùng công ty;
không gọi Pancake lấy món, không ghi món bù hoặc dấu in. Ảnh đi qua cửa
nhận mã vận đơn và trường ảnh cố định, kiểm quan hệ File. Vai cũ giữ URL
và hành vi cũ. Đơn hàng, bộ chọn và QR đã in không bị gác riêng VD.
Hai ca khung có vận đơn, in, tệp và so nền đạt; bench đã viết, chưa chạy.

## Phần hai: CPX

CPX đã công bố. Chi phí chưa có cột công ty: đường thêm ô lọc qua nhân
viên có một công ty rõ ràng; thiếu hoặc mâu thuẫn công ty thì loại. Danh
sách, tổng và Excel cùng phạm vi. Ảnh kiểm mã khoản chi, người khai và
File gắn đúng phiếu. Không mở tạo, duyệt hoặc hoàn ứng. Ca khung có dòng
và Excel đạt; bench đã viết, chưa chạy. Cần Claude rà giới hạn căn cứ công
ty theo hồ sơ nhân viên hiện có, chưa có công ty lưu trực tiếp trên phiếu.

## Phần hai: OTP

OTP đã công bố. Cửa màn cố định OTP; người thêm ô nhận thông báo “Đang
ẩn. Chỉ quản lý được cấp mã xem được.”, không gọi hàm sinh mã. Cửa Quầy
xin phép giữ quyền cá nhân cũ và chỉ chặn chung khi OTP lẫn POS bị thu.
Không sửa thuật toán hoặc quyền thao tác hoá đơn. Ca khung so kết quả và
lỗi nền đạt; bench đã viết, chưa chạy.

## Phần hai: TDW

TDW đã công bố. Cửa màn riêng, lõi nhận phạm vi công ty; cửa Vận đơn/Quầy
vẫn dùng vai cũ. Đơn web phải có hoá đơn cùng công ty ở mọi đầu nối. Đơn
nguồn khác chỉ đọc bản lưu ERP có chứng từ cùng công ty, không kéo mạng;
màn nói rõ giới hạn này. Không trả mã bill thẻ, không hiện nút thu/gỡ,
không mở ca hoặc phương thức thu cho người thêm ô. Ca nền và phạm vi đạt;
bench đã viết, chưa chạy. Đơn chưa có căn cứ công ty không được đọc thêm.

## Phần hai: DGQ

DGQ đã công bố. Giữ bộ lọc điểm, kênh và chặng cũ; người thêm ô chỉ đọc
đơn có phiếu tạm tính hoặc hoá đơn cùng công ty, không mở bill sang cửa
thao tác và không thấy nút xác nhận, gọi xe, giao. Khách đặt web và lịch
kiểm xe giữ nguyên. Ca khung nền có đơn và phạm vi đạt; bench chưa chạy.

## Phần hai: KBM

KBM đã công bố. Mùa, định mức và hạn mức sản xuất là kế hoạch dùng chung,
không có công ty; người thêm ô đọc số lượng nhưng không mở hồ sơ khách.
Tổng kết mua bao bì lọc phiếu mua, phiếu nhận và kho theo công ty trước
khi cộng. Lõi sau thao tác và phép kiểm tồn web không gác ô. Giao diện chỉ
xem không xin đồng bộ, không lập mùa, sửa số, ngưng ngày hoặc bật/tắt bán.
Ca khung nền có mùa và bánh đạt; bench đã viết, chưa chạy.

## Tệp sản phẩm và kiểm kê phần hai

- Máy chủ dưới `vagabond/`: `khach_hang.py`, `khach_thuan.py`, `tiec_web.py`,
  `van_don.py`, `ban_hang.py`, `thu_ho_quay.py`, `thu_ho_pancake.py`,
  `don_quay.py`, `mua_vu.py`, `bao_bi.py`, `quyen_vao_thuan.py`.
- Giao diện dưới `vagabond/public/js/bep/`: `10-bill-quay.js`,
  `11-khach-ca-hop-dong.js`, `12-van-don.js`, `18-doi-chieu-may-in.js`,
  `74-khach-su-kien.js`, `76-don-giao-quay.js`; đã ghép `app_bep.js`.
- [Kiểm kê B2b.2](../../vagabond/khung/kiem_thu/cua_doc_b2b2.json) hiện có
  32 gốc màn, 197 API, mọi màn đã công bố đều `da_ra=true`. Kiểm kê quét
  thân hàm thật; không đặt gốc cần quét vào ranh dừng. Ca cũng đối chiếu
  mọi ô công bố với `O_THU_DUOC`. B2a cập nhật các nhánh hồ sơ KH mà CRM
  dùng chung; không đổi quyền màn CRM. B2b.1 không có màn của tám ô mới.
- [Ca khung mới](../../vagabond/khung/kiem_thu/thu_quyen_b2b2_2.py),
  [mẫu nền có dữ liệu](../../vagabond/khung/kiem_thu/mau_b2b2_2.json),
  [ca giao diện thật](../../vagabond/khung/kiem_thu/hanh_vi/quyen_b2b2_2.cjs).
  Đã đăng ký ở `chay.py`, chỉ chèn tên whitelist trong `thu_cua_ngo.py`.
- Viết tiếp đúng [ca bench B2b.2](../../vagabond/khung/kiem_that/thu_quyen_b2b2.py)
  và [đột biến B2b.2](../../cong_cu/dot_bien_b2b2.py). Bench dùng chứng từ
  giả trong giao dịch thử, đếm chứng từ và GL; chặn gọi `commit` trong
  phần đọc. Cột dùng trong SQL/lọc thiếu thì báo rõ, không bỏ phạm vi.

## Kết quả kiểm tại máy phần hai

- 17/17 ca mới đạt trên mã cuối: so nền có dữ liệu và lỗi, thu ô trước dữ
  liệu, thêm chỉ đọc, các cửa ghi vẫn từ chối, màn khác giữ cửa cũ. Có ca
  chạy SQL với dữ liệu hai công ty, liên kết chéo, ngày ISO và quan hệ File.
  Có ca đo cửa thật chỉ đọc dấu một lần trong mỗi yêu cầu.
- Lượt cuối chạy nhóm liên quan được 30/30: 17 ca mới, ba ca kiểm kê/cửa
  ghi và mười ca được nạp kèm bởi bộ kiểm cửa ghi. Giao diện nạp nguyên
  app thật, kiểm tám ô, che dữ liệu/nút ghi, hồ sơ CRM, QR vận đơn và quay
  lại VD sau thao tác. Không có ảnh nghiệm thu trình duyệt thật.
- 19/19 đột biến phần hai bị bắt: cửa đọc, phạm vi công ty, quan hệ File,
  không ghi bù, không lộ khách hoặc mã và so `is False` cho cửa chung.
- Chạy đúng một lượt bộ đầy đủ: **10.201 đạt, 16 hỏng, tổng 10.217**.
  Đã sửa và chạy lại đúng 12 ca liên quan, đều đạt: bộ quyền B2a/B2b.1,
  kiểm kê CRM, danh sách TDW, nguồn hồ sơ khách, nguồn sự kiện, ngưng ngày,
  DOM mùa vụ, màn Đơn hàng và màn Đơn giao từ quầy. Ca dò thân hàm chuyển
  sang lõi thật; ca hành vi nạp `quyen_o_that.cjs`, không nới phép kiểm.
  Bốn ca còn lại do hộp cát: ba ca máy in v948 bị chặn socket và Chromium
  BC18 v807 bị từ chối MachPort. Không gọi bộ đầy đủ là xanh, không chạy lại.
- `python3 -B kiem_diem_otp.py`: **2.299/2.299 đạt**; chỉ kiểm quyền truy
  cập, không thay cách tạo hoặc xác minh mã.

- Phân tích cú pháp và pyflakes 24 tệp Python đạt, không có cảnh báo
  sản phẩm mới; chỉ còn import đăng ký ca trong `chay.py` theo mẫu có sẵn.
  Chốt chặn, kiểm liên kết tài liệu và `git diff --check` đạt. C10 cảnh
  báo 203 dòng xoá ở `app_bep.js` khi so với `origin/main` sẵn có; app đã
  ghép lại từ nguồn, chưa xác minh trạng thái main từ mạng trong lượt này.

Log của lượt này ở `/private/tmp/vgb-b2b2-2/`: `khung-day-du.log`,
`khung-phan-hai-cuoi.log`, `dot-bien-cuoi.log`, `giao-dien-cuoi.log`,
`kiem-diem-otp.log`, `sua-quyen-cu.log`, `sua-man-don.log`, `sua-dgq.log`.
Tệp tạm không đưa vào repo.

## Giới hạn cần Claude rà trước khi commit hoặc phát hành

Tám ca bench phần hai chưa chạy trên ERPNext vì phiên chỉ làm ngoại tuyến.
Cần kiểm cấu trúc thực tế, số chứng từ/GL không đổi và quan hệ File bằng
bench thử. Ca tại máy không thay thế việc này.

Chi phí chưa lưu công ty trên phiếu nên phạm vi lấy từ hồ sơ nhân viên
hiện tại, chỉ nhận người có một công ty xác định. Đơn và vận đơn thiếu
căn cứ công ty bị loại khỏi phần được cấp thêm. Danh mục khách, sự kiện
và kế hoạch mùa là dữ liệu dùng chung không có công ty; dữ liệu chứng từ
con lọc công ty, liên hệ hoặc tên khách cần che được hiện rõ “Đang ẩn”
kèm vai xem được. Không tự đổi cấu trúc hoặc quyền tệp đã có.

Nhật ký lượt này nằm trong chính tài liệu này; workspace không có
`nhat-ky-du-an/README.md`. Bài học kiểm kê và giữ ngữ cảnh cửa đọc được
bổ sung vào `docs/bai-hoc-su-co.md`.
