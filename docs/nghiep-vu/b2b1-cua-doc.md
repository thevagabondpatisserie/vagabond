# B2b.1, lượt 1: cửa đọc và phần chưa công bố

Issue 1126. Không đổi phiên bản, bản vá, vai hay chính sách đang chạy.

## Trạng thái

Đã chuẩn bị cửa cho 27 ô, 39 lượt gọi theo mã. **Chưa thêm ô nào vào
O_THU_DUOC**: yêu cầu không tăng số truy vấn chưa đạt ở request lạnh.
Cơ chế B3a hiện đọc dấu Single bằng một SQL, nhớ trong request. API chưa có
cửa trước đây không có SQL này. Không dựng bộ đệm con trỏ thứ hai hoặc sửa
B3a để che chênh lệch. Phép so nền tách rõ 224 cặp kết quả/lỗi/truy vấn nghiệp
vụ với dấu đã đọc và ca đo request lạnh (+1 SQL). Đây chưa phải nghiệm thu
luật 1 trên toàn bộ yêu cầu HTTP.

Ảnh chụp đang chạy vẫn chỉ có 12 ô. Ca kiểm dùng ảnh chụp riêng trong luồng,
không ghi bản hiệu lực. Không áp dụng vào người thật.

## Cửa đã chuẩn bị

| Ô | Cửa | Phần giữ nguyên |
|---|---|---|
| 16 ô DM:* | khung.ds.chay, ánh xạ NGUON_BANG | dung giữ cửa vai; _doc_bang không whitelist; tim_lien_ket và tao_moi giữ cả cửa vai đọc và quyền tạo |
| BC:BC03, BC:BC04, BC:BC05, BC:BC08, BC:BC07 | bao_cao.chay, xuat_excel qua _kiem_doc_bao_cao | Mã lạ giữ lỗi cũ; báo cáo khác vẫn cần vai cũ và BCHUB; quyền riêng _duoc_bao_cao giữ nguyên |
| BCHUB | bao_cao.danh_sach | Chỉ có ô con không đọc được tổng doanh thu; danh sách lọc các báo cáo con bị thu |
| BCSANG | phan_tich.bang_sang, nguoi_de_giao; dem_trang_chu trả 0 nếu bị thu | Giữ phạm vi bộ phận; viec vẫn theo người nhận/ToDo; cấp đọc không xếp lịch dựng bảng |
| BGIA | bang_gia.danh_sach, mau_excel | Cấp đọc không tạo Price List; quyền dat_gia/nhap_excel giữ nguyên |
| TRUKHO | tru_kho_bu.ds_chua_tru_kho, xuat_ds qua cong_cu_ds.xuat_excel | tt_hoa_don và dem_chua_tru_kho dùng từ hoá đơn/quầy, giữ vai cũ; không chặn ghi sổ/trừ kho |
| CP242 | chi_phi_242.danh_muc, danh_sach, chi_tiet, xem_thang | Không chạy quet cho người được thêm ô nhưng không có vai xem cũ; cờ lập/ghi lấy quyền cũ |
| DSMETA | chi_phi_meta.ds_thang, chi_tiet_thang | Giữ pháp nhân và cờ lập/ghi; không gọi mạng Meta |

BCHUB còn đường tải bộ hồ sơ BC20 trả URL từ máy chủ (bo_ho_so), không phải
lời gọi api() viết trong bep/. Chưa gắn cửa tệp trong lượt này; không coi
kiểm kê JavaScript là bằng chứng đã thu trọn BCHUB.

Danh mục dùng dữ liệu cấu hình gốc; không sửa bộ chọn món, kho, nhà cung cấp
hay hàm ghi đang gọi khung.ds.dung. Không có API xuất danh mục qua
cong_cu_ds.xuat_excel như bảng khảo sát cũ ghi: MAN_XUAT không khai các mã DM.

## Sáu ô chưa hoàn tất

| Ô | Nhận định trên mã hiện tại |
|---|---|
| DUCHI | scrDuChi đi tới ho_so_tt.chi_tiet, xem_to_app, xuat_ho_so, tệp/UNC, đối chiếu ngân hàng. Không phải ô A chỉ gắn ds/chi_tiet; phải làm cùng hồ sơ chi ở lượt 2. |
| GHDSI | scrGiaHdCho mở URL tệp hợp đồng trực tiếp từ trường tep. Chưa có cửa tệp theo ô, không công bố chỉ nhờ ds_hd. |
| TCQUY | Có ảnh/tệp và điều kiện tai_chinh.co_quyen cá nhân. Phần quỹ được yêu cầu để lượt 2, giữ nguyên mã. |
| BT | Chi tiết bút toán và bộ chọn dùng cả Sao kê, CP242, đối soát Meta; scrKhopSepay nhận API qua cấu hình. Cần tách đúng lối đọc trước khi thu. |
| SKCHO | Đi qua chi tiết bút toán, gợi ý trả trước và ghi trả trước, cần làm cùng BT/công nợ. |
| DCM | Không phải danh mục. Là Đối chiếu hoá đơn mua, gọi tệp đính kèm, hạch toán, mua_hang.xem_po và frappe.client. Không thể chỉ gắn ba hàm khảo sát cũ. |

Không sửa mã sản phẩm của sáu ô này. Các đường còn lại của B2b.1 ngoài phạm
vi lượt 1 cũng giữ nguyên.

## Kiểm kê và kiểm thử

- cua_doc_b2b1.json lưu 14 gốc màn, 159 API phân biệt xuyên tệp. Tám gốc đã
  rà có 46 API phân biệt, phân loại cửa, thao tác, đọc chung và hạ tầng.
  Các lời gọi động chưa phân giải cũng được chốt nguyên lời gọi; thay đổi
  hoặc thêm API chưa khai làm ca đỏ.
- Máy quét AST dùng lại quet_cua_b2a.cjs, thêm chọn gốc màn bằng biến môi
  trường. Không đụng JavaScript sản phẩm, không cần ghép app.
- thu_quyen_b2b1.py: 11 ca khung, gồm 224 cặp so nền, 39 lượt gọi cửa,
  ảnh chụp cũ, không ghi bù, không mở quyền ghi, mã lạ, nguồn dùng chung.
- Ba ca bench đã đăng ký cua.py: từ chối mọi cửa; đọc UOM giả nhưng không
  tạo/đổi mã; báo cáo riêng không lộ tổng và bản cũ giữ lỗi vai. Dùng fixture
  B1 dưới Administrator, vai thiếu được dựng, chính sách chỉ patch trong
  luồng ca. Không commit hoặc lấy khoá dòng thật.
- dot_bien_b2b1.py chạy trong bộ nhớ, tám đột biến cho các luật 1 đến 6 và
  chốt API mới. Không sửa repo để chạy đột biến.

Chưa chạy bench ERPNext trong hộp cát. Chưa chứng minh đủ mọi kết quả có dữ
liệu cho mọi cửa: so nền hiện dùng tập rỗng, các ca cấp đọc chỉ dựng nguồn
nhỏ. Không coi việc này là đủ để công bố 27 ô.

Màn mới: không. Không gọi site thật, GitHub hay mạng. Không commit/push.

## Kết quả chạy tại hộp cát

- TZ=UTC; ca liên quan B2b.1 và B2a: 58 đạt, 0 hỏng.
- Đột biến: 8/8 bắt được.
- Chạy chay.py đúng một lượt: 10.016 đạt, 5 hỏng. Ba ca máy in bị cấm
  bind localhost; ca trình duyệt BC18 bị Chromium Permission denied;
  ca v631 IndexError khi tìm chuỗi AST trên Python 3.9. Hai ca PDF không
  chạy vì thiếu pypdf. Nhật ký đầy đủ lưu ngoài repo ở /tmp/b2b1-chay.log.
- Chốt chặn: 0 lỗi. Pyflakes không báo lỗi mới, còn hai import không dùng
  đã có trong bang_gia.py và khung/ds.py.
- Bench chưa chạy. Không gọi mạng, site thật hoặc GitHub; không commit.
