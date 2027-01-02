# Phân quyền theo bộ phận, chốt ngày 27/12/2026

Đề bài gốc và thiết kế còn dùng cho B2, B3. Bản gọn cho repo công khai, không chứa dữ liệu người thật hoặc đường dẫn máy. Issue B1: #1107. Nền khảo sát: main 4357773b, v1126.

## Đề bài gốc

Hiện gói chức vụ, điều kiện ô trên app, danh bạ phân hệ, cửa máy chủ và bộ phận Nhân sự cùng quyết ai thấy gì. Sales và Quầy vẫn gặp Marketing; người giao hàng thấy Sản xuất, Xuất kho. Mục tiêu là một nơi khai quyền vào phân hệ theo bộ phận ở Nhân sự. Máy chủ quyết danh sách ô, app chỉ vẽ theo danh sách. Mã ô giữ nguyên để đường dẫn và ô ghim không gãy.

- Department của Nhân sự là nguồn bộ phận. Employee.designation là chức danh, không cấp quyền. Cấp quản lý gồm Nhân viên, Quản lý bộ phận, Quản lý điểm bán, Quản lý nhân sự.
- Một người hai bộ phận thì cộng quyền. Chưa xếp bộ phận chỉ có ô ai cũng vào.
- Ô ai cũng vào: Của tôi gồm Chấm công, Lịch làm và Đăng ký ca; Thanh toán nội bộ; Yêu cầu mua; Đề xuất món mới; Thiết bị và bảo trì; Báo máy hỏng; Tài khoản; Thông báo; Nhận tin việc qua Zalo; Hoa hồng giới thiệu của mình. Nhận bánh đầu ngày không khoá bằng quyền kho.
- Sales, Quầy không thấy Marketing. Khách hàng tách khỏi Marketing. Kế toán vẫn có Thu mua. Giám đốc vận hành không có Tài chính, không duyệt chi.
- Brief thiết kế, Kế hoạch marketing, Tài chính và Tìm khách sỉ có điều kiện theo người. Bảng bộ phận không thay được điều kiện đó.
- Chỉ Giám đốc hoặc Chủ công ty được cấp quyền giám đốc; không tự thêm quyền cho mình. Không gỡ quyền Administrator hoặc làm mất người quản trị cuối cùng. Nhân viên tài khoản web vẫn hiện trong quản lý.
- Sửa các màn có sẵn: Nhân sự, Cài đặt nhân sự, Bộ phận và người phụ trách. Không thêm màn riêng. Nút “Ai được vào” trong phân hệ là lối tắt, dành cho PR C.
- Hàm `duoc_vao(ma_o, user)` chỉ gác quyền vào màn. Quyền lập, duyệt, chi, xoá và phạm vi bản ghi giữ nguyên. Không thêm chặn vào ghi sổ, xuất hoá đơn, nhận ca, chấm công. API dùng chung phải tách cửa hẹp trước khi thu quyền một ô.
- Khi bảng có hiệu lực, bỏ mọi đường cập nhật site tự cấp lại vai đã gỡ. Trước khi áp dụng giữ đường cũ. Vai gán tay ngoài gói, cả vai Desk không thuộc ô, phải có nguồn giữ rõ ràng, không lặng lẽ gỡ.

PR A đã dời danh bạ ô về Python, giữ hành vi theo vai và ngữ cảnh người. PR B dựng đề xuất, kiểm trước người đổi quyền, rồi mới có áp dụng do Giám đốc hoặc Chủ công ty bấm. Có quay lại nguyên trạng vai. PR C thêm lối tắt và gom dần danh sách vai xem còn rải.

## Quyết định khi làm B1, ngày 28/12/2026

Phần này do Claude chọn khi giao việc, theo hướng ít đổi quyền nhất. CHƯA phải luật anh Việt chốt; anh xem ở PR rồi mới chép sang `quy-tac-da-chot.md`.

0. Người có vai Giám đốc, AP Giám đốc, Chủ công ty hoặc System Manager giữ nguyên các ô hiện nay, không đổi theo bảng, kể cả khi chưa xếp bộ phận. Không cho sửa phân công quyền của nhóm này trong B1.
1. Tối đa hai DocType chính cùng bảng con cần thiết. Bảng quyền có phiên bản, B1 chỉ có trạng thái **Đề xuất**, dòng Bộ phận, Cấp quản lý, Mã ô. Phân công theo người chứa bộ phận kiêm nhiệm và ngoại lệ thêm/bớt, lý do, người cấp, lúc cấp do máy chủ ghi. Bộ phận chính đọc Nhân sự, không lưu nguồn thứ hai. Cấm đọc/ghi thẳng qua API tài liệu.
2. Cấp quản lý riêng từng bộ phận, cộng ô từ mọi bộ phận. Ngoại lệ bớt thắng, trừ ô ai cũng vào.
3. Tập ô chung riêng theo luật trên, không dùng 30 cờ PR A; không có Xuất kho hoặc Kiểm kê. Ô theo người không tick, có dòng giải thích.
4. **Soạn đề xuất** bằng nút, không gieo từ bản vá. Mỗi bộ phận/cấp lấy gói phổ biến nhất của người đang bật, hoà lấy bậc thấp; không có gói thì dùng phép xếp mặc định đang có. Không lấy người giám đốc/quản trị làm mẫu. Máy soạn ngoại lệ **Giữ như hiện nay** cho ô hơn mẫu, đánh dấu máy soạn, chờ xem; không giữ Marketing cho Sales/Quầy. Người chưa xếp bộ phận không được máy soạn ngoại lệ, lên đầu với việc **Xếp bộ phận**. Soạn lại giữ phần đã sửa, trừ khi xác nhận **Soạn lại từ đầu**.
5. Ô hiện nay dùng `danh_ba_o.tinh_o`, cùng đường tính với boot, vai và ngữ cảnh thật. Đọc theo lô, không nhân truy vấn theo 60 người.
6. B1 không đụng `after_migrate` cấp vai, không gọi thêm/gỡ vai hoặc lưu User. Bản vá chỉ dựng cấu trúc. Có ca quét mã giữ điều này.
7. Xem/soạn cùng cửa Cài đặt nhân sự. Phần giám đốc chỉ Giám đốc/Chủ công ty sửa, không tự sửa ngoại lệ. Khoá ghi tới cuối giao dịch; số phiên bản cũ phải từ chối, không ghi đè.

## B1 được triển khai

Hai bảng chính `Vagabond Bang Quyen`, `Vagabond Phan Cong Quyen`. Ba bảng con chứa dòng bộ phận, kiêm nhiệm, ngoại lệ. `phien_ban` tăng sau mỗi lần ghi. `nhom_da_sua` giữ cả dấu nhóm đã bỏ hết ô; `sua_ngoai_le` giữ phần người đã sửa. Đây là dấu soạn đề xuất, không phải snapshot áp dụng. Lịch sử dùng Version sẵn có.

Chỉ dịch vụ `quyen_bo_phan` được ghi, có ngữ cảnh nội bộ không nhận từ JSON. DocType không có quyền tài liệu; hook lọc và controller chặn cả đường API đọc, ghi, xoá. Khoá có tên cho toàn bảng giữ tới commit hoặc rollback; đọc lại bản trong khoá rồi so phiên bản. Mọi API ghi chỉ nhận POST.

Ô hiện nay đi qua `nhan_su.tinh_o_hien_nay` và chính `danh_ba_o.tinh_o`. Dữ liệu lô đọc vai hiệu lực Has Role, loại User, Employee, hồ sơ Nhân sự, gói đã lưu, người được giao brief/kế hoạch, người được chọn Tài chính và cấu hình quản lý. Huy hiệu đếm việc chờ và quyền DocType không tham gia phép tính ô nên không truy vấn lại cho từng người. Cửa cũ vẫn được dùng khi đọc các điều kiện này.

Chữ màn: **Quyền theo bộ phận**, **Đề xuất, chưa áp dụng**, **Đây là bản xem trước, chưa ai bị đổi quyền.** Danh sách có bộ lọc đếm, tìm người và mở chi tiết ô thêm/bớt theo phân hệ. Bộ phận có **Phân hệ được vào**, chọn cấp rồi tick. Chi tiết Nhân viên có **Bộ phận kiêm nhiệm**, **Ngoại lệ theo người**, người cấp và ngày cấp.

Các lựa chọn thận trọng khi triển khai:

- Quyền Chủ công ty theo nguồn `nguoi_dung.loi_leo_quyen`: gói Chủ công ty giữ System Manager; không đòi một vai mới tên Chủ công ty. Vai AP Giám đốc riêng lẻ không đủ cấp quyền giám đốc.
- Không dùng gói Giám đốc vận hành làm mẫu cho cả bộ phận. Người có vai giám đốc/quản trị cũng bị loại khỏi mẫu.
- Ngoại lệ của người đang bấm soạn được giữ nguyên, báo nhờ người khác xem. Người không đủ quyền bỏ qua phần giám đốc khi máy soạn, có thông báo cần Giám đốc/Chủ công ty xem; phần cũ giữ lại.
- B1 cấm tự sửa cả phân công kiêm nhiệm, và tự thêm ô qua nhóm bộ phận mình thuộc, để không lách luật tự thêm quyền. Soạn từ đầu giữ bộ phận kiêm nhiệm, chỉ dựng lại bảng và ngoại lệ trong phạm vi được sửa.
- Vai ngoài gói và profile giữ nguyên hoàn toàn. Xem trước B1 là chênh lệch ô, chưa phải danh sách vai sẽ gán/gỡ của B3.
- Danh sách lấy tài khoản nhân viên đang bật, gồm tài khoản web và người đã nghỉ nhưng tài khoản chưa khoá. Danh sách dài hiện 20 người trước, có nút xem thêm; số trên chip tính toàn bộ người.

## B2 còn phải làm

Lập danh sách cửa whitelist từng ô, phân biệt cửa đọc màn và API dùng chung. Gắn `duoc_vao` chỉ ở cửa riêng, giữ nguyên quyền thao tác và phạm vi. Ô chưa có cửa được đánh dấu **Chưa thu được**, không được thu khi áp dụng. Tiếp tục đo ma trận 14 gói và ngữ cảnh Brief/Kế hoạch/Tài chính/Tìm khách sỉ.

Ca bắt buộc: bỏ ô Chiến dịch nhưng giữ Sales User thì gọi thẳng cửa màn phải bị từ chối; thêm ô Chiến dịch chỉ cho đọc, không tự được lập/duyệt. Bỏ ô không làm hỏng API mà màn khác, quầy, ca làm hoặc ghi sổ đang dùng. Có ảnh 390px của Sales, Quầy, người giao hàng, Marketing, Bếp.

## B3 còn phải làm

Chỉ sau khi B2 đủ cửa, thiết kế lần áp dụng và snapshot vai. Giám đốc/Chủ công ty đọc danh sách người thêm/bớt ô và vai, xác nhận đúng phiên bản rồi mới áp dụng. Khoá toàn giao dịch, tái kiểm quyền người bấm, nguồn Nhân sự và vai hiện tại; thay đổi trong lúc duyệt thì yêu cầu xem lại. Không áp dụng nền lúc deploy.

Trước khi ghi vai, lưu nguyên trạng Has Role, profile và dấu nguồn. Vai gán tay ngoài phạm vi quản lý luôn giữ; vai trùng gói nhưng không chứng minh được nguồn thì không gỡ âm thầm. Không gỡ Administrator, không mất người quản trị cuối cùng. Quay lại theo lần áp dụng phải phát hiện quyền đã sửa sau đó, không đè thay đổi mới.

Khi trạng thái hiệu lực bật, thay mọi đường tự cấp lại: `after_migrate`, bản vá chạy lại `dong_bo_cau_truc`, `vai_cua_hang`, `nguoi_dung`, `moi_nhan_vien`, hồ sơ/biến động Nhân sự, hook User/Employee và lịch chạy. Trước hiệu lực giữ như cũ. Mời/đổi bộ phận/cấp dùng cùng phép tính sau hiệu lực. Phân nhóm PR tự đứng được; mỗi phần deploy không đổi quyền ai cho đến thao tác áp dụng được duyệt.

Rủi ro giữa ca: làm mới cache chỉ sau commit, lỗi áp dụng rollback toàn lượt, không thêm chặn ghi sổ/hoá đơn/nhận ca/chấm công, không gỡ vai dùng chung chỉ vì bỏ một ô. Cần bench giả có hai người thao tác, nguồn đổi lúc duyệt, rollback, ngoại lệ, vai lẻ và profile; không đụng người thật.

## Kiểm B1

- Khung: public set, cộng bộ phận/cấp riêng, bớt thắng, mẫu phổ biến và hoà, bỏ người quản trị khỏi mẫu, giữ phần sửa và nhóm rỗng, ngoại lệ đúng người, dấu người cấp/giờ máy chủ, cửa quyền, API tài liệu, POST, phiên bản, quét không ghi vai; nhập phép thuần khi không có Frappe/requests.
- Hành vi: `gia_lap_trang.js --quyen-bo-phan` chạy nguyên app, ba màn, 0/1/60 người, lọc/tìm/chi tiết, lưu, lỗi/thử lại. DOM giả không thay ảnh CSS.
- Bench đã đăng ký trong `kiem_that/cua.py`: soạn/soạn lại/từ đầu/sửa/đọc, từ chối phiên bản, cửa dịch vụ và frappe.client, tự sửa, dấu cấp, so vai/profile toàn hệ trước/sau, dữ liệu lô đối chiếu boot. Dữ liệu và khoá riêng, khung rollback dọn.
- Đột biến: bỏ cửa quyền, bớt thua, cấp lan bộ phận, bỏ phiên bản, ghi vai. Chạy trong RAM, không để mã hỏng trong repo.
- Ảnh: `cong_cu/ui_b/kich_ban_quyen_bo_phan_1128.cjs`, 12 cảnh ở 390x844, máy chủ giả. Người phụ trách chạy ngoài hộp cát; chưa thay việc nghiệm thu máy thật.


## Quyết định sau rà B1, ngày 28/12/2026

Quyết định này thắng mô tả B1 trước đó: người có vai Giám đốc, AP Giám đốc, Chủ công ty hoặc System Manager giữ nguyên mọi ô hiện nay, kể cả chưa xếp bộ phận và chính người soạn. Không soạn ngoại lệ cho họ, không cho sửa phân công quyền; bảng xem trước ghi Giữ nguyên.

Nhóm Quyền chỉ có một dòng mở màn con Quyền theo bộ phận. Màn con tự hiện người có thay đổi, chip theo thứ tự Tất cả, Chưa xếp bộ phận, Bị bớt, Được thêm. Một người có cả hai chiều được đếm ở cả hai và hiện cả hai số. Soạn lại có xác nhận, mặc định giữ phần sửa tay. Chi tiết quyền nhân viên nằm trong sheet; danh sách và ô tìm không bị đẩy xuống. Chữ đầu màn: Đây là bản xem trước, chưa ai bị đổi quyền. Không hiện lời kỹ thuật về cửa máy chủ.


## Rà loại 7 trên PR #1109, giữ v1130

Ba đường ghi `soan_de_xuat`, `luu_bo_phan`, `luu_nguoi` gọi chung `_kiem_hieu_dung` trong khoá, trước khi lưu. Hàm dùng `tinh_de_xuat` so quyền hiệu dụng từng người, gồm tất cả bộ phận và ngoại lệ. Người không phải Giám đốc/Chủ công ty không được thêm hoặc bớt ô bảo vệ của bất kỳ ai. Không ai tự tăng ô đề xuất của mình. Với lần soạn đầu, mốc tự tăng là ô hiện nay của người bấm; những lần sau là đề xuất đã lưu.

Soạn làm trên dữ liệu tạm, chưa lưu phân công trước khi kiểm. Nhóm vi phạm giữ dòng cũ và dấu đã sửa; phân công liên quan giữ bản cũ. Lần đầu chưa có dòng cũ thì bỏ ô vượt. Kiểm lại toàn bộ sau khi thu hẹp vì hai bộ phận cộng quyền. Câu trả về `thong_bao`, số `nhom_can_xem` được app hiển thị. Chọn giữ cả nhóm liên quan để ít thay đổi nhất, không tự đặt ngoại lệ bớt để lách luật.

Đã dựng hai ca đỏ trên mã head 6ca71b3e2b trước sửa: Accounts Manager thêm kiêm nhiệm có HNGD; người soạn tự lấy lại KIT qua soạn thường và từ đầu. Ca mới xanh; thêm kiểm bỏ kiêm nhiệm, sửa bảng ảnh hưởng người khác và lần soạn đầu. Đột biến bổ sung bỏ kiểm ô bảo vệ hiệu dụng, bỏ kiểm tự tăng hiệu dụng.

Rà bốn ca bench từ fixture tới dọn: dựng Role thiếu của gói Bếp và vai người soạn trước Role Profile/User, đăng ký dọn; để Frappe xử lý profile thật rồi kiểm vai đã trải xuống User. Vai tay ngoài profile có trên tài khoản người soạn riêng. Employee có ngày sinh, ngày vào, giới tính, công ty và trạng thái; dùng cách dựng Department hiện có của khung. Override User của app chỉ đổi thư, `send_welcome_email=0`; không thêm hook bỏ validation. Sau khi tạo User/Employee mới xoá cache vai và lấy mốc so sánh. Kiểm Website User vẫn là web. Dữ liệu đọc giới hạn ID của ca; singles cách ly Chấm công, Tài chính, Atelier và Cài đặt nhân sự. Khoá có tên riêng, nhả riêng sau ca vì rollback savepoint không phải cuối request. Mọi API B1 được bọc so Has Role/profile trước sau; frappe.client kiểm whitelist thật và quyền tài liệu thật. Ca lô đối chiếu vai tự động/boot và giới hạn truy vấn vẫn giữ.

Chưa tìm thấy mã nguồn Frappe trong repo, thư mục tạm hoặc cache đã kiểm. Chưa chạy bench trong máy này: chưa xác nhận trên đúng ERPNext v16 của CI việc Role Profile trải vai, Employee cập nhật User/web, bộ đệm vai và lớp decorator của frappe.client. Các phép kiểm fixture và bench được giữ để báo đỏ tại đúng bước nếu môi trường khác dự kiến. Không coi kiểm khung là bench đạt.

## B2a v1131: chuẩn bị cửa đọc

Nguồn hiệu lực duy nhất `quyen_vao.doc_chinh_sach_hieu_luc` luôn trả None trong B2. Chưa hiệu lực giữ cửa vai cũ và lời gọi app cũ; không có đường bật ngoài context manager của ca kiểm. Hằng `O_THU_DUOC` quản lý 12 ô theo hợp đồng. KH, BAIDANG, TIMSI, KHMKT, BRIEF chưa thu. Quyền thao tác và vai/profile giữ nguyên.

Tách bộ chọn Chiến dịch, danh sách Hiệu quả, đọc bản mẫu và hồ sơ CRM theo dòng gọi/sổ đồng ý/tin/bộ lọc. Cửa hồ sơ cũ giữ nguyên. Boot người bảo vệ vẫn có dấu chế độ; không tự cấp mọi ô. B3 chịu trách nhiệm con trỏ phiên bản, lưu nguồn phân công đã áp và vô hiệu cache sau commit.


B2a gắn 36 cửa whitelist cố định (26 cửa cũ, 10 cửa hẹp mới), cùng 3 cửa Trừ thẻ cũ giữ lối kế toán và huy hiệu danh sách gọi. Mã ô cố định ở máy chủ; không nhận mã ô hoặc người để mượn quyền từ HTTP. Các lõi tách ở ngay thân hàm cũ. Ba thao tác ghi Chiến dịch và hai thao tác ghi Zalo trả qua lõi sau kiểm thao tác, tránh cửa đọc thu hồi làm hỏng kết quả ghi; khi chưa hiệu lực vẫn giữ đường trả cũ. Nhập cục bộ chỉ giữ ở mô đun có phần phép thuần dùng khi thiếu Frappe. Bản app cũ tiếp tục gọi cửa cũ; app mới chỉ chọn cửa hẹp khi boot có phiên bản hiệu lực. Link sang Chiến dịch/Hiệu quả bị thu được ẩn; từ chối có nút Về trang chủ. Màn mới: không.

Tám nhóm kiểm theo hợp đồng gồm đối chiếu nền, thu/cấp đọc, bảo vệ/phân công, hồ sơ hẹp, giữ cửa ghi, hành vi app, quét nguồn và đổi người/phiên bản. Mẫu 26 thân hàm tại nền af3f49763d được lưu trong `mau_quyen_vao_b2a.json`, chạy cùng dữ liệu giả với bản mới và trích ra thư mục tạm khi kiểm; so kết quả, loại lỗi, lời lỗi và dấu vết truy vấn cho 14 gói cùng người chưa có vai. Đây là đối chiếu khung, không thay kiểm SQL/DocPerm trên bench. Ma trận danh bạ 14 gói và ngữ cảnh người tiếp tục dùng ca PR A.

Bench B2a đăng ký năm ca: gọi trực tiếp 39 cửa (36 cửa cố định và 3 cửa Trừ thẻ cũ) bị thu; thêm Chiến dịch chỉ đọc; bốn hồ sơ hẹp trên dòng giả thật; Hiệu quả chỉ đã chốt và mẫu Zalo chỉ đọc, đối chiếu thêm `frappe.client.get/get_list`. Fixture dùng lại bài học B1: Role thiếu dựng trước User/Profile, không giả định Employee giữ Website User, có savepoint của khung, dọn khoá riêng và so toàn bộ Has Role/profile. Các query nội dung chỉ trỏ bản ghi giả; không gọi Zalo/Meta. Chưa có môi trường bench trong hộp cát, cần chạy CI ERPNext v16 để xác nhận.

Kịch bản ảnh `cong_cu/ui_b/kich_ban_quyen_vao_b2a.cjs` có màn chỉ đọc 0/1/60 dòng và từ chối HTTP 403 ở khung 390 px. Đột biến chạy bằng `cong_cu/dot_bien_quyen_vao_b2a.py`, sửa trong bộ nhớ và luôn phục hồi; tách số ca hành vi khỏi quét cấu trúc. B2a chưa dựng cache server; kiểm thay chính sách giữa lần gọi không dùng allow cũ và lỗi nguồn không lùi về vai cũ. Cache theo request/site/user/phiên bản và con trỏ thật vẫn thuộc B3.


### Dọn app B2a

Không gán đè `frame`. Điều kiện ghi đặt tại nơi dựng HTML, dùng quyền thao tác cũ; `qvLoi` nhận `exc_type=PermissionError`, dùng chung lời báo và nút Về trang chủ. Bỏ fallback typeof trong mã sản phẩm; bộ giả lập nạp lẻ khai chế độ chưa hiệu lực. So HTML với nền af3f49763d: 12 màn x 3 nhóm vai x rỗng/lỗi, 72 cảnh.

Đã quét 75 mã điều khiển ghi sau (đếm mã điều khiển riêng, một mã có thể dùng nhiều dòng/nút):

| Phần | Mã điều khiển |
|---|---|
| CRM (gọi, nhóm, sổ, chiến dịch, hiệu quả, Zalo) | `crmsw`, `crmtuchoi`, `crmluu`, `crmhsdy`, `crmhslh`, `crmhskqc`, `crmlhluu`, `crmkq`, `crmkqluu`, `crmblmoi`, `crmxan`, `crmblluu`, `crmlapnhom`, `crmxlap`, `crmcdnew`, `crmcdchuahoi`, `crmcdbomon`, `crmcdmon`, `crmcdsl`, `crmcdluu`, `crmcdduyet`, `crmoathu`, `crmcdchot`, `crmcdkt`, `crmoagui`, `crmzlbat`, `crmzlcd`, `crmzlgiam`, `crmzlthu`, `crmzlkiem`, `crmzlluu`, `crmzlgui` |
| Mẫu Zalo | `mzmoi`, `mzthu`, `mzsao`, `mzgui`, `mzchen`, `mzbodoan`, `mzthemdoan`, `mzbobang`, `mzthembang`, `mzbonut`, `mzthemnut`, `mzxoa`, `mzLuu`, `mzGui`, `mzhoi` |
| Món đi kèm | `mdkchonnhom`, `mdkchon`, `mdksua`, `mdkdoi`, `mdkmoi`, `mdkluu`, `mdkMucLuu`, `mdkbat`, `mdklybo`, `mdklythem`, `mdkLuuCd` |
| Hôm nay | `hncd`, `hndk`, `hnbq`, `hnxl` |
| Quảng cáo Meta | `qcmDoc`, `qcgap`, `qcgdd` |
| Lãi Food App | `glqmo`, `glqlap` |
| Giảm giá | `ggalap`, `ggaGui`, `ggaSua`, `ggaHuy`, `ggaDung`, `ggaDuyet`, `ggaTra`, `ggaCai` |

Các nút vốn có cờ máy chủ giữ cờ cũ (duoc_lap, duoc_duyet, duoc_ap, sua, quyen). Form Lãi Food App còn đệm cũng kiểm duoc_lap trước khi dựng. Hồ sơ CRM vẽ lại sau Xem thêm vẫn kiểm tại hàm dựng, không xoá DOM sau frame. Đột biến bỏ điều kiện nút Đồng ý nhận tin chạy trong VM, bắt bằng ca hành vi.


### Rà đủ cửa Trừ thẻ trong Quảng cáo Meta

Góp ý P2 trên ebf09adf9f đúng: tab Trừ thẻ còn ba cửa đọc danh sách, hồ sơ và biên lai chỉ kiểm vai. Giữ v1131. Thêm `danh_sach_qc`, `xem_qc`, `tai_bien_lai_qc` với mã QCMETA cố định. Ba API cũ cũng chặn Marketing đã bị thu ô, nhưng giữ lối kế toán theo vai đọc cũ (Việc cần làm gọi `qmtHoSo`; DSMETA không trực tiếp gọi ba API này). Không lấy lối vào do client khai để quyết quyền máy chủ. App chuyển cửa theo lối mở; chưa hiệu lực dùng API cũ. Tham số lối mở được giữ qua vẽ lại và bản soạn dở.

PDF/ảnh/HTML qua cùng cửa biên lai, chỉ nhận hồ sơ; File phải có URL trùng trường biên lai và cùng doctype, tên hồ sơ. Không nhận ID File để mở tệp khác. Hai API `crm.ds_sales` và `crm.ds_ctkm_ma` chỉ được màn soạn Chiến dịch gọi, nên cùng gắn CRMCD; quyền lập/duyệt vẫn kiểm riêng. Giữ DocPerm và cơ chế tải File của Frappe như hợp đồng B2a; kiểm này không thay quyền Desk độc lập. Lõi gửi/duyệt đọc sau kiểm thao tác cũ, không đi ngược cửa đọc đã thu. Lỗi ghi chỉ báo và giữ màn đang soạn; lỗi đọc dùng `qvLoi`.

`quet_cua_b2a.cjs` đọc AST toàn bộ bep, lần theo callback/hàm xuyên tệp, cả API ghép tiền tố, đối số helper, fetch và tải lên. Danh sách đã rà nằm trong `cua_doc_b2a.json`: 117 API riêng gồm 39 cửa đã gắn, 18 cửa đọc/mở dùng chung, 55 thao tác và 5 API xác thực/tải lên. Trước sửa có 114 API; phần chênh đọc là 23, gồm 18 cửa dùng chung có lý do cụ thể, 3 cửa Trừ thẻ và 2 bộ chọn riêng của Chiến dịch đã sửa. Các lối đọc dùng chung gồm KH/Quầy, KM, bộ chọn món và xuất danh sách qua adapter; không gắn một ô lên những lõi này. GET HTML làm mới CSRF được khai riêng. Mỗi lời gọi động và đối số nơi gọi cũng được đối chiếu; thêm API chưa khai phải làm ca đỏ, không tự suy “thao tác ghi” từ tên hàm.

Ca tái hiện Trừ thẻ đã đỏ trên mã cũ trước khi sửa. Mẫu ba thân hàm nền ebf09adf9f trong `mau_meta_b2a.json` so kết quả, lỗi và dấu vết truy vấn của cả cửa cũ/mới khi chưa hiệu lực: 3 cửa x 5 nhóm vai x 3 tình huống, 45 tổ hợp. Bench bổ sung dòng và tệp PDF riêng, Marketing bị thu, kế toán vẫn đọc, cấp riêng ô không mở cờ lập/duyệt, gửi ID tệp khác và URL gắn sai cha; so vai/profile sau từng lời gọi. Dữ liệu chỉ của ca; Role thiếu tạo trước mốc so, không mạng Meta. Bench mới cần CI chạy lại, không suy kết quả từ lần 1.124 ca của head trước sửa.

## B3a: phần nền đang viết, chưa được áp dụng

Quyết định được duyệt: ảnh chụp phân công cố định; tắt/quay lại không mở lại cấp bù; giữ cấp ban đầu một lần cho tài khoản thật sự mới. Chỉ dùng dấu DB trong Single, không ghi site config từ web worker. Không đưa các quyết định kỹ thuật này vào quy-tac-da-chot.md.

Mốc phần nền trước mẩu A (đã được phần bên dưới thay thế): phép thuần chụp, kiểm nội dung, danh tính theo creation của User, phạm vi từng đợt, mã xem trước chuẩn hoá, so chênh lệch; hai doctype chỉ đọc trên Desk cho System Manager/Giám đốc, controller cấm ghi trực tiếp; bộ đọc dấu nhớ trong request, lỗi DB/JSON ngừng cấp bù. Nguồn này CHƯA được nối với cửa đọc hoặc đường cấp vai của sản phẩm. Không có API kích hoạt trong bản đang viết.

Tại mốc phần nền, chưa hoàn tất: dịch vụ xem trước/áp dụng/quay lại/tắt/lịch sử và cứu hộ; khoá chung B1/B3 và kiểm sau khoá; ảnh chụp từ dữ liệu HR theo lô; người bảo vệ theo vai hiện tại trên cửa thực tế; override User/Role Profile; dấu cấp ban đầu một lần và mọi đường cấp bù; bench cách ly hai kết nối và dọn finally; version/sổ tay v1132. Không coi các ca thuần hoặc hai doctype là bằng chứng hoàn thành B3a, không đưa bản này đi phát hành.


### B3a mẩu A: dịch vụ và cửa đọc

Đã có xem trước cho áp dụng/quay lại/tắt, mã băm toàn đầu vào/kết quả, lịch sử, trạng thái, cứu hộ console không whitelist. Dịch vụ ghi POST, kiểm đúng cửa giám đốc B1. Mẩu B đã hoàn tất chốt cấp bù nên `CHAN_AP_DUNG_CHO_NGUNG_CAP_BU=False`; áp dụng và quay lại vẫn cần trường cấp ban đầu đã migrate. Chưa có màn áp dụng.

Khóa dùng chung `vgb_b1_` cộng tên đề xuất B1. Điểm ghi phải là yêu cầu riêng, từ chối nếu transaction đã ghi; rollback giao dịch chỉ đọc trước khi chờ GET_LOCK để bỏ read view cũ. Không đọc dữ liệu nghiệp vụ trước khi đã giữ khóa. Sau khóa, đọc lại toàn bộ đầu vào và kiểm mã xem, phiên bản, thế hệ. Nhả khóa sau commit/rollback, lỗi ghi rollback cả sự kiện/con trỏ. Khoa_bam duy nhất, cùng người/nội dung trả kết quả cũ; dùng lại cho yêu cầu khác bị từ chối. Không có commit giữa lượt ghi.

Bộ đọc dấu DB thêm một SQL mỗi request có dấu hợp lệ, nhớ riêng request; mất dòng dấu cần kiểm lịch sử như mục v1134. Các mẫu kết quả/lỗi B1/B2a giữ nguyên. Ca kiểm mới đo riêng chi phí +1 SQL này, không sửa mẫu kết quả. Khi hiệu lực, nội dung đệm theo thế hệ và ID, danh tính creation/enabled đọc hiện tại một lần/người/request; người bảo vệ kiểm vai hiện tại. Sự cố chỉ chặn phạm vi ghi trong dấu, thiếu phạm vi mới khoanh theo tập hỗ trợ của mã; boot cùng phạm vi với cửa. Tắt khẩn cấp không cần giải mã payload hỏng, vẫn cần DB ghi lịch sử và dấu hoạt động.

Ca quét B2 “bộ đọc luôn return None” đã được thay bằng kiểm bộ đọc nối đúng dấu; chốt tạm được gỡ sau mẩu B. Đây là thay đổi hợp đồng B3, không đổi các mẫu đối chiếu B1/B2a. Chưa xác nhận giao dịch, callback và hai kết nối trên ERPNext thật; việc đó thuộc mẩu bench.

### B3a mẩu B: ngừng cấp bù

Hai helper `_gan_vao_ho_so`, `_luu_lai_nguoi_dung` đều có chốt riêng khi gọi trực tiếp. `_dung_vai` vẫn tạo định nghĩa Role. Chỉ hai helper migrate giữ khóa B1/B3 tới commit/rollback, chờ tối đa 2 giây; hết hạn bỏ cấp bù và ghi log. Dấu được đọc bằng current read sau khóa, không rollback giao dịch đang tạo hồ sơ. User.save không lấy khóa này và không ném lỗi bận quyền; cấp ban đầu chỉ khóa dòng User để chống cấp hai lần.

Đã đối chiếu core version-16 do chủ repo cung cấp: User.validate gọi move_role_profile_name_to_role_profiles trước populate_role_profile_roles, sync_role_profile_name sau đó. Override giữ nguyên vai trên tài liệu khi liên kết profile không đổi; so với get_doc_before_save của Frappe, chỉ thiếu mới đọc User trong DB, không tin flags client. Chưa từng bật, User mới và STANDARD_USERS vẫn gọi super. Đổi tập liên kết profile trong chính lần lưu vẫn gọi super. Role Profile.update_all_users gọi user.save; không đổi liên kết nên không trải vai trở lại. Không monkey-patch lõi.

Trường User `custom_vgb_cho_cap_quyen` ẩn, chỉ đọc, mặc định 0, không copy. Máy chủ chỉ đặt 1 lúc tạo User sau khi đã bật; không hồi tố. Xếp gói tự động tiêu thụ dấu một lần; lưu vai/profile khác hoặc dùng `_dat_vai` có chủ ý xóa dấu, kể cả gói vốn đã đúng. Các callback HR đi chung xep_goi_nguoi_moi; đổi email không tự thu gói cũ sau khi đã bật. Mời/huỷ PNS và quản trị xếp gói/vai vẫn giữ cửa cũ. Người được mời từ trước chưa có quyền được báo “Tài khoản này chưa có quyền, mở Người dùng để xếp gói”, không ném lỗi chặn duyệt.

Hằng chặn tạm của mẩu A chuyển False; API áp dụng/quay lại vẫn từ chối khi chưa migrate trường vé. Bản vá chỉ dựng trường, không tự bật chính sách. Mẫu lõi v16 và xep_goi v1131 nằm trong bộ khung; mẫu v1131 so cùng dữ liệu, kết quả, ghi gói và rollback, không nới đáp án cũ. Danh sách quét nguồn `cua_cap_vai_1132.json` ghi từng chỗ và lý do; thêm lời gọi chưa khai làm ca đỏ. Đã viết bench hai kết nối ở mẩu C; chưa xác nhận trên ERPNext thật trong hộp cát, chưa làm màn.


### v1134: cứu hộ dấu, người mới và bench mẩu C

User.save không lấy khóa toàn cục, không phát sinh lỗi bận quyền. Chưa từng bật gọi super; so profile với get_doc_before_save, chỉ thiếu mới đọc DB. Cấp ban đầu và đổi tài khoản đọc dấu thường; cấp một lần khóa riêng dòng User. Chỉ hai helper migrate dùng khóa chung có hạn.

Dấu JSON hỏng hoặc mất Single nhưng còn lịch sử là sự cố đã từng bật. Tắt thường và tắt khẩn cấp phục hồi thế hệ bằng max lịch sử + 1, luôn lớn hơn số thế hệ còn đọc được. Dấu hợp lệ vẫn tốn một SQL/request. Khi không có dấu, phải đọc thêm metadata và max lịch sử: tổng 2 lượt đọc trước migrate, 3 khi đã có doctype; đây là ngoại lệ so với giới hạn +1 trước đó để không cấp bù sau sự cố mất dấu. Ca kiểm đếm cả các lượt này, không thay hàm đọc lịch sử bằng giá trị giả. Không suy rằng mất dòng nghĩa là chưa từng bật.

Người chưa có trong ảnh chụp, creation khác hoặc từng bảo vệ nay hết vai bảo vệ đi cửa vai cũ, boot giữ ô cũ tới lần áp dụng kế. Tài khoản tắt vẫn bị từ chối. Xem trước và trạng thái trả số người chưa có trong bản, cờ đề xuất đã đổi (so cả nguồn phân công hiện tại). Chưa có màn mới.

Bench B3a chạy trên kết nối riêng trong luồng, giữ nguyên kết nối/savepoint của nen; chủ repo duyệt commit riêng cho fixture. Single và tên bảng đề xuất riêng; lịch sử chỉ đọc khóa bấm của ca; doc_nguoi giới hạn người giả B1. Dọn finally cả bản ghi do hook tạo (ghi nhận ngay sau db_insert), User Permission, mặc định tài khoản, Version, các bảng con và bản hiệu lực; kiểm sạch lại bằng read view mới sau commit. Bộ phận giả chỉ phục vụ Link, chèn trực tiếp để không chạy NestedSet đổi cây bộ phận thật. User, Employee và Role Profile vẫn chạy validate thật. Ca chạy hai lượt; hai kết nối dùng cùng mã xem, chỉ một lượt được thắng. Đây là mã bench chờ CI, không phải kết quả đã chạy ERPNext thật trong hộp cát.


### v1134: màn áp dụng trong Quyền theo bộ phận

Cài đặt nhân sự dùng màn con hiện có. Dải trạng thái và lịch sử đọc theo cửa Cài đặt nhân sự; cờ `duoc_ap_dung` do máy chủ nhận diện Giám đốc/Chủ công ty, AP chỉ xem. Sheet chỉ nhận số phiên bản, mã xem, người thay đổi và tên mục; không gửi ảnh chụp/nguồn phân công. Xác nhận một lần, không nhập phiên bản. Mỗi lượt xem giữ một khoa_bam để gửi lại sau mất mạng; lệch phiên bản phải tải lại và người dùng bấm lại. Lỗi ghi giữ sheet. Quay lại và tắt mở từ lịch sử; tắt không phục hồi cấp bù.

Sau migrate, truong_tu_them.dung khởi tạo dấu chưa bật dưới khóa chung, chỉ khi chưa có dòng dấu và chưa có lịch sử (current read). Không sửa JSON hỏng hoặc mất dấu còn lịch sử. Dấu ban đầu giúp đường chưa bật trở lại một SQL/request.

Màn mới: không. Bộ lọc sheet chỉ gồm Tất cả/Thêm/Bớt theo đề bài; không thêm bộ lọc ngày/nguồn vì đây là một lần xem trước cố định. Kịch bản 390 có chín cảnh dữ liệu giả; cần chụp ngoài hộp cát để xác nhận bố cục.
