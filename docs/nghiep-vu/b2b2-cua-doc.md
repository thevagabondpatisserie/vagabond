# B2b.2: cửa đọc theo bộ phận

## Trạng thái bàn giao ngày 28/12/2026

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

## Tệp sản phẩm và kiểm kê

- Máy chủ: `banh_si.py`, `ung_truoc_don.py`, `so_don.py`, `bao_gia.py`,
  `hop_dong.py`, `hop_dong_pdf.py`, `hop_dong_dieu_chinh.py`,
  `thu_hop_dong.py`, `doi_soat_ck.py`, `ban_hang.py`, `van_don.py`,
  `don_huy.py`, `quyen_vao_thuan.py`, đều dưới `vagabond/`.
- Giao diện dưới `vagabond/public/js/bep/`: `11-khach-ca-hop-dong.js`,
  `12-van-don.js`, `21-ke-toan-khac.js`, `22-bao-gia.js`,
  `40-phieu-hoan-huy.js`, `56-doi-soat-ck.js`, `64-banh-si.js`.
  Đã ghép lại `vagabond/public/js/app_bep.js` từ nguồn.
- [Kiểm kê cửa](../../vagabond/khung/kiem_thu/cua_doc_b2b2.json):
  20 màn đã đặt `da_ra=true`, 113 API được phân loại. Cửa tệp do máy chủ
  trả về được kê riêng; ô chọn và cửa ghi giữ quyền thao tác cũ.
- [Ca khung](../../vagabond/khung/kiem_thu/thu_quyen_b2b2_1.py),
  [mẫu nền](../../vagabond/khung/kiem_thu/mau_b2b2.json),
  [ca giao diện](../../vagabond/khung/kiem_thu/hanh_vi/quyen_b2b2.cjs),
  [ca bench](../../vagabond/khung/kiem_that/thu_quyen_b2b2.py),
  [đột biến](../../cong_cu/dot_bien_b2b2.py).
  Đã đăng ký như B2b.1, cập nhật cửa whitelist và ca cũ bị ảnh hưởng.

## Kết quả kiểm tại máy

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

## Còn cần xác minh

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
