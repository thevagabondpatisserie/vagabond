# B2b.1: cửa đọc và phạm vi công bố

## Đã công bố

48 ô mới, cộng 12 ô B2a thành 60 ô trong O_THU_DUOC:
BCSANG, BCHUB, BC:BC03, BC:BC04, BC:BC05, BC:BC08, BC:BC07,
BGIA, TRUKHO, CP242, DSMETA, GVT, BGSI, TS, NCC, GHDSI, SODU, CN, CNPT, SOTANG, DUYETTANG, BNTM, NQ, DUCHI, APPTT, DSTTNB, HDMUA, DCM, DSVN, HT, BT, SKCHO và 16 ô DM (DMSP, DMNSP, DMDVT, DMQD,
DMKHO, DMBOM, DMNCC, DMNNCC, DMGIA, DMKH, DMNKH, DMPT, DMNH, DMTK,
DMTHUE, DMTHUEM). Ảnh chụp cũ 12 ô vẫn chỉ tác động đúng 12 ô đó.

- Đọc dấu B3a được phép thêm một SQL, nhớ trong request: cửa thật lần đầu
  +1, lần hai +0. Kiểm cả chưa bật và bản 12 ô cũ với đệm ảnh chụp trống:
  ngoài phạm vi không tải ảnh chụp. Kết quả/lỗi và truy vấn nghiệp vụ giữ nguyên.
- PHAM_VI_SU_CO_B3A cố định 12 ô ban đầu, không tăng cùng O_THU_DUOC.
  Mất phạm vi chỉ chặn 12 ô đó; có phạm vi thì dùng đúng dấu. Boot, cửa đọc,
  trạng thái và xem trước tắt dùng cùng phép tính.
- BC20: bo_ho_so.tai kiểm BCHUB trước quyền tải bộ cũ. Thêm ô không mở xuất
  hàng loạt. Tệp vẫn chọn từ chứng từ của kỳ và File.is_downloadable;
  không nhận đường dẫn tuỳ ý, không sửa quyền tệp sẵn có.
- B3a đã lấy số mục từ phạm vi bản. Kịch bản ảnh chuyển số cố định sang
  đọc hằng thật; mẫu kiểm ảnh chụp cũ vẫn giữ 12.

## Bốn ô cuối đã công bố trong mã sản phẩm

DSVN, HT, BT và SKCHO đã có cửa đọc, phạm vi công ty, ca khung, ca bench
và kiểm kê màn. Không còn ô để ngoài trong bốn ô được giao. Các mục kết quả
cũ phía dưới là lịch sử; kết quả lượt cuối được ghi ở cuối tệp.

## Tệp và kiểm

- Sản phẩm lượt này: quyen_vao_thuan.py, quyen_vao.py, quyen_hieu_luc.py,
  bao_cao.py, bo_ho_so.py. Không đổi vai, màn, phiên bản hoặc đường ghi sổ.
- thu_quyen_b2b1.py: so nền có dòng cho bảy họ cửa; 224 cặp tập rỗng
  vẫn giữ; kiểm +1/+0, phạm vi sự cố, trạng thái, xem trước tắt, tải BC20.
- Máy quét JS và cua_doc_b2b1.json từ lượt 1 giữ chốt thêm API phải khai;
  bổ sung cửa tải BC20 do máy chủ trả về, bench gọi trực tiếp cửa đó.
- Bench bổ sung đọc khoản 242 giả thật rồi chặn lập/ghi sổ/chi/bỏ nháp,
  so số chứng từ/GL và Has Role/Role Profile. Chưa chạy ERPNext trong hộp cát;
  chưa có ca duyệt/chi/huỷ phiếu cho các ô chưa triển khai.
- dot_bien_b2b1.py: thêm đổi phạm vi sự cố thành toàn bộ hằng và bỏ cửa tải
  BC20, đọc thừa ảnh chụp ngoài đợt. Không sửa nguồn trên đĩa để thử đột biến.

Kết quả hộp cát (TZ=UTC): chay.py một lượt, 10.021 đạt, 5 hỏng đã biết
(ba ca máy in bị cấm localhost, v631 AST trên Python 3.9, v807 Chromium).
Bộ liên quan sau sửa nhánh đọc ảnh chụp: 89/89; đột biến 11/11;
chot_chan không có lỗi. Pyflakes còn cảnh báo import tái xuất VAI_BAO_VE
đã có từ trước. Chưa chạy bench ERPNext.

Ngoài năm tệp sản phẩm ở trên, sửa hai thu_quyen_b2b1.py (khung/bench),
hai thu_quyen_vao_b2a.py (chốt tập ô công bố), cua_doc_b2b1.json,
dot_bien_b2b1.py và ui_b/kich_ban_quyen_ap_dung.cjs; cùng tài liệu này là
13 tệp. Không sửa bep/, không cần ghép lại app.

Màn mới: không. Không gọi site/GitHub/mạng; không commit, push, đổi nhánh.

## Nhánh b2b1b: các lượt trước (lịch sử)

Đã thêm GVT: tinh, chi_tiet, ds_thu, tinh_thu, tim_nl đều kiểm đúng ô.
Không gắn vào _doc, _bang, _tinh_cac_phieu hay validate. Bốn cửa ghi vẫn
kiểm QUYEN_CHOT. Không có tệp riêng ở màn này. Kiểm kê scrGiaVonTam
đặt da_ra=true; giữ nguyên việc bỏ qua màn da_ra=false của phiên khác.

TCQUY giữ luật riêng, ngoài phạm vi công bố: quy_tien_mat._duoc_xem
là vai kế toán HOẶC tai_chinh.co_quyen, không phải chỉ quyền cá nhân.
Danh bạ TCQUY hiện lấy vai kế toán; không được dùng bảng thay cửa cá nhân.
Không sửa đường kiểm quỹ/nộp quỹ.

Chưa hoàn thành chín ô khác trong lượt được giao. Các bước dưới đây là
việc còn phải làm, KHÔNG phải bằng chứng chúng không thể tách an toàn:

| Ô | Chỗ còn thiếu và cách tách tối giản |
|---|---|
| CN | cong_no.xem_phieu được gọi sau ghi ở dòng 642, 1088, 1462 và xuất ở 1736; tách lõi và cửa PDF theo phiếu |
| CNPT | cong_no_ncc.danh_sach trả file_url của Journal Entry; cần cửa tải UNC theo hoá đơn và bút toán liên kết, giữ kiểm pháp nhân |

Ca mới: ba ca khung GVT (so nền có dòng, chặn ghi, giữ lõi), một ca bench
đọc Item giả thật và kiểm GL/Item Price/phiếu thử/vai không đổi, hai đột biến.
Bench chưa chạy trên ERPNext. Không sửa bep/, phiên bản hoặc bản vá.

Kết quả lượt b2b1b: bộ liên quan 45/45; đột biến 13/13 (hai đột biến GVT
mới); pyflakes và chot_chan không lỗi. chay.py chạy một lần: 10.063 đạt,
6 hỏng. Ngoài năm lỗi môi trường đã biết còn ca v1133 mã ngừng trong kế
hoạch sản xuất: Frappe giả thiếu table_exists khi chạy chung. Nhóm này chạy
riêng đạt 5/5; nạp toàn bộ bộ kiểm rồi chạy riêng ca lỗi cũng đạt. Chưa chốt
nguyên nhân phụ thuộc thứ tự, không sửa mã kế hoạch sản xuất để lách ca.
Lượt này chưa hoàn tất phạm vi 11 ô, chưa đủ để báo sẵn sàng PR cho cả nhóm.

## Lượt BGSI, TS, SOTANG, DUYETTANG

Đã công bố BGSI và TS. BGSI chỉ gác ds_bang/xem_bang/xuat_excel_bang;
ds_bang_chon và các phép chọn giá Sales giữ nguyên. Người chỉ thêm ô không
chạy dam_bao; cờ sua vẫn theo quyền giám đốc cũ.

TS gác danh_sach, chi_tiet, so_tai_san, xem_truoc_khau_hao. Hai nhánh xem
trước cấu hình (cai_dat/mo_khoa_ccdc, that_su=0) gác ô nhưng vẫn đòi quyền
cấu hình cũ. Nhánh ghi that_su=1 giữ cổng cũ. chay_khau_hao gọi lõi riêng
_doc_khau_hao, giữ cả hai lần kiểm quyền xem và quyền chạy cũ. Người chỉ
thêm ô đọc chi tiết/lịch theo công ty hiện tại. Không đổi dữ liệu hay vai.

SOTANG và DUYETTANG CHƯA công bố. Ca thu_cua_tang_co_dinh thử tách thân
ds_don thật thành lõi và hai cửa cố định trong bộ nhớ: cửa thêm đọc được,
cửa bị thu bị từ chối. Nhưng tài khoản Quản lý cửa hàng vẫn đọc lại chính
phiếu đó qua hang_tang.ds_don cũ của DTQ. DTQ cho chọn Mọi chặng, không
chỉ đọc phiếu chờ quản lý. Gác đường cũ bằng một trong hai ô thì lại chặn
DTQ. Đây là phần khảo sát trước còn thiếu: không thể chỉ tách cửa mới và
giữ nguyên toàn bộ phạm vi đọc của DTQ mà tuyên bố đã thu hai ô này.

Điểm vướng cụ thể: hang_tang.ds_don/_tap và xuat_ds không phân biệt lối
vào; chi_tiet trả _anh_cua_to (URL File trực tiếp); bao_cao và
_da_tang_thang cộng rộng hơn phiếu đang mở. Chưa sửa sản phẩm hang_tang.
Cách tiếp tối giản: xử lý chung DTQ với hai ô, xác định rõ tập phiếu DTQ
còn được đọc khi cả hai ô bị bỏ, rồi áp cùng tập đó cho danh sách, chi
tiết, số tổng, Excel và ảnh. Cửa ảnh nhận mã phiếu và File, kiểm quan hệ
cùng pháp nhân. Không thay cửa duyệt/từ chối/đổi người duyệt. Bản thử chỉ
ở ca khung, không thêm whitelist chưa an toàn. Chưa hoàn tất cả bốn ô.

Kiểm lượt này: 70 ca liên quan đạt, 17/17 đột biến (bốn mới cho BGSI/TS).
Ca app chạy cả hai màn chỉ đọc và so HTML chưa hiệu lực với HEAD. Đã ghép
app_bep.js. Chốt chặn không lỗi; pyflakes còn ba cảnh báo có sẵn: json,
nowdate trong tai_san.py và VAI_BAO_VE được xuất lại từ quyen_vao_thuan.py
cho quyen_vao dùng. Có hai ca bench mới; chưa chạy ERPNext.
Bench TS dựng hai tài sản và lịch trong DB, hai pháp nhân giả riêng, kiểm
SQL chỉ trả một lịch đúng phạm vi. Fixture dùng db_insert để không kích
hoạt ghi sổ; ca này không kiểm luồng tạo/submit Asset của ERPNext. Chưa
chạy hai ca bench trên ERPNext. Không chạy chay.py đầy đủ theo yêu cầu.

## Lượt NCC, GHDSI, SODU, CN, CNPT

NCC đã công bố: danh_sach, chi_tiet, mon_chua_gan, xuat_excel gác ô cố định.
Người chỉ thêm ô không đọc Bank Account; lịch sử mua và số nợ giới hạn công ty
mặc định. Cờ gán/sửa giữ vai cũ. tai_khoan cho Supplier Desk và tk_mac_dinh
cho phiếu chi giữ nguyên. Bộ chọn danh_sach hiện chỉ gọi trong scrNccGan,
là màn con của NCC; không có caller ở màn khác trong nguồn hiện tại.
Ca so nền có dòng, lỗi, truy vấn; ca thu, thêm, ghi, Desk và app thật đã đạt.
Có ca bench dữ liệu giả, chưa chạy ERPNext. Màn mới: không.

GHDSI đã công bố: ds_hd và tai_tep_hd gác mã cố định. Người chỉ thêm ô nhận
URL cửa hẹp theo mã hợp đồng; máy chủ tra lại trường tep và quan hệ File.
Tệp cũ chưa gắn đúng hợp đồng bị từ chối ở cửa hẹp; không đổi File/URL cũ.
Vai Sales/Kế toán vẫn dùng URL cũ; hd_cua_khach, lịch nhắc hạn và cửa ghi
không đổi. Giá hợp đồng không có trường công ty, vẫn là bảng giá dùng chung.
Ca khung có dòng và tệp, so nền, ghi, quan hệ tệp và app đạt; có ca bench
SQL quan hệ thật, nội dung tệp giả trong bộ nhớ, chưa chạy ERPNext.

SODU đã công bố: ds, so_khach và xem_hoan_coc gác ô. Tài chính gọi _doc_ds
sau cửa vai bán hàng cũ; so_du, cai_dat của form nạp và các cửa ghi giữ nguyên.
Sổ và hồ sơ hoàn của người thêm ô chỉ truy vấn O_DOC_SO, không có tài khoản,
sao kê, diễn giải chuyển tiền. Hồ sơ hẹp lọc mã phiếu, khách và công ty app.
Màn phiếu hoàn đang có nhận lối đọc từ sổ; luồng tạo/chi từ hồ sơ thanh toán
vẫn dùng cửa cũ. Không có ảnh/PDF trả về trong hồ sơ SODU này.
Ca nền có phiếu nạp/hoàn, thu/thêm, cửa ghi, luồng tài chính và app đã đạt.
Có ca bench dùng phiếu giả trong DB và so GL, chưa chạy ERPNext.

CN chưa công bố. Đã viết và chạy bản thử tách thân ds_khach_no,
ds_tien_da_ve thật thành lõi không whitelist và cửa CN cố định trong bộ nhớ.
Cửa thu chặn trước dữ liệu, cửa thêm đọc được, lập phiếu vẫn từ chối.
Tuy nhiên ca cn_thu_pham_vi dựng hai hoá đơn cùng khách thuộc hai công ty:
cong_no._hd_no_tho/bang_khach_no trả tổng 300 gồm cả 100 của A và 200 của B;
TRUONG_NO không có company. Ca cn_thu_tep chạy _tap_tien_da_ve thật và nhận
tep_unc là URL gốc do thu_tien.phieu_thu_nhap trả, không qua quan hệ phiếu.
Bản thử chưa an toàn, không sửa sản phẩm cong_no.py, không thêm CN vào hằng.
Cần tiếp tục truyền phạm vi từ cửa đọc xuống hai đường hoá đơn và tổng trước
khi cộng; cửa UNC nhận phiếu thu + hoá đơn và kiểm cùng công ty. Còn phải tách
xem_phieu khỏi tao_phieu/kiem_sepay và _phieu_html, che QR/link nhận tiền cho
người thêm ô. Đây là phần còn thiếu của bản thử, không kết luận không thể làm.

CNPT chưa công bố. Ca cnpt_thu_cua biên dịch _doc, _ket_qua và danh_sach thật
thành bản thử trong bộ nhớ: tách get_list dành cho vai mua sang get_all chỉ
trong lõi thử, bộ chọn giới hạn một công ty cố định, cửa CNPT chặn trước đọc.
Ca đọc được hoá đơn đúng công ty, từ chối công ty khác và từ chối lập/duyệt;
nhưng cong_no_ncc.danh_sach vẫn trả cho_duyet[].unc là URL File trực tiếp
của Journal Entry. Chưa có cửa tải kiểm lại hoá đơn cùng pháp nhân, dòng
Journal Entry Account tham chiếu hoá đơn và File gắn đúng Journal Entry.
Bản thử chưa an toàn nên không sửa sản phẩm cong_no_ncc.py, không thêm CNPT
vào hằng. Còn phải xử lý các cửa con khoản đã trả/xem trước ERP và thẻ đối
chiếu trong scrNoPhaiTra, giữ nguyên cửa ghi. Không gọi đây là đã hoàn thành
phân quyền CNPT; bằng chứng hiện tại là bản thử chạy được và tái hiện lỗ hở.

Kết quả cuối lượt: 265/265 ca liên quan đạt, gồm so nền dữ liệu và lỗi,
so HTML sáu màn với HEAD, dấu chỉ đọc một lần mỗi yêu cầu, phạm vi công ty,
quan hệ phiếu/tệp, cửa ghi và caller dùng chung. Đột biến bắt 26/26, trong
đó chín ca mới của NCC/GHDSI/SODU. Không chạy chay.py đầy đủ. Ba ca bench
đã viết nhưng chưa chạy trên ERPNext, chưa xác nhận hành vi DB thật.
Chốt chặn và git diff --check đạt. Pyflakes không có cảnh báo mới trong
mã sản phẩm/ca kiểm; chay.py thêm một cảnh báo import chưa dùng do đăng ký
module bằng import, cùng mẫu sẵn có. Ba cảnh báo sản phẩm có sẵn ở HEAD:
getdate trong ncc.py, datetime trong tai_chinh.py, VAI_BAO_VE xuất lại trong
quyen_vao_thuan.py. Cú pháp tất cả tệp Python đã sửa đạt.

Tệp sản phẩm đã sửa: ncc.py, gia_si.py, tra_truoc_khach.py, hoan_coc.py,
tai_chinh.py, quyen_vao_thuan.py; bep/20-danh-muc-quyen.js,
bep/55-so-du-tra-truoc.js, bep/64-banh-si.js và app_bep.js đã ghép.
Kiểm kê cua_doc_b2b1.json đánh da_ra=true cho các màn đã công bố, hai
whitelist mới đã đăng ký thu_cua_ngo.py. Màn mới: không.

Bản sửa còn ở working tree để Claude rà và commit. Nhánh
codex/phan-quyen-b2b1b; SHA nền/HEAD không đổi:
9c503bb373cc3d346a0bf72cb905ca43afaf9545. Chưa có SHA cho phần sửa này.
Không gọi mạng/site/GitHub; không commit, push, merge, deploy hoặc đổi
APPVER, patches.txt, _phien-ban.md. Chưa hoàn tất phân quyền CN/CNPT.

## Lượt CN, CNPT, SOTANG, DUYETTANG, BNTM, NQ

CN đã thêm vào phạm vi mã nguồn. Người chỉ thêm ô đọc mọi tổng, danh sách
và tab tiền về theo công ty mặc định. Phiếu gom chỉ đọc khi mọi hoá đơn
cùng công ty và đúng khách của dòng. UNC qua cửa tai_unc nhận phiếu thu,
hoá đơn và mã File, kiểm khách/công ty/quan hệ. QR, link trả thẻ, thông tin
giao dịch và nút ghi không mở cho người chỉ thêm ô. Vai cũ giữ tổng gộp và
URL cũ. Tài chính, khách sỉ và phản hồi sau ghi dùng lõi không gác ô.
Ca khung có hai công ty, so nền, thu/thêm, cửa ghi và tệp đã đạt. Có ca
bench dùng dữ liệu giả trong DB, chưa chạy ERPNext. Màn mới: không.

CNPT đã thêm vào phạm vi mã nguồn, gồm thẻ hoá đơn và Đối chiếu. Vai cũ
vẫn dùng get_list và User Permission; người chỉ thêm ô dùng công ty mặc
định, không trả tài khoản hay diễn giải chuyển tiền. UNC chờ duyệt nhận
mã hoá đơn và File, kiểm Journal Entry cùng công ty, dòng tham chiếu đúng
hoá đơn/nhà cung cấp/tài khoản nguồn. Thẻ Đối chiếu gác riêng bốn cửa đọc,
không gác doc_so/bien_ban_pdf mà web nhà cung cấp dùng. Cửa tệp kiểm File
gắn đúng biên bản. Không mở gửi, cấp link hay duyệt. Có ca khung so nền,
phạm vi, ghi và tệp; có ca bench SQL thật, chưa chạy ERPNext.

SOTANG và DUYETTANG đã thêm vào phạm vi mã nguồn. Mỗi ô có cửa danh sách,
chi tiết, báo cáo, Excel và ảnh cố định. Người chỉ thêm ô đọc đúng công ty,
không nhận mã bảo mật hoá đơn, không mở duyệt/nhắc. Cửa DTQ cũ tự thu phạm
vi khi Sổ hoặc Duyệt bị bỏ: chỉ đơn chưa ghi sổ, chưa huỷ, đang chờ quản lý
và xin chính người đang xem duyệt, loại đơn tự xin. Mọi tổng, chi tiết,
Excel và báo cáo của cửa cũ theo cùng tập này. DTQ không bị chặn theo ô
Sổ/Duyệt. Trước khi áp dụng hoặc ngoài ảnh chụp, cửa cũ giữ truy vấn và
kết quả cũ. Ảnh của người thêm ô đi qua cửa theo đơn và File. Ca khung so
nền, thu/thêm độc lập, DTQ và tệp đạt; có ca bench, chưa chạy ERPNext.

BNTM và NQ đã thêm vào phạm vi mã nguồn. BNTM có cửa danh sách/chi tiết/
Excel/PDF/ảnh/bộ chọn điểm riêng; NQ giữ tên API cũ và gác mã NQ cố định.
Người chỉ thêm ô đọc các điểm bán đang có trong cấu hình, kể cả điểm tắt;
BNTM thêm điều kiện người giao là mình, cả khi sửa chi_toi từ client.
Chi tiết, ảnh minh chứng, chữ ký và PDF kiểm lại cùng phạm vi phiếu.
Ảnh lưu trong trường được trả qua cửa hẹp; ảnh File phải gắn đúng phiếu,
không thay quyền File cũ. PDF đọc ảnh tại máy chủ sau kiểm phiếu, không
kéo URL riêng qua HTTP. Cửa sửa giám đốc và bộ chọn doanh thu của màn lập
phiếu giữ quyền thao tác cũ. Ca nền có ảnh/PDF/Excel, thu/thêm, ghi, đổi
người/điểm và File đạt. Có ca bench dữ liệu giả, chưa chạy ERPNext.

Kết quả kiểm lượt này: 500/500 ca khung liên quan đạt; lượt kiểm riêng
kiểm kê/cửa đọc B2b và hồi quy NCC/GHDSI/SODU đạt 54/54. Đột biến bắt
41/41. 15 bộ ca Node liên quan đạt, gồm ca mới nạp toàn app để đi qua
sáu ô, chi tiết, tab Đối chiếu, ảnh/PDF, cờ thao tác và đổi ngữ cảnh quyền.
Các bộ ca cũ chỉ nạp vài phần app đã nạp thêm phần quyền thật, không thay
hàm quyền bằng giá trị giả. Không chạy chay.py đầy đủ. Bench đã viết cho
sáu ô với chứng từ giả, so số chứng từ/GL và vai, không commit; chưa chạy
trên ERPNext. Chưa kiểm được hành vi DB thật và kết xuất PDF thật.
Pyflakes không có trong môi trường này; kiểm cú pháp Python/JavaScript,
chốt chặn và git diff --check đạt.

Tệp sản phẩm: cong_no.py, cong_no_ncc.py, doi_chieu_ncc.py, hang_tang.py,
nop_quy.py, thu_tien.py, tai_chinh.py, quyen_vao_thuan.py,
khung/cong_cu_ds.py; bep/02, 11, 16, 21, 39, 41 và app_bep.js đã ghép.
Ca mới: thu_quyen_cn_tang_quy.py, bốn mẫu mau_b2b_*.json, ca giao diện
quyen_cn_tang_quy.cjs; bổ sung bench thu_quyen_b2b1.py, sổ cửa
cua_doc_b2b1.json, thu_cua_ngo.py và dot_bien_b2b1.py. Sáu ô đều đã có
trong O_THU_DUOC, các màn đã công bố được đánh da_ra=true. Không để ô
nào ngoài danh sách lượt này. Màn mới: không.

Bản sửa còn ở working tree để Claude rà và commit; SHA nền/HEAD:
3b6be87162ea0cce3dc7bcc5b5a7ef43b023eb94. Chưa có SHA cho phần sửa này.
Không gọi mạng/site/GitHub; không commit, push, đổi nhánh, merge, deploy
hoặc đổi APPVER, patches.txt, _phien-ban.md.

## Kết quả sản phẩm DUCHI, APPTT, DSTTNB, HDMUA, DCM

Cả năm ô đã có trong O_THU_DUOC; năm gốc màn trong cua_doc_b2b1.json
đã đánh da_ra=true. Màn mới: không. Bản thử đã xoá; ca nghiệm thu
thu_quyen_chi_mua.py gọi mã sản phẩm, đăng ký trong chay.py.

| Ô | Phạm vi đã sửa |
|---|---|
| DUCHI | Lọc công ty tại nguồn hoá đơn, đợt, hồ sơ, giữ tiền, lịch sử trả và cấn trừ sàn trước khi cộng. Đợt trộn công ty không được đọc. Người chỉ thêm ô không đọc lịch nhập tay/lịch tháng, màn hiện “Chưa gồm khoản nhập tay”. Số dư và tài khoản đang che theo vai tiếp tục được che. |
| APPTT | Cửa riêng cho danh sách, chi tiết, Excel, tờ đề nghị, PDF, File và phiếu trả trước. Hồ sơ không có company nên xét chứng từ liên kết và Bank Account qua Account. File phải gắn hồ sơ hoặc chứng từ thực sự nối tới, cùng công ty; lọc mã trước tên tệp và bytes. PDF chỉ gom tập này, không dùng bản in ERP có trường chưa che. |
| DSTTNB | Cửa danh sách, chi tiết, Excel và File riêng; cấn trừ cả hai chiều và phiếu chung ảnh cùng công ty. Người chỉ thêm ô không ghi bù nội dung chuyển khoản, không thấy tài khoản, không có nút thao tác. Cửa cũ cho màn tạo phiếu và Việc cần làm giữ nguyên. |
| HDMUA | Danh sách lọc công ty trước tổng; cửa tệp nhận mã hoá đơn và loại XML/PDF. gan_tep nhóm theo cặp loại/mã cho mọi người, sửa lỗi ghép nhầm đã chứng minh. Kéo thư và kéo XML vẫn là cửa ghi cũ. |
| DCM | Hoá đơn, gợi ý phiếu nhập, lượng đã dùng, hồ sơ liên kết và hoá đơn điều chỉnh cùng công ty. Phiếu client gửi phải cùng nhà cung cấp, cùng công ty và trong tập gợi ý/đã nối; từ chối phiếu sai trước dòng hàng. Cờ nối/ghi sổ vẫn lấy vai cũ. |

Vai cũ gọi lõi không truyền phạm vi: giữ truy vấn, kết quả và lỗi cũ,
trừ sửa lỗi ghép File HDMUA được giao rõ trong lượt này. Cửa đọc dùng mã ô
cố định; chưa áp dụng hoặc ngoài ảnh chụp giữ nền, chỉ thêm một lần đọc dấu
mỗi yêu cầu. Chi tiết dùng chung có ngữ cảnh tường minh từ màn gọi, không
để trạng thái APPTT/DSTTNB trước đó chặn màn khác.

Tệp sản phẩm: lich_du_chi.py, du_chi.py, phan_bo_app.py, ho_so_tt.py,
tra_truoc.py, de_nghi_chi.py, ke_toan.py, hoa_don_thu.py, doi_chieu_mua.py,
chon_phieu_nhap.py, hd_dieu_chinh.py, nhan_du.py, quyen_vao_thuan.py;
bep/02, 04, 16, 18, 19, 71 và app_bep.js đã ghép.

Kiểm: 404 ca liên quan đạt trong một lượt, gồm ca chạy nguyên app và
hồi quy các phần sửa; thêm hai ca đạt cho SQL phạm vi APP có Bank Account
và nguồn dòng đợt dự chi. Các mẫu nền có dữ liệu so kết quả, lỗi và truy
vấn; cửa thật xác nhận dấu +1/+0 cho cả chưa bật lẫn ảnh chụp 12 ô.
Không chạy chay.py đầy đủ. Lệnh nhóm ca và log ở
/private/tmp/vgb-chi-mua/final-tests.log trong phiên này.
Bắt 15/15 đột biến sản phẩm, chạy bằng
`PYTHONPATH=. python3 -B cong_cu/dot_bien_b2b1.py --chi-mua`.

Kiểm cú pháp Python/JavaScript và git diff --check đạt. Chốt chặn với
`--base HEAD --cay` còn C4 do mã app đổi nhưng giữ APPVER 1161 theo chỉ dẫn
lượt này; không tự tăng phiên bản. C10 nhắc kiểm kê API có các dòng thay
phân loại, đã đối chiếu lại bằng máy quét.

Năm ca bench đã chuyển sang sản phẩm: dữ liệu giả trong giao dịch, kiểm
đọc được, cửa ghi từ chối, số chứng từ/GL/vai không đổi, không commit.
Fixture chịu cột custom chưa cài. Chưa chạy ERPNext theo giới hạn không
gọi site; chưa kiểm PDF qua bộ kết xuất thật. Ca khung kiểm chọn tệp,
đọc bytes và gom ảnh. Pyflakes chưa có trong môi trường, chưa chạy được.

### Nên làm sau lượt này

Vai cũ vẫn có các số gộp nhiều công ty ở dự chi, hồ sơ, cấn trừ và đối
chiếu. Lượt này giữ nguyên theo chỉ dẫn, không âm thầm đổi kết quả kế toán.
Nếu muốn áp phạm vi cho vai cũ thì cần một việc riêng, có đối chiếu số liệu.

Claude rà và commit phần working tree, nhất là SQL phạm vi và năm ca bench.
HEAD/nền trong phiên: `5e7a07cf947cb38de8fd7757733d6b6852adddd0`,
nhánh `codex/phan-quyen-b2b1b`. Chưa có commit mới; không gọi mạng/site/GitHub,
không push, đổi nhánh, merge, deploy, APPVER, patches.txt hoặc _phien-ban.md.

## Hoàn tất hồi quy năm ô chi mua (28/12/2026)

Giữ công bố đủ DUCHI, APPTT, DSTTNB, HDMUA, DCM trong working tree. Không
có ô nào trong năm ô bị để ngoài. Màn mới: không.

Đã sửa các ca cũ đang nhìn nhầm hàm vỏ sau khi tách `_doc_...`, lấy danh
sách whitelist bằng cấu trúc thay vì cắt một số ký tự cố định, và nạp hàm
quyền thật cho bộ hành vi chỉ dùng vài phần bep/. Ca ảnh trùng chạy hàm gom
thật với tệp lặp ở nhiều khoản/đính chung, giữ đúng một lần đọc và nhãn đầu.
Không bỏ điều kiện nghiệp vụ đang được ca bảo vệ.

Đường mở từ Kế toán, link `?mo=`, `?ra=1`, đổi lọc, lời đáp tải muộn và
lùi về danh sách vẫn chạy đúng. Danh sách/chi tiết APPTT gọi cửa hậu tố
`_apptt`; dòng trả trước vẫn mở `scrPayView`. Nhánh phiếu chi không tồn tại
chuyển sang hồ sơ và nút Xem của màn Rà nay mang tiếp cửa đọc của màn gọi.
Các màn khác gọi chi tiết không ngữ cảnh vẫn giữ đường vai cũ.

### Các địa chỉ API cũ

| Cửa | Màn còn dùng và cách gác |
|---|---|
| `de_nghi_chi.ds_man`, `xuat_excel` | Không còn caller màn; gác DSTTNB rồi kiểm vai cũ. Người thêm ô phải dùng DTO hẹp `_dsttnb`, không được dùng địa chỉ cũ để đọc tài khoản. |
| `ho_so_tt.danh_sach`, `xuat_excel`, `chi_tiet`, `xuat_ho_so`, `xem_to_app` | Chờ chi (TCCHO), nhánh Duyệt phiếu chi (PAY), đường sau lập, Lô chi, Rà hồ sơ và Việc cần làm. Cửa chung chỉ từ chối khi APPTT, DUCHI, TCCHO và PAY đều `is False`, sau đó vẫn kiểm vai cũ. Việc cần làm là nhóm điều hướng, không phải ô riêng trong bảng quyền. |
| `de_nghi_chi.chi_tiet` | Sau lập phiếu và Việc cần làm; chỉ từ chối khi APPTT, DUCHI, DSTTNB và DNC đều `is False`, sau đó giữ vai và giới hạn người tạo phiếu cũ. |

Ca `apptt_cua_cu`, `dsttnb_cua_cu` kiểm thu hết, từng ô còn lại, `None`/0
khác `False` tường minh và không mở vai cũ cho người chỉ được thêm ô.
`cua_cu_nen` so kết quả/lỗi/truy vấn có dữ liệu với mẫu nền. Ca dấu thật
đã thêm cả cửa cũ, xác nhận lần đầu +1, lần hai +0 ở bản chưa bật/12 ô.
Bench bổ sung cửa cũ dùng danh tính thật trong giao dịch thử, chặn trước
lõi dữ liệu và đối chiếu số chứng từ/GL/vai; không commit.

Sản phẩm bổ sung của lượt hoàn tất: `ho_so_tt.py`, `de_nghi_chi.py`,
`bep/04-tao-phieu.js`, `bep/19-ho-so-tt.js`, `app_bep.js` đã ghép lại.
Giữ thiết kế và các tệp sản phẩm của lượt năm ô ở trên.

Kiểm liên quan: 442/442 ca đạt. Đột biến sản phẩm chi/mua: 20/20 bắt được,
gồm bỏ cửa cũ, đổi `all` thành `any`, đánh đồng `None` với bị thu và các
ca công ty/tệp/tài khoản đã có. Log tại `/private/tmp/vgb-chi-mua-sua/`.
Chốt chặn còn C4 vì giữ APPVER 1161 theo lệnh; C10 nhắc rà các dòng kiểm kê
API đã đổi từ lượt trước. Cú pháp Python/JavaScript và `git diff --check` đạt.
Pyflakes chưa cài trong Python 3.12, không tải thêm qua mạng.

Chưa chạy bench ERPNext, PDF thật hoặc trình duyệt thật. Claude tiếp nhận
rà và commit. HEAD vẫn `5e7a07cf947cb38de8fd7757733d6b6852adddd0`; không
commit, push, đổi nhánh, gọi site/GitHub, merge/deploy hay đổi số phiên bản.

Lượt toàn bộ duy nhất: `PYTHONPATH=/tmp/chanreq python3.12 -B
vagabond/khung/kiem_thu/chay.py -im`, log `day-du.log`: 10.155 đạt,
5 hỏng trong 10.160 ca. Ba ca v948 không bind được socket localhost; một
ca v807 bị Chromium từ chối MachPort trong hộp cát. Ca thứ năm v976 là bộ
nạp một phần chưa có `hsCuaDoc`; đã nạp dòng khai báo từ nguồn thật rồi
chạy lại `thu_ra_app_976`: 17/17 đạt (`ra-976.log`). Không chạy lại bộ đầy
đủ. Cả 21 ca trong log giao việc đã xanh; không còn lỗi nghiệp vụ được
phát hiện sau khi sửa v976.

Hai ca nén PDF #247 không đăng ký do Python 3.12 thiếu `pypdf`, không tính
là đạt. Ca link `?mo=`/`?ra=1` nguyên app đạt 8/8; ca nút Xem của màn Rà
cũng kiểm lùi qua Rà về danh sách. Thử bỏ hai lần truyền ngữ cảnh mới trên
bản app tạm bắt 2/2 lỗi (`mat-cua-pe.log`, `mat-cua-ra.log`); không sửa
nguồn trên đĩa để thử. Kiểm kê thêm hai địa chỉ DSTTNB cũ vào `cua`, giữ
`da_ra=true` cho cả năm màn; máy quét và ca thu mọi cửa đều đạt.


## Bốn ô cuối: DSVN (28/12/2026)

DSVN đã công bố trong mã sản phẩm. Danh sách, tổng, bill đối tác và hộp thư
của người thêm ô giới hạn công ty mặc định; chi tiết kiểm công ty trước hồ sơ.
Đường sau ghi gọi lõi riêng; khối đối soát ở đơn bán giữ cửa vai cũ.
Thư gốc và tệp nhận mã nguồn, kiểm công ty và quan hệ trước metadata/bytes.
Không mở nhận tệp, đối chiếu lại, chọn tiền, duyệt hay xác nhận; cờ thao tác
vẫn từ vai cũ. Người thêm ô không nhận tài khoản và bản sửa của nguồn khác.
Bốn ca khung và app thật đã đạt; đột biến bắt 3/3. Đã thêm bench dữ liệu giả,
chưa chạy ERPNext. Màn mới: không. Không gọi mạng hoặc đổi phiên bản.


HT đã công bố trong mã sản phẩm. Hồ sơ không có cột công ty nên cửa đọc
kiểm mọi hoá đơn và phiếu thu/chi liên kết, ít nhất một chứng từ làm căn cứ.
Hồ sơ thiếu căn cứ hoặc trộn công ty bị từ chối. Người thêm ô không ghi bù
số hoá đơn, điểm bán và nội dung chuyển khoản; giá trị cần hiển thị tính ra
mà không lưu. Tài khoản khách, thông tin sao kê và mã bảo mật hoá đơn được che.
Lõi SePay và OnePay nhận phạm vi công ty, caller cũ không truyền tham số.
Chi tiết HT và ảnh/tệp có cửa riêng theo phiếu; PHHUY, đơn bán và bộ chọn
vẫn dùng cửa vai cũ. Cửa chung chỉ chặn khi mọi ô dùng đều bị thu tường minh.
Bốn ca HT và app thật đạt; tổng đột biến DSVN/HT bắt 8/8. Bench đã thêm,
chưa chạy ERPNext. Màn mới: không.


BT đã công bố trong mã sản phẩm. Cửa danh sách và chi tiết riêng chỉ đọc
công ty mặc định, giữ định khoản Nợ/Có và số tổng. Lõi sao kê nhận công ty,
ẩn số tài khoản và mô tả chuyển tiền cho người thêm ô. Không mở lập, đổi
tài khoản, gắn/gỡ sao kê, ghi sổ hay huỷ. Xem và bộ mẫu dùng chung với SKCHO
vẫn đi cửa vai cũ; thu riêng BT không chặn màn kia. Hai ca khung BT và app
thật đạt; tổng đột biến ba ô bắt 11/11. Bench đã thêm, chưa chạy ERPNext.


## B2b.1b SKCHO: sao kê chưa có chứng từ

- Cửa danh_sach và but_toan_cho cố định SKCHO. Lõi nhận cong_ty/chi_doc;
  tập tài khoản công ty được lọc trước khi đọc sao kê và tính tổng. Bộ chọn
  kiểm dòng còn trong tập đang chờ trước khi đọc hồ sơ; bút toán ứng viên,
  liên kết và số nợ thẻ chỉ đọc cùng công ty.
- Người thêm ô không thấy tài khoản hay nội dung ngân hàng có thể chứa số
  tài khoản. Lập, gắn, bỏ gắn, duyệt và ghi sổ giữ vai thao tác cũ.
- Lịch nền gọi tien_vao/tien_ra không tham số mới, giữ cách đọc cũ.
  Thu SKCHO riêng không chặn bộ chọn BT và scrKhopSepay ở màn khác.
- Hai ca khung so nền có dòng và truy vấn; một ca bench dữ liệu giả kiểm
  đọc, từ chối ghi và số chứng từ/GL; bốn kiểu đột biến riêng SKCHO.
- Màn mới: không. Chưa chạy bench ERPNext, chưa gọi mạng hay site.

## Bàn giao bốn ô cuối ngày 28/12/2026

DSVN, HT, BT và SKCHO đều đã công bố bằng mã sản phẩm trong `O_THU_DUOC`.
Không còn ô nào của lượt này để ngoài. Kiểm kê `cua_doc_b2b1.json` đã cập
nhật các cửa đọc, cửa tệp và `da_ra=true` cho cả bốn màn. Màn mới: không.
Các con số kiểm dưới đây là kết quả cuối, thay cho số kiểm từng bước ở trên.

Tệp sản phẩm đã sửa:

- `quyen_vao_thuan.py`: thêm bốn mã ô.
- `doi_soat_vendor.py`: cửa DSVN, lõi sau ghi, phạm vi nguồn/dòng/tổng,
  thư gốc và tệp theo mã nguồn. Tệp cũ gắn với thư hoặc Communication phải
  có quan hệ nguồn và cùng công ty. Tệp tải tay chưa gắn chứng từ phải
  khớp URL đã lưu, người tải và trạng thái chưa gắn của File.
- `hoan_tien.py`, `don_huy.py`, `ban_hang.py`: cửa HT, phạm vi chứng từ
  và SePay/OnePay, không ghi bù cho người thêm ô, che tài khoản, cửa tệp
  theo phiếu và giữ các cửa chung cho màn khác.
- `but_toan.py`, `but_toan_sao_ke.py`, `doi_soat_sepay.py`,
  `sao_ke_cho.py`: cửa BT/SKCHO, truyền công ty xuống lõi và bộ chọn,
  che dữ liệu ngân hàng, giữ nguyên vai thao tác và đường gọi dùng chung.
- `public/js/bep/11-khach-ca-hop-dong.js`, `21-ke-toan-khac.js`,
  `52-doi-soat-vendor.js` và `public/js/app_bep.js` đã ghép lại: chặn đúng
  ô, truyền ngữ cảnh HT/BT, dùng cửa tệp hẹp và cờ thao tác từ vai cũ.

Kiểm đã thực hiện:

- 16/16 ca khung mới đạt, gồm nền có dữ liệu, lỗi/truy vấn cũ, dấu đọc
  lần đầu +1/lần sau +0, thu ô, thêm ô chỉ đọc, phạm vi công ty, tệp cũ,
  không ghi bù, cửa ghi và màn dùng chung. Ca giao diện nạp mã app thật.
  Mẫu nền giữ nguyên cây cú pháp của mã cũ, bỏ chú thích chứa ví dụ thật.
- 16/16 đột biến bị bắt bằng `dot_bien_b2b1.py --bon-o`.
- Lượt toàn bộ duy nhất `PYTHONPATH=/tmp/chanreq python3 -B
  vagabond/khung/kiem_thu/chay.py`: 10.149 đạt, 26 hỏng trên 10.175 ca.
  Đã sửa và chạy riêng đạt cả 22 ca hồi quy. Các bộ nạp một phần nay nạp
  phần quyền thật; ca dò thân hàm trỏ tới lõi mới và giữ điều kiện bảo vệ.
  Bốn ca còn lại là ba lỗi socket v948 và một lỗi Chromium v807 trong
  hộp cát. Không chạy lại toàn bộ để tạo kết quả xanh giả định.
- `kiem_diem_otp.py` sau sửa ca dò thân hàm chạy được 2.298/2.299 ca;
  ca còn lại trỏ lời gọi Excel sang `_doc_ds` có đủ phạm vi, kiểm riêng
  đã đạt. Chưa có một log toàn bộ OTP xanh trên bản cuối.
- Kiểm kê cửa đọc, cú pháp, `git diff --check` đạt. Pyflakes không có
  cảnh báo mới trong mã sản phẩm; import đăng ký ca mới ở `chay.py` theo
  mẫu hiện có. Chốt chặn so HEAD chỉ còn C4 vì giữ APPVER 1161 theo lệnh.
- Đã thêm bốn ca bench ERPNext với dữ liệu giả, kiểm đọc đúng công ty,
  thao tác bị từ chối, số chứng từ/GL không đổi và không commit. Chưa chạy
  bench, site, PDF/tệp thật hoặc trình duyệt thật. HT bench xử lý cột
  `phieu_thu` chưa có ở site thử; phải kiểm lại trên schema ERPNext đã cài.

Log cục bộ: `/private/tmp/vgb-bon-o/chay.log`, `otp-sua.log`,
`dot-bien.log`, `pyflakes.log`, `chot.log`. Claude cần rà đặc biệt các
quan hệ File cũ và schema HT trong bench trước khi kết luận chạy thật.

HEAD và nền giữ nguyên `6d801217df8101e8118b7b2c6c80312b9cb4fb17` trên
nhánh `codex/phan-quyen-b2b1b`; thay đổi còn trong cây làm việc để Claude
rà và commit. Không commit, push, đổi nhánh, gọi mạng/site/GitHub, merge,
deploy hay sửa APPVER, `patches.txt`, `_phien-ban.md`.
