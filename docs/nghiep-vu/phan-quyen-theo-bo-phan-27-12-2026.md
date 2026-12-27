# Làm lại phân quyền theo bộ phận (đề bài cho Codex, 27/12/2026)

## Tóm tắt nghiệp vụ
- Vấn đề: anh Việt thấy nhân viên Sales vẫn thấy phân hệ Marketing, shipper thấy Sản xuất, Xuất kho. Anh nhận xét quyền và nút "đang rất chồng chéo".
- Việc cần làm: một nơi duy nhất quyết định ai vào phân hệ nào, khai theo BỘ PHẬN ở Nhân sự. Máy tự gán vai ERPNext theo bộ phận và cấp quản lý. App chỉ vẽ ô máy chủ cho phép.
- Kết quả anh sẽ thấy: đổi bộ phận một người ở Nhân sự là màn của người đó đổi theo. Không còn ai phải đi tick vai lẻ.
- Phân vai đợt này (anh Việt 27/12/2026): Claude soạn hướng, Codex viết mã, Claude rà, anh duyệt.

## Hiện trạng đo trên main 27ac0197f (v1094)
Năm nơi cùng quyết định "ai thấy gì", không nơi nào biết nơi kia:
1. Gói chức vụ `nguoi_dung.GOI`: 14 gói, mỗi gói là một bộ vai ERPNext. v900 tự xếp gói bậc thấp theo bộ phận khi mời (`xep_goi_nguoi_moi`).
2. Trang chủ `vagabond/public/js/bep/02-trang-chu.js` hàm `tcDungHtml`: mỗi khối ô có điều kiện riêng (`isSales()`, `isBep()`, `hasRole(...)`). Toàn app có 84 lần gọi `hasRole(` và 20 danh sách vai riêng (`CRM_XEM`, `BD_QUYEN`, `QCM_QUYEN`, `GL_QUYEN`, `MDK_QUYEN`...).
3. `VGB_NHOM` (cùng tệp) gom ô vào phân hệ. Chỉ xếp chỗ, nhưng phân hệ hiện khi có ít nhất một ô, nên một ô không điều kiện kéo cả phân hệ ra.
4. Máy chủ: 193 tệp Python gọi `frappe.get_roles`, mỗi mô đun tự giữ danh sách vai. Chỉ `quyen_phan_he.py` (Thu mua) và `vagabond.khung.ds.danh_ba` (phân hệ Danh mục) là mẫu "máy chủ quyết, màn chỉ vẽ".
5. Bộ phận: `Employee.department`, `User.custom_phong_ban`, hồ sơ nhân sự; đọc và đổi qua `vagabond.bo_phan_ns` (`ds`, `luu`). Cấp quản lý: `moi_nhan_vien.CHUC_VU` (Nhân viên, Quản lý bộ phận, Quản lý điểm bán, Quản lý nhân sự). Chức danh (`Employee.designation`) KHÔNG cấp quyền.

Ma trận đo bằng app thật (`/mnt/project-files/phan-quyen-phan-he/nguon/matran.cjs`, chạy giao diện với vai từng gói):
- Gói Sales thấy 7 ô Marketing (Nhóm khách, Sổ đồng ý, Chiến dịch, Hiệu quả chiến dịch, Tin Zalo tự động, Mẫu tin Zalo, Bài đăng mạng xã hội). Gói Quầy thấy 6 ô đó.
- Người chưa có gói và gói Shipper vẫn thấy 9 phân hệ: Đặt hàng, Sản xuất, Nhập kho, Xuất kho (6 ô), Kiểm kê, Bán hàng (Kiểm bánh), Khách hàng & Marketing (Đề xuất món), Danh mục, Cài đặt.
- Gói nào (trừ Shipper, Nhân sự) cũng có vai "Bộ phận đặt hàng" và "Kiểm kê viên".

## Mô hình đích
1. **Danh bạ ô một nơi, ở Python.** Mỗi ô: mã (`KBD`, `CRMCD`...), tên hiện, phân hệ, nhóm trong phân hệ, và "ai cũng vào" hay không. Thay phần `keys` của `VGB_NHOM` và các điều kiện rải trong `tcDungHtml`. Mã ô giữ nguyên để link và ô ghim cũ không gãy (`duong_app.py`).
2. **Bảng quyền theo bộ phận.** Mỗi Bộ phận (Department) tick các phân hệ được vào, mở rộng tới từng ô khi cần. Cộng thêm theo cấp quản lý (ví dụ Quản lý điểm bán thấy thêm Báo cáo). Ngoại lệ theo người (thêm hoặc bớt) có ghi ai cấp, ngày nào.
3. **Sửa ở màn đã có:** Nhân sự, Cài đặt nhân sự, "Bộ phận và người phụ trách" (nơi đã khai chức danh từng bộ phận). KHÔNG vẽ màn mới. Nút ⚙ "Ai được vào" trong từng phân hệ (anh chọn 18/12/2026) chỉ là lối tắt mở đúng phần đó.
4. **Máy chủ trả danh sách ô được vào** (giống `danh_ba`). Trang chủ, ô tìm, ô ghim chỉ vẽ ô có trong danh sách. Bỏ dần `hasRole` ở trang chủ.
5. **Vai ERPNext suy ra từ bảng.** Mỗi ô khai bộ vai ERPNext cần để làm việc ở ô đó. Đổi bộ phận, đổi cấp quản lý, mời nhân viên, phiếu biến động: máy tính lại vai và gán, gỡ. `GOI` thành dữ liệu nội bộ (bộ vai mẫu), người dùng không chọn gói nữa.
6. **Chặn thật ở máy chủ** bằng một hàm chung `duoc_vao(ma_o, user)`, gọi ở cửa các hàm whitelist của từng màn. Hàm này CHỈ thay quyền VÀO màn. Quyền thao tác trong màn (lập, duyệt, chi, xoá: ví dụ `crm.CRM_LAP`, `CRM_DUYET`) và phạm vi bản ghi (chỉ phiếu của mình, của kho mình) giữ nguyên ở từng mô đun hoặc khai riêng từng thao tác; được vào ô Chiến dịch không có nghĩa được lập hay duyệt chiến dịch (Codex #1085).
7. **Điều kiện theo người vẫn giữ:** có ô hiện theo việc được giao hoặc người được chỉ định, không theo vai: Brief thiết kế (`brief_thiet_ke.co_brief`, người được giao brief), Kế hoạch marketing (`ke_hoach_marketing.co_ke_hoach`, người có việc), Tài chính (`tai_chinh.co_quyen`, người giám đốc chọn), Tìm khách sỉ. Danh bạ ô khai được "điều kiện người" gọi các hàm này; bảng bộ phận không thay được chúng (Codex #1085).

## Luật anh đã chốt, phải giữ
- Ai cũng vào, kể cả người chưa xếp bộ phận: mục Của tôi (Chấm công, Lịch làm, nút lớn đầu phân hệ Nhân sự, 01/12 và 08/12; thiếu ô này nhân viên mới không vào ca được), Thanh toán nội bộ và Yêu cầu mua (Đặt hàng, 19/08), Đề xuất món mới (07/12), Thiết bị và bảo trì, Báo máy hỏng (16/12, 17/12), Tài khoản, Thông báo, Nhận tin việc qua Zalo, Hoa hồng giới thiệu của mình.
- Nhận bánh đầu ngày không khoá theo quyền kho (quầy nhận bánh).
- Sales và Quầy không thấy ô Marketing (27/12). Anh chọn tách: phân hệ "Khách hàng" (Hôm nay, Danh sách gọi, Tra cứu khách, Tìm khách sỉ) và phân hệ "Marketing" (chiến dịch, Zalo, bài đăng, quảng cáo, Food App, món đi kèm, kế hoạch, brief).
- Kế toán vẫn thấy Thu mua (18/08). Giám đốc vận hành không xem tài chính, không duyệt chi (19/12).
- Chỉ Giám đốc, Chủ công ty cấp quyền giám đốc; không ai tự thêm quyền cho mình (22/12, PR 927).
- "Bộ phận" luôn lấy từ Department của Nhân sự, không tự đặt danh sách (17/12).
- Không dựng chỗ chặn ghi sổ, xuất hoá đơn, nhận ca. Đổi quyền chỉ đổi ô thấy và cửa máy chủ của màn.
- Nhân viên tài khoản web (Website User) vẫn phải hiện ở Quản lý người dùng (v900).
- Anh chốt 27/12/2026 ("Đồng ý"): hiện mỗi lần cập nhật site, máy tự cấp lại các vai anh đã gỡ tay trên Desk. Khi bảng quyền theo bộ phận chạy (PR B) thì BỎ HẲN việc tự cấp lại này: quyền chỉ theo bảng bộ phận (cộng ngoại lệ theo người có ghi ai cấp). Cập nhật site không được thêm vai cho ai ngoài bảng.

## Chia việc, mỗi PR không đổi điều không định đổi
- **PR A (không đổi ai thấy gì):** danh bạ ô ở Python, hàm trả ô được vào tính từ vai VÀ các điều kiện theo người ở điểm 7, trang chủ vẽ theo danh sách đó. Ca kiểm: ma trận 14 gói × mọi ô trước và sau BẰNG NHAU (đã có phần tách Khách hàng và Marketing của PR #1088); ca bench hai tài khoản cùng vai nhưng một người được giao brief, việc kế hoạch, được chọn xem Tài chính: danh sách ô và quyền gọi màn khác nhau đúng như trước.
- **PR B:** bảng quyền theo bộ phận trong Cài đặt nhân sự, máy tự gán vai theo bộ phận và cấp quản lý, VÀ cửa `duoc_vao` ở máy chủ cho mọi màn mà bảng cho phép bỏ (Codex #1085: bỏ ô Chiến dịch của Sales mà máy chủ vẫn nhận `Sales User` thì API vẫn đọc được). Ô nào chưa có cửa máy chủ thì bảng chỉ hiện "chưa thu được", không cho bỏ. Bản vá dựng bảng ban đầu từ gói đang có của từng bộ phận (in danh sách người sẽ đổi quyền để anh duyệt trước khi chạy). Ca bench: bỏ quyền ô nhưng giữ vai bán hàng, gọi thẳng API của màn thì bị từ chối; được thêm ô Chiến dịch thì xem được nhưng gọi API lập, duyệt bị từ chối.
- **PR C:** nút ⚙ trong phân hệ (lối tắt tới bảng), gỡ dần các danh sách vai xem rải ở máy chủ còn sót.

## Kiểm
- Ca kiểm khung: ma trận gói × ô, mỗi luật "ai cũng vào" ở trên một ca.
- Ca bench: vai thật trên ERPNext, tài khoản giả, không đụng người thật. Đổi bộ phận một tài khoản giả thì vai đổi đúng, đổi lại thì về như cũ.
- Ảnh 390 px trang chủ của Sales, Quầy, Shipper, Marketing, Bếp trước và sau.

## Anh đã chốt (27/12/2026 15:48)
1. Một người ở hai bộ phận (ví dụ quản lý kiêm quầy): cộng quyền của cả hai bộ phận.
2. Người chưa xếp bộ phận: chỉ thấy các ô "ai cũng vào" ở trên (có Chấm công).

## Cách giao việc
- Codex viết mã trên máy anh Việt, mỗi PR một nhánh `codex/phan-quyen-<a|b|c>` từ main mới nhất, theo luật AGENTS.md (số phiên bản, sổ tay, cổng kiểm, bàn giao).
- Claude rà từng PR theo sổ mẫu lỗi và ma trận gói × ô. Merge, deploy chỉ khi anh cho đúng PR.
- Phần tách Khách hàng và Marketing do Claude làm trước ở nhánh `claude/tach-khach-hang-marketing`. PR A dựng trên main đã có phần đó.
