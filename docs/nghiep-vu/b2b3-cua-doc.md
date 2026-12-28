# B2b.3: kho và mua hàng

Nền ca so sánh: `117e6668`. Nhánh `codex/phan-quyen-b2b3`; Codex viết mã, Claude rà và commit theo giao việc của anh Việt. Màn mới: không.

Đợt 3, phần 1 ngày 28/12/2026 đã công bố đủ mười ô trong
`quyen_vao_thuan.O_THU_DUOC`: STOCK, NHANDC, NBANH, XKH, XKNB, XKPV,
XKD, XKTRA, XKSI, TONCHANG. Không có ô để ngoài. Đây là mã sản phẩm
chưa commit, chưa phát hành.

## STOCK

Đã công bố trong mã sản phẩm. Hai cửa danh sách/chi tiết kiểm STOCK; lõi không whitelist để dùng lại. Ảnh chụp đang áp dụng giới hạn kho theo công ty; ngoài ảnh chụp giữ truy vấn, kết quả và lỗi nền. Giá trị tồn vẫn lấy vai cũ, màn nói rõ Đang ẩn và ai được xem. Hai ca khung có dữ liệu đạt; bench đã viết, chưa chạy ERPNext.

## NHANDC

Đã công bố. Người phụ trách kho giữ phạm vi cũ; người chỉ được thêm ô đọc các phiếu chuyển đến kho thuộc công ty, không có nút nhận. Lõi không whitelist nhận phạm vi riêng. Ca khung so nền có phiếu, thu/thêm, kho khác và từ chối nhận đạt. Bench đã viết, chưa chạy.

## NBANH

Đã công bố. Bốn cửa đọc theo NBANH; sáu thao tác gọi `_doc_bang`, giữ vai quầy cũ kể cả khi bị thu ô đọc. Người thêm ô chỉ xem điểm nhận cùng công ty, không dò máy in, không nhận, sửa hay in tem. Ca khung có bảng và so nền đạt. Bench đã viết, chưa chạy ERPNext.

## XKH

Đã công bố. Danh sách, tab đã huỷ, chi tiết và ảnh kiểm XKH; loại phiếu xác định từ purpose và mục đích xuất trên chứng từ thật. Người thêm ô chỉ đọc cùng công ty, che tiền và ghi chú; ảnh qua cửa nhận mã phiếu kiểm quan hệ File. Bộ chọn hàng và lõi giữ cửa vai cũ. Ca khung nền, tráo loại và công ty, thu/thêm, ghi đạt; bench đã viết, chưa chạy.

## XKNB

Đã công bố. Danh sách và chi tiết chỉ nhận Material Issue có mục đích nội bộ, loại phiếu phục vụ bán hàng được tách riêng. Thêm ô chỉ đọc cùng công ty, che tiền, giữ nút ghi theo vai cũ và tải ảnh theo quan hệ File. Ca khung có phiếu, so nền và tráo loại đạt; bench đã viết, chưa chạy.

## XKPV

Đã công bố. Bốn cửa theo XKPV; chi tiết kiểm mục đích phục vụ bán hàng từ phiếu thật, không đọc chéo nội bộ hoặc huỷ. Bảng đếm thêm ô kiểm kho công ty trước Bin; giá trị và thao tác giữ vai cũ. Ca khung đạt, bench đã viết chưa chạy.

## XKD

Đã công bố. Danh sách, tab đã huỷ và chi tiết mang ngữ cảnh điều chuyển; mã phiếu phải là Material Transfer thật. Bộ chọn và đường cũ phục vụ vai thao tác giữ nguyên, đường cũ bị thu kiểm loại thật trước chi tiết. Không đổi lập phiếu, nhận hoặc ghi sổ. Ca khung đạt; bench đã viết, chưa chạy.

## XKTRA

Đã công bố. Phiếu trả, phiếu nhập gốc và tổng đã trả cùng công ty; không nhận phiếu nhập như phiếu trả bằng đổi mã. Che tiền và ghi chú ở máy chủ, ảnh tải theo phiếu và File. Không mở thao tác trả hàng. Ca khung đạt; bench đã viết, chưa chạy.

## XKSI

Đã công bố. Chỉ Delivery Note không phải phiếu trả, cùng công ty cho người thêm ô. Từng trường được chọn; diễn giải, người nhận, hợp đồng và tiền bị che, không mở lập giao hàng. Ca khung nền và tráo công ty/phiếu trả đạt; bench đã viết, chưa chạy.

## TONCHANG

Đã công bố. Cửa màn theo TONCHANG, lọc kho công ty trước Bin và tổng; Việc cần làm gọi lõi không whitelist. Không thay tính tồn, khoá kho hoặc tạo phiếu. Cờ lập vẫn theo vai quản lý sản xuất cũ. Ca khung có tồn hai kho và so nền đạt, bench đã viết chưa chạy.

## Ranh giới dùng chung và tệp

`xuat_kho.khoi_dong` và `chi_tiet` nhận ngữ cảnh `cua` là loại phiếu,
không nhận mã ô từ trình duyệt. Hai nhánh máy chủ ghi hằng XKH/XKD.
Chi tiết kiểm loại thật trước khi đọc chứng từ. Khi một ô bị thu,
đường chi tiết cũ hoặc cửa của ô ngoài ảnh chụp cũng không đọc chéo loại
phiếu bị thu. Vai thao tác cũ vẫn mở bộ chọn dùng chung.

`nhan_dieu_chuyen.dong_de_nhan` là bộ chọn của thao tác xác nhận, còn
được thông báo và luồng vào ca dùng. Giữ cửa vai và kho phụ trách cũ;
thêm NHANDC không mở cửa này hoặc `xac_nhan`. Người chỉ xem không thấy
nút nhận. `viec_can_lam` gọi `_doc_ton_theo_chang`, sáu thao tác nhận bánh
gọi `_doc_bang`; không vòng lại cửa ô vừa thu.

Người thêm ô nhận DTO chọn trường, không nhận nguyên chứng từ. Giá trị,
giá vốn, liên hệ và lời tự do bị che ở máy chủ. Tìm khách của XKSI chỉ
trả khách có phiếu giao cùng công ty trong phạm vi ngày của màn. Ảnh món
hoặc ảnh phiếu được trả qua cửa nhận mã chứng từ/kho/món, kiểm công ty,
loại phiếu, dòng con và cặp quan hệ File trước khi đọc nội dung.
`cach_mo_tep` quyết định cách mở theo tên; không sửa quyền File có sẵn.
Các bộ chọn của biểu mẫu ghi chỉ đọc không trả đường ảnh riêng tư.
Mười ô này không có cửa bản in hay bộ xuất Excel chứng từ riêng để mở thêm.

## Sản phẩm và ca kiểm

Tệp sản phẩm sửa dưới `vagabond/`: `quyen_vao_thuan.py`, `tra_ton.py`,
`xuat_kho.py`, `nhan_banh.py`, `xuat_noi_bo.py`, `xuat_phuc_vu_ban.py`,
`tra_ncc.py`, `xuat_ban.py`, `ton_chang.py`, `viec_can_lam.py`.
Giao diện sửa các phần 03, 05, 31, 37, 45, 46 trong `public/js/bep/`;
đã chạy `python3 dung_app_bep.py` để ghép `public/js/app_bep.js`.

- [Ca khung B2b.3](../../vagabond/khung/kiem_thu/thu_quyen_b2b3_1.py),
  đăng ký trong `chay.py`; mẫu [mau_b2b3.json](../../vagabond/khung/kiem_thu/mau_b2b3.json)
  lấy từ `117e6668fb978697d7370b1edac3b667d7e1c3a6`.
- [Kiểm kê](../../vagabond/khung/kiem_thu/cua_doc_b2b3.json): 15 màn,
  73 API, trong đó 35 cửa đọc; mọi màn công bố đặt `da_ra=true`.
  Ca quét chuỗi gọi thật, thêm API chưa khai phải đỏ. Ca cũng chạy bộ
  đọc kiểm kê của bench để so đủ mười ô và đủ các nhánh dùng chung.
- [Hành vi giao diện](../../vagabond/khung/kiem_thu/hanh_vi/quyen_b2b3.cjs)
  nạp nguyên app đã ghép, mở đủ mười ô, thử thu/thêm và kiểm không tự in/ghi.
- [Bench B2b.3](../../vagabond/khung/kiem_that/thu_quyen_b2b3.py), đăng ký
  như B2b.2: `cac_cua` tự đọc kiểm kê, mười ca ô và một ca File, tổng 12 ca.
  Chứng từ và dòng con giả được chèn trong giao dịch thử, không submit;
  chứng minh đường chỉ đọc không tăng số chứng từ, Stock Ledger Entry,
  GL Entry, Bin hoặc vai. Có người, Employee và Company mặc định riêng;
  không gắn lại người trong `_the_gioi()` vào công ty khác. Chặn commit.
  Chứng từ cùng công ty nhưng khác loại phải bị từ chối. File thử dùng
  cột Item chuẩn; không cần tạo `vgb_anh_xuat` vốn chưa khai trong schema.
  Cột lọc Stock Entry phải có từ schema/chuẩn bị bench, không bỏ lọc để xanh.
- [Đột biến](../../cong_cu/dot_bien_b2b3.py): bỏ cửa, nới công ty, tráo
  loại, lộ giá trị/ảnh, mở đường vòng và bỏ quan hệ File.

## Nhật ký kiểm và bàn giao ngày 28/12/2026

Nền làm việc `5851a091ae4d8e966664810dc28ebc88ea45e0a5`. Mười ô được
làm lần lượt và đưa vào mã sản phẩm cùng ca kiểm, không có bản thử thay
cho sản phẩm. Tự rà đã kiểm đường ghi gọi lại lõi, DTO chọn trường,
ảnh, tham số phạm vi qua lần mở lại màn và trường hợp `duoc_vao=None`.

Kết quả tại máy:

- 21/21 ca B2b.3 đạt trên mã cuối. 24/24 đột biến bị bắt.
- Bộ khung đầy đủ chạy đúng một lần: 10.436 đạt, 14 hỏng, tổng 10.450.
  Đã sửa và chạy lại đủ 10 ca hỏng liên quan thay đổi; hai nhóm chạy lại
  đạt 76/76 và 44/44. Bốn ca còn bị giới hạn môi trường: ba ca socket máy
  in `thu_in_bep_948.py` và một ca Chromium `thu_bc18_chinh_xac_807.py`.
  Không chạy lại toàn bộ.
- Điểm/OTP chạy đúng một lần, đạt 2.299/2.299.
- Cú pháp JavaScript và `git diff --check` đạt. Pyflakes bằng Python 3.12
  không có lỗi mới; hai import ca mới trong bộ chạy là đăng ký có chủ ý,
  cảnh báo nền giữ nguyên.
- Chốt chặn còn C4: APPVER giữ 1169 theo giao việc. Không sửa APPVER,
  `patches.txt`, `_phien-ban.md`.

Claude tiếp tục rà và commit. Bench đã viết nhưng chưa chạy trên
ERPNext; chưa nghiệm thu trình duyệt thật hoặc schema trên site.
Đây là các điểm chưa được xác nhận, cần kiểm trước phát hành.
Không commit, push, merge hoặc deploy.
