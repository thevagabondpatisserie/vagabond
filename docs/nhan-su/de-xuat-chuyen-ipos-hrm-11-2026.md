# Đề xuất chuyển Nhân sự từ iPOS HRM sang app Vagabond

Bản 28/11/2026, cập nhật 03/12/2026 theo các điểm anh Việt chốt 30/11 và 03/12 (mục 10). Phần hồ sơ, onboard, chấm công, lịch, duyệt, bảng công đã có trên app tới bản 706; các mục dưới đây giữ làm hồ sơ thiết kế. Đi chung PR với đề xuất hoa hồng (`docs/de-xuat-chinh-sach-hoa-hong-11-2026.md`) vì giờ công và hồ sơ nhân viên ở đây là đầu vào của phiếu KPI.

Repo công khai: tên người trong ảnh vẽ là tên giả, giờ giấc là ví dụ. Không ghi tên wifi, mã thiết bị, lương của ai.

## 1. Tóm tắt cho anh Việt

- **Vấn đề:** chấm công, xếp lịch, đơn từ đang nằm ở iPOS HRM, tách khỏi ERP, chia hai app (nhân viên và quản lý), hơn 45 ô chức năng. Giờ công cho thưởng phải nạp tay.
- **Việc sẽ làm:** tự dựng gọn trong app Vagabond, không cài Frappe HR (anh Việt đổi hướng 30/11; trước đó định dùng Frappe HR làm phần máy phía sau). Màn bấm hằng ngày đặt trong mục **Nhân sự** của app: **một app**, tài khoản quản lý tự thấy thêm ô Cấp quản lý duyệt đơn, không cần app thứ hai.
- **Kết quả sẽ thấy:** nhân viên chấm công bằng một nút; quản lý duyệt mọi loại yêu cầu ở một chỗ; kế toán khoá bảng công tháng và xuất gửi Phòng Nhân sự; phiếu KPI tự lấy giờ công.
- **Anh đã chốt (27 và 28/11):** thay iPOS HRM bằng phần nhân sự trên ERP (lúc đó định dùng Frappe HR, tới 30/11 đổi sang tự dựng); màn nhân viên làm trong app Vagabond; tối giản, một app cho cả nhân viên và quản lý; lương giai đoạn đầu vẫn để Phòng Nhân sự tính, ERP chỉ xuất bảng công; chấm công kiểm wifi công ty cộng định vị; khuôn mặt làm trước bước lưu ảnh, tự so ảnh làm sau; danh sách nhân viên lấy trước từ danh sách tài khoản; 6 ô theo phương án A; câu chữ theo bản vẽ 2.
- **Anh chốt thêm 28/11:** giữ y ba cách tính của iPOS ở mục 4; Xin đi muộn, Xin về sớm tối đa 3 lần mỗi tháng và tự sửa được trong Cài đặt; đường mạng các điểm có địa chỉ cố định; mẫu văn bản đồng ý dùng ảnh khuôn mặt do Claude soạn (`mau-dong-y-du-lieu-cham-cong.md`); danh sách nhân viên lấy từ iPOS HRM.
- **Anh chốt tối 28/11 (lần 2):** duyệt mẫu đồng ý dữ liệu chấm công, nhân viên đọc và ký ngay trong app; người phụ trách quầy, bếp có khoản thưởng riêng, tự cài được.
- **Anh chốt 30/11:** chấm công tự dựng, không cài Frappe HR; hồ sơ nhân viên đang làm lấy bằng tệp Xuất Excel của iPOS HRM tải lên app.
- **Anh chốt 03/12:** xem mục 10 (đổi tên ô Duyệt, gom Cài đặt, xuất Excel, mẫu lịch, bốn tính năng thêm).
- **Còn chờ anh:** duyệt ảnh bản vẽ của các màn ở mục 10 trước khi viết code.

## 2. Bảy ô mới trong mục Nhân sự

![Mục Nhân sự sau khi thêm 6 ô](anh/0-sau-o-nhan-su.jpg)

| Ô | Ai thấy | Việc |
|---|---|---|
| Chấm công | Mọi người | Vào ca, ra ca bằng một nút. Cũng là nút lớn ở Trang chủ |
| Lịch làm việc | Mọi người | Ca của tôi, phép còn, gửi yêu cầu theo từng ca |
| Cấp quản lý duyệt đơn (tên cũ: Duyệt, anh đổi 03/12) | Quản lý trở lên | Mọi yêu cầu chờ duyệt ở một danh sách |
| Xếp lịch | Quản lý trở lên | Xếp ca theo tuần cho điểm mình quản |
| Bảng chấm công | Quản lý xem điểm mình; Kế toán khoá kỳ và xuất | Theo dõi trong ngày, tổng hợp công tháng |
| Nhân viên | Kế toán, giám đốc | Hồ sơ, điểm làm, bộ phận, người duyệt yêu cầu, nhóm thưởng |
| Cài đặt nhân sự | Kế toán, giám đốc | Mọi cài đặt ở mục 7 (anh Việt chốt 28/11: mọi phần đều tự cài được) |

Năm ô đang có (Tuyển dụng, Duyệt KPI và hoa hồng, Bảng chỉ tiêu và bậc hoa hồng, Điểm KPI của tôi, Hoa hồng giới thiệu) giữ nguyên.

## 3. Màn bên trong (bản vẽ 2)

| Ảnh | Màn |
|---|---|
| ![](anh/1-man-cham-cong.jpg) | **Chấm công.** Nút tự đổi Vào ca / Ra ca. Ba điều kiện hiện trước khi bấm: Wifi công ty, Đúng vị trí, Thiết bị đúng. Thiếu điều kiện nào thì hiện đỏ kèm cách xử lý. Dòng "Quên chấm ra" bấm vào mở sẵn Bổ sung công |
| ![](anh/2-man-chup-anh.jpg) | **Chụp ảnh khi chấm.** Lần đầu chụp ảnh đăng ký, quản lý duyệt. Đổi điện thoại thì gửi quản lý duyệt thiết bị mới |
| ![](anh/3-man-lich-lam-viec.jpg) | **Lịch làm việc.** Phép năm còn và hạn mức tháng ở đầu màn. Mỗi ca một dòng có nhãn màu kèm chữ. Lọc Tuần này, Tuần sau, Cả tháng, Yêu cầu của tôi |
| ![](anh/4-man-gui-yeu-cau.jpg) | **Chạm vào ca:** 6 loại yêu cầu (Xin nghỉ ca, Xin đi muộn, Xin về sớm, Đổi ca, Nhờ làm thay, Bổ sung công), chọn bằng nút bấm, chỉ gõ lý do |
| ![](anh/5-man-duyet.jpg) | **Cấp quản lý duyệt đơn** (ảnh vẽ ngày 28/11 còn ghi tên cũ Duyệt). Ba hàng lọc (trạng thái có đếm, loại yêu cầu, khoảng ngày). Thẻ đủ thông tin để quyết: phép còn, hạn mức, lý do, cảnh báo ca thiếu người. Từ chối bắt ghi lý do |
| ![](anh/6-man-xep-lich.jpg) | **Xếp lịch.** Chọn điểm làm và bộ phận, xếp theo từng ngày, chấm đỏ báo ngày còn ca thiếu người. Chép tuần trước, Gửi lịch cả tuần |
| ![](anh/7-man-bang-cham-cong.jpg) | **Bảng chấm công.** Hôm nay, Tuần, Tháng. Người cần chú ý đứng đầu. Kế toán khoá kỳ, xuất gửi Phòng Nhân sự |
| ![](anh/8-man-nhan-vien.jpg) | **Nhân viên.** Danh sách có ô tìm, lọc trạng thái và điểm làm. Hồ sơ chỉ giữ thứ cần dùng. Cho nghỉ việc hỏi lại kèm hậu quả |

## 4. Giữ theo cách iPOS HRM của tiệm đang chạy

Đọc trực tiếp trên iPOS HRM ngày 28/11/2026, chỉ xem, không sửa.

- **Tên gọi:** Đi muộn, Về sớm, Quên chấm vào, Quên chấm ra, Nghỉ phép, Nghỉ không phép, Ca phát sinh, Trùng thiết bị. Tên sáu loại yêu cầu giữ như iPOS.
- **Ca gắn theo bộ phận:** Phục vụ có Full Sáng 06:00 - 14:30, Full Tối 12:30 - 21:00, Part Sáng, Part Tối; bếp có Pastry 1, Pastry 2, Baker 1, Baker 2. Khai lại y như vậy.
- **Loại ngày nghỉ:** 8 loại đang dùng (phép năm theo nhóm, nghỉ không lương, nghỉ lễ). Mỗi loại có tổng ngày và hạn mức tháng; khai lại y như vậy.
- **Cách tính đang bật, giữ nguyên (anh chốt 28/11):**
  - làm nhiều chi nhánh;
  - hai ca nối tiếp thì tự vào ca sau;
  - chấm khi chưa có lịch thì thành Ca phát sinh, chờ duyệt;
  - giờ quản lý sửa được dùng để tính công;
  - báo quản lý khi nhân viên vào ca, ra ca.
- **Khác iPOS, theo ý anh:** iPOS đang tắt "Chấm công khuôn mặt" và "Chỉ được phép chấm công bằng thiết bị đã đăng ký". Bản mới bật cả hai.
- **Chưa đưa vào đợt này:** Xoay ca, Xin ra ngoài trong ca, Ứng lương, Lương, Hợp đồng, Giao việc, Truyền thông nội bộ.
- **Điểm làm:** trên iPOS chỉ Thanh Niên đang hoạt động; District 1 và bếp Nguyễn Văn Trỗi đang ngưng. Hai điểm này sẽ chấm công lần đầu, không có số iPOS để so lúc chạy song song.

## 5. Kỹ thuật

- **Wifi công ty:** app chạy trên trình duyệt nên không đọc được tên wifi như app iPOS. Máy chủ kiểm lượt chấm có đi ra từ địa chỉ mạng cố định của điểm làm hay không (anh xác nhận các điểm có địa chỉ cố định, 28/11). Định vị trong bán kính điểm làm là lớp dự phòng. Địa chỉ mạng khai trong Cài đặt nhân sự, ở mục Điểm làm; không ghi vào repo.
- **Thiết bị đúng:** ghi nhớ điện thoại lần đầu; đổi máy thì quản lý duyệt.
- **Khuôn mặt:** đợt đầu lưu ảnh kèm lượt chấm để quản lý xem lại; đợt sau mới tự so ảnh, sau khi thử độ chính xác trên điện thoại thật. Ảnh khuôn mặt là dữ liệu cá nhân nhạy cảm: cần văn bản nhân viên đồng ý, ảnh không để ở chỗ công khai.
- **Không cài Frappe HR (anh chốt 30/11):** hồ sơ nhân viên dùng doctype Employee sẵn có của ERPNext; ca, lượt chấm, yêu cầu, bảng công là doctype riêng của app Vagabond. Lý do: gọn, không thêm app vào bench, màn hình do tiệm tự quyết.
- **Hồ sơ đầu tiên (anh chốt 30/11):** Kế toán tải tệp Xuất Excel của iPOS HRM lên app ở ô Nhân viên; hệ thống ghép với tài khoản đang có. Ai chưa có tài khoản, hoặc thiếu điểm làm, người duyệt, thì hiện nhãn "Thiếu hồ sơ". Tệp có tên thật nên chỉ nạp thẳng vào site, không lưu trong repo.
- **Cài đặt nhân sự** (chỉ giám đốc và kế toán): hạn mức Xin đi muộn, Xin về sớm mỗi tháng (mặc định 3, sửa được; đặt 0 nghĩa là không cho xin, khác với để trống); điểm làm kèm địa chỉ mạng và bán kính định vị; ca; loại nghỉ.
- **Nối với hoa hồng:** giờ công trong bảng chấm công là nguồn cho F11 (chia quỹ theo giờ công) và F7 (thưởng hiệu quả theo ngày công) của đề xuất hoa hồng, thay cho bảng nạp tay.

## 6. Lộ trình

| Đợt | Việc | Kết quả anh thấy |
|---|---|---|
| 1. Hồ sơ và onboard | Hồ sơ nhân viên trên doctype Employee sẵn có của ERPNext (chưa cần Frappe HR), khoá quyền xem hồ sơ, Cài đặt nhân sự nhóm Onboard và Hồ sơ, onboard (mục 8), người mới tự hoàn thiện hồ sơ (8.1), xoá giấy tờ 30 ngày sau nghỉ việc. Sau đó chuyển hồ sơ nhân viên hiện có từ iPOS HRM (8.2) | Ô Nhân viên có danh sách người; onboard chạy trên app |
| 2. Lịch và chấm công | Điểm làm, ca, loại nghỉ; xếp lịch, chấm công (wifi, định vị, thiết bị, ảnh). Tự dựng, không cài Frappe HR | Chạy thử ở Thanh Niên, song song iPOS |
| 3. Yêu cầu và duyệt | Sáu loại yêu cầu, ô Cấp quản lý duyệt đơn, báo Zalo nhóm bộ phận | Bỏ được đơn từ trên iPOS |
| 4. Bảng chấm công | Bảng công tháng, khoá kỳ, xuất cho Phòng Nhân sự; nối giờ công vào phiếu KPI | So bảng công ERP với iPOS cùng một kỳ |
| 4b. Bổ sung 03/12 | Các việc ở mục 10 | Cài đặt gọn một ô, xuất Excel, mẫu lịch, báo cáo tổng quan |
| 5. Tắt iPOS HRM | Chỉ khi một kỳ lương chạy song song khớp | Một hệ thống |

Nguyên tắc: không chép lượt chấm cũ từ iPOS sang; chỉ nhập số ngày phép còn tại ngày chuyển. Mỗi đợt một PR, Codex rà, anh duyệt mới lên site.

## 7. Cài đặt nhân sự

Anh Việt chốt tối 28/11: mọi phần đều phải tự cài được, có ô Cài đặt trong mục Nhân sự, tham khảo Cài đặt của iPOS HRM. Anh duyệt 6 ảnh cùng tối; ảnh 4 sửa sau đó theo góp ý Codex để tách vai người phụ trách khỏi quyền hưởng thưởng. Em đọc đủ 6 thẻ Cài đặt, form Thêm mới ca làm việc và màn Quy trình phê duyệt của iPOS (chỉ xem, không lưu).

Luật chung cho mọi cài đặt:
- Chỉ giám đốc và kế toán sửa được.
- Mỗi lần sửa ghi người sửa, giờ sửa, giá trị cũ và mới.
- Cài đặt ảnh hưởng tới công hoặc thưởng áp dụng từ kỳ sau, không đổi số của kỳ đang chạy. Mức hoa hồng của Sales và Marketing đổi từ quý sau, mức khác từ tháng sau (đề xuất hoa hồng mục 7.1).
- Số 0 và ô để trống là hai giá trị khác nhau, ghi rõ trên từng ô (ví dụ hạn mức 0 là không cho gửi, để trống là không giới hạn).
- Địa chỉ mạng chỉ hiện "Đã khai", không hiện số.

| Ảnh | Nhóm |
|---|---|
| ![](anh/cd1-tong-quan.jpg) | **Tổng quan:** ô thứ 7 và màn Cài đặt nhân sự, 9 nhóm có nhãn màu (đã khai, thiếu, chưa khai) và ô tìm |
| ![](anh/cd2-cham-cong.jpg) | **Chấm công** |
| ![](anh/cd3-yeu-cau-duyet.jpg) | **Yêu cầu và duyệt** |
| ![](anh/cd4-bo-phan-diem-lam.jpg) | **Bộ phận và thưởng, Điểm làm:** 5 câu về người phụ trách thành 5 ô cài đặt |
| ![](anh/cd5-ca-loai-nghi.jpg) | **Ca làm việc, Loại nghỉ** |
| ![](anh/cd6-chung-xep-lich-bang-cong.jpg) | **Chung, Xếp lịch, Bảng công** |

Danh sách ô và mặc định. Mặc định lấy đúng giá trị iPOS của tiệm ngày 28/11, trừ dòng ghi "mới":

| Nhóm | Ô | Mặc định |
|---|---|---|
| Chung | Tiền tố mã nhân viên | NV |
| Chung | Làm và chấm công nhiều điểm | Bật |
| Chung | Ca qua đêm | Tắt |
| Chung | Giữ mã cũ khi nhân viên quay lại | Tắt |
| Chung | Tự chuyển nghỉ việc khi không chấm công N ngày liên tục | Tắt |
| Chung | Nhân viên tự gửi xin nghỉ việc | Bật |
| Điểm làm | Địa chỉ, vị trí, địa chỉ mạng công ty (bấm lấy tự động khi đang ở tiệm) | Khai mỗi điểm |
| Điểm làm | Bán kính cho phép chấm | 100 m |
| Điểm làm | Phụ trách quầy: người duyệt mặc định của điểm, không cộng thêm tiền (quỹ đội chia theo giờ công) | Chưa chọn |
| Điểm làm | Đang hoạt động | Theo iPOS |
| Ca | Điểm, bộ phận áp dụng; giờ ca; nghỉ giữa ca | Theo 8 ca trên iPOS |
| Ca | Được phép đi muộn, về sớm (phút) | 0 |
| Ca | Cần chấm ra; tính tăng ca | Bật; tắt |
| Ca | Cách tính giờ làm | Theo giờ ca |
| Ca | Hệ số công (mới) | 1 |
| Xếp lịch | Khoá lịch tuần sau từ thứ, giờ | Tắt |
| Xếp lịch | Hai ca nối tiếp tự vào ca sau | Bật |
| Xếp lịch | Tự duyệt ca phát sinh đủ giờ vào, ra | Tắt |
| Chấm công | Cách kiểm: Wifi công ty + Định vị / chỉ Wifi công ty / chỉ định vị | Wifi công ty + Định vị |
| Chấm công | Chấm ở điểm khác cùng công ty | Bật |
| Chấm công | Chấm ngoài vị trí thì chờ duyệt | Tắt |
| Chấm công | Chụp ảnh khuôn mặt (mới) | Bật; người không đồng ý thì quản lý xác nhận từng lượt |
| Chấm công | Chỉ chấm trên thiết bị đã đăng ký (mới) | Bật |
| Chấm công | Giữ ảnh chấm công (mới) | 6 tháng |
| Chấm công | Chấm vào sớm nhất trước giờ ca; chấm ra muộn nhất sau giờ ca | 60 phút; 60 phút |
| Chấm công | Cảnh báo khi chấm xa điểm làm quá | 50 m |
| Chấm công | Tính công theo giờ ca khi đi muộn, về sớm (trong mức, quá mức) cho toàn thời gian và bán thời gian: 8 công tắc | Tắt cả 8 |
| Chấm công | Dùng giờ quản lý sửa để tính công | Bật |
| Chấm công | Báo khi vào ca, ra ca (chọn người nhận) | Bật; Giám đốc, Quản lý điểm |
| Chấm công | Báo khi đi muộn, về sớm (Zalo nhóm bộ phận) | Tắt |
| Yêu cầu và duyệt | Mỗi loại: cho gửi, tối đa mỗi tháng, gửi trước giờ ca ít nhất, số cấp duyệt, người duyệt mỗi cấp, người nhận báo khi xong | Theo iPOS: Đổi ca, Nhờ làm thay 2 cấp, còn lại 1 cấp |
| Yêu cầu và duyệt | Xin đi muộn, Xin về sớm: tối đa mỗi tháng | 3 lần (anh chốt) |
| Yêu cầu và duyệt | Xoay ca, Xin ra ngoài trong ca | Tắt |
| Loại nghỉ | Có lương (mới), số ngày mỗi năm, tối đa mỗi tháng, chuyển năm sau (mới), áp dụng cho, áp dụng từ | Theo 8 loại trên iPOS |
| Bộ phận và thưởng | Nhóm thưởng của bộ phận: Sales, Marketing, Quản lý cửa hàng, Quầy và bar, Bếp, Hỗ trợ, Không hưởng | Theo bảng ghép mục 3.9 đề xuất hoa hồng |
| Bộ phận và thưởng | Người phụ trách (người duyệt yêu cầu của bộ phận) và tối đa số người phụ trách. Nhóm Hỗ trợ có mức phụ trách 1,5 triệu (3.6 đề xuất hoa hồng) | Chưa chọn; 1 người |
| Bộ phận và thưởng | Thưởng phụ trách cho quầy (theo điểm) và bếp, anh chốt 28/11 là có và tự cài: kiểu Không có / Hệ số phần chia quỹ / Mức cố định mỗi tháng, kèm giá trị | Không có, cho tới khi anh đặt |
| Nhân viên (hồ sơ) | Nhóm thưởng riêng của từng người, đè lên nhóm của bộ phận | Để trống = theo bộ phận |
| Bảng công | Kỳ công (mới) | Hàng tháng, ngày 1 |
| Bảng công | Quản lý sửa công sau khi hết tuần; sửa sau khi khoá kỳ | 1 ngày; 0 ngày |
| Bảng công | Mẫu xuất cho Phòng Nhân sự (mới) | Mẫu Phòng Nhân sự đang nhận |

Năm câu về người phụ trách hôm 28/11 giờ thành ô cài đặt, anh tự chọn trên app, không cần sửa code:

| Câu | Ô cài đặt |
|---|---|
| 9 người Văn phòng thuộc bộ phận nào | Nhóm thưởng trên hồ sơ từng người |
| 3 người Marketing ai hưởng hoa hồng Marketing | Nhóm thưởng trên hồ sơ từng người |
| Mỗi bộ phận mấy người phụ trách | Tối đa người phụ trách và chọn người, ở Bộ phận và thưởng. Chỉ nhóm Hỗ trợ có mức 1,5 triệu; quầy và bếp có thêm khoản riêng hay không là Q8 của đề xuất hoa hồng |
| Thanh Niên ai phụ trách quầy | Phụ trách quầy, ở Điểm làm |
| Bảo vệ, tạp vụ có thưởng không | Nhóm thưởng của bộ phận = Không hưởng |

Không đưa vào đợt này: thẻ Hợp đồng và Lương, bảo hiểm của iPOS; "Phải hoàn thành công việc của ca để chấm ra" vì chưa làm Giao việc. Cài đặt hoa hồng (mốc, tỷ lệ, trần) giữ ở màn Bảng chỉ tiêu và bậc hoa hồng đang có.

## 8. Onboard: đề xuất, duyệt, gửi Phòng Nhân sự, người mới hoàn thiện hồ sơ

Anh Việt nêu tối 28/11: hiện sau phỏng vấn, Kế toán nhắn tay 8 mục vào nhóm chat với Phòng Nhân sự. Cần nút ngay dưới tên ứng viên, tự lấy thông tin ứng viên, có chỗ điền email người nhận. Anh chốt luồng tối 28/11 (lần 3): quản lý đề xuất, Kế toán hoặc giám đốc duyệt, duyệt xong mới gửi Phòng Nhân sự. Anh duyệt 6 ảnh onboard tối 28/11.

| Ảnh | Nội dung |
|---|---|
| ![](anh/ob1-nut-gui.jpg) | Nút **Đề xuất onboard** dưới tên ứng viên; nhãn onboard trên từng dòng; nút lọc "Chưa gửi onboard". Ô tìm tên ứng viên đã có sẵn ở màn Tuyển dụng |
| ![](anh/ob2-phieu.jpg) | Bước 1 quản lý điền phiếu (thông tin điền sẵn từ hồ sơ ứng viên và vị trí tuyển, quản lý nhập ngày và lương) rồi bấm Đề xuất onboard. Bước 2 Kế toán hoặc giám đốc duyệt trong Việc cần làm |
| ![](anh/ob3-gui-va-sau-gui.jpg) | Bước 3, chỉ có sau khi duyệt: xem trước rồi Gửi Phòng Nhân sự (email và Việc cần làm của tài khoản Phòng Nhân sự); các việc hệ thống làm sau khi Phòng Nhân sự duyệt onboard |
| ![](anh/ob4-hoan-thien-ho-so.jpg) | Bước 4: Phòng Nhân sự duyệt onboard thì người mới nhận email và việc "Hoàn thiện hồ sơ nhân sự"; phần Căn cước có tải ảnh 2 mặt |
| ![](anh/ob5-duyet-ho-so.jpg) | Bước 5: người mới gửi duyệt, Phòng Nhân sự duyệt hồ sơ hoặc trả lại đúng phần cần sửa |
| ![](anh/ob6-hoc-van-va-chuyen-ho-so-cu.jpg) | Phần Học vấn và giấy tờ (8.1); màn chuyển hồ sơ nhân viên hiện có từ iPOS HRM (8.2) |

"Phòng Nhân sự" là tên gọi trên màn hình (anh chốt 28/11) của đơn vị dịch vụ nhân sự bên ngoài đang làm hợp đồng và trả lương cho tiệm.

Luật:
- Tám mục của email giữ đúng như tin nhắn tay hiện nay: họ tên, số điện thoại, email, bộ phận và trưởng bộ phận, ngày bắt đầu tính lương, lương chính thức và phụ cấp, lương thử việc, thời gian thử việc.
- Nút Đề xuất onboard chỉ hiện khi ứng viên ở Đề nghị nhận việc hoặc Đã nhận việc.
- Quản lý tuyển dụng thấy và nhập được lương trên phiếu, rồi bấm "Đề xuất onboard". Nhân viên thường và quản lý không có quyền Tuyển dụng không thấy lương.
- Đề xuất vào Việc cần làm của Kế toán và giám đốc; một người duyệt là đủ. Hai người bấm cùng lúc thì chỉ ghi một lượt duyệt, người sau thấy "Đã duyệt". "Trả lại" phải ghi lý do, phiếu về quản lý để sửa và đề xuất lại.
- Nút "Gửi Phòng Nhân sự" chỉ có khi phiếu Đã duyệt. Sửa lương, phụ cấp, ngày sau khi duyệt thì phiếu về Chờ duyệt, phải duyệt lại mới gửi được.
- Một lần gửi tới hai nơi: email tới địa chỉ trong Cài đặt, và một việc trong Việc cần làm của tài khoản Phòng Nhân sự. Phòng Nhân sự bấm "Duyệt onboard" (hoặc "Trả lại" kèm lý do, phiếu về quản lý).
- Chưa có tài khoản Phòng Nhân sự thì chỉ gửi email, và Phòng Nhân sự trả lời qua email như hiện nay. Khi đó Kế toán hoặc giám đốc bấm "Ghi nhận Phòng Nhân sự đã duyệt" (hoặc "Ghi nhận trả lại" kèm lý do) trên phiếu; hệ thống lưu người ghi nhận và giờ. Hai nút này chạy đúng các bước như khi Phòng Nhân sự tự bấm, và ẩn khi đã có tài khoản Phòng Nhân sự.
- Tài khoản Phòng Nhân sự (anh tạo sau, để họ tự quản lý nhân sự và xuất bảng công như trên iPOS HRM) là người ngoài công ty: vai riêng chỉ vào mục Nhân sự (hồ sơ nhân viên, bảng công, xuất bảng công, việc onboard), không thấy bán hàng, kho, kế toán, hoa hồng. Phạm vi chi tiết chốt trước đợt làm tài khoản này.
- Nhãn trên dòng ứng viên: Chưa đề xuất, Chờ duyệt, Đã duyệt (chờ gửi), Đã gửi onboard.
- Không gửi trùng: mỗi ứng viên một phiếu onboard. Đã gửi thì nút thành "Gửi bản cập nhật", email ghi rõ mục nào đổi. Bấm hai lần liên tiếp chỉ ra một email.
- "Đã gửi" chỉ ghi khi hệ thống email nhận thư để gửi; gửi hỏng thì nhãn đỏ "Gửi chưa được" và báo Kế toán.
- Lưu lịch sử: ai đề xuất, ai duyệt hoặc trả lại, ai gửi, lúc nào, gửi tới đâu, nội dung.
- Một mốc kích hoạt duy nhất là lúc onboard được duyệt (Phòng Nhân sự bấm, hoặc được ghi nhận thay): hệ thống tạo hồ sơ Nhân viên (trạng thái Thử việc, nhóm thưởng theo bộ phận), gửi email mời tạo tài khoản và hoàn thiện hồ sơ (8.1), giao việc ký đồng ý dữ liệu chấm công, và đặt lịch nhắc trước khi hết thử việc. Lúc mới gửi hoặc khi bị trả lại thì chưa làm gì trong số này; duyệt hai lần cũng chỉ tạo một hồ sơ.
- Ứng viên được báo trước trong lời đồng ý lúc nộp hồ sơ rằng khi nhận việc, thông tin sẽ chuyển cho đơn vị trả lương.

### 8.1 Người mới tự hoàn thiện hồ sơ (anh nêu tối 28/11, lần 4)

Luồng: Phòng Nhân sự duyệt onboard -> hệ thống gửi email cho người mới và tạo việc "Hoàn thiện hồ sơ nhân sự" -> người mới điền và bấm Gửi duyệt -> Phòng Nhân sự duyệt hoặc trả lại.

Hồ sơ chia 5 phần: 4 phần lấy theo màn Thông tin nhân viên của iPOS HRM (đã đọc trên hrm.ipos.vn, chỉ đọc), thêm phần Học vấn và giấy tờ anh yêu cầu tối 28/11 (lần 5):

| Phần | Mục | Mặc định |
|---|---|---|
| Thông tin cơ bản | Họ tên, email, số điện thoại (điền sẵn từ phiếu onboard); ngày sinh, giới tính, nơi thường trú, nơi ở hiện tại | Bắt buộc |
| Căn cước | Số căn cước, ngày cấp, ảnh mặt trước, ảnh mặt sau | Bắt buộc |
| Tài khoản nhận lương | Ngân hàng (ô chọn có tìm), số tài khoản, tên chủ tài khoản | Bắt buộc |
| Học vấn và giấy tờ | Trình độ cao nhất (chip: Dưới THPT, THPT, Trung cấp, Cao đẳng, Đại học, Sau đại học); bằng tốt nghiệp THPT (ảnh hoặc PDF), bắt buộc khi trình độ từ THPT trở lên; chọn Dưới THPT thì không cần bằng, không cần ghi lý do; có trình độ từ THPT mà mất bằng thì chọn "Không có" và ghi lý do | Bắt buộc |
| Học vấn và giấy tờ | Bằng sau THPT, nhiều bằng (trường, ngành, năm, tệp); chứng chỉ nghề, chứng nhận kiến thức an toàn thực phẩm (có ngày hết hạn) | Không bắt buộc |
| Học vấn và giấy tờ | Sơ yếu lý lịch | Bắt buộc |
| Học vấn và giấy tờ | Giấy khám sức khoẻ (có ngày hết hạn, nhắc trước 30 ngày) | Không bắt buộc (anh chốt 28/11) |
| Thông tin thêm | Số điện thoại khẩn cấp, tình trạng hôn nhân, mã số thuế, người phụ thuộc | Không bắt buộc |
| Thông tin thêm | Dân tộc, tôn giáo (iPOS HRM có) | Ẩn, chỉ bật khi Phòng Nhân sự cần cho thủ tục |

Luật:
- Email mời gửi tới email trên phiếu onboard, có đường dẫn tạo tài khoản app. Gửi hỏng thì báo Phòng Nhân sự và quản lý, không báo nhầm là đã gửi.
- Lưu dở từng phần được. Nút Gửi duyệt chỉ bấm được khi đủ mục bắt buộc.
- Ảnh căn cước: hệ thống tự nén (cạnh dài 1.600 điểm ảnh, dưới 500 KB) và tự đặt tên `<tên không dấu>-cccd-1` cho mặt trước, `-cccd-2` cho mặt sau; trùng tên thì thêm mã nhân viên. Tải lại thì thay ảnh cũ, không để lại bản thừa. Chỉ nhận tệp ảnh.
- Ảnh và giấy tờ lưu ở dạng tệp riêng tư, không có đường dẫn công khai. Chỉ chính nhân viên, Phòng Nhân sự và giám đốc xem được; quản lý bộ phận chỉ thấy tên, số điện thoại, bộ phận. Số tài khoản trên màn danh sách chỉ hiện 4 số cuối.
- Giấy tờ học vấn: nhận ảnh (tự nén như ảnh căn cước) hoặc PDF (tối đa 10 MB, giữ nguyên). Tự đặt tên `<tên>-bang-thpt`, `<tên>-bang-1`, `-bang-2`..., `<tên>-syll`, `<tên>-kham-sk`, `<tên>-chung-chi-1`.... Giấy có ngày hết hạn thì nhắc nhân viên và Phòng Nhân sự trước 30 ngày; quản lý bộ phận chỉ thấy nhãn "Còn hạn" hoặc "Hết hạn", không xem được tệp.
- Phòng Nhân sự trả lại theo từng phần, kèm lý do; người mới chỉ sửa phần bị trả.
- Sau khi duyệt, hồ sơ khoá. Đổi thông tin thì nhân viên gửi "Yêu cầu cập nhật hồ sơ" để Phòng Nhân sự duyệt.
- Trước khi tải giấy tờ, người mới đọc và bấm đồng ý cho công ty và Phòng Nhân sự dùng dữ liệu để làm hợp đồng, bảo hiểm, trả lương (lưu giờ và phiên bản lời đồng ý, như mẫu chấm công). Căn cước và tài khoản ngân hàng là dữ liệu cá nhân cần bảo vệ theo Luật Bảo vệ dữ liệu cá nhân 2025; nghỉ việc thì xoá ảnh và tệp giấy tờ sau 30 ngày (anh chốt 28/11), số ngày là ô cài đặt.
- Còn 1 ngày tới ngày bắt đầu mà chưa gửi duyệt thì nhắc người mới và báo quản lý.
- Điểm đổi so với bản trước: trước đây ghi ERP không thu giấy tờ tuỳ thân và tài khoản ngân hàng; nay ERP thu theo yêu cầu của anh, kèm các luật bảo vệ ở trên.

Cài đặt thêm (nhóm "Onboard" trong Cài đặt nhân sự):

| Ô | Mặc định |
|---|---|
| Email Phòng Nhân sự (nhiều địa chỉ) | Để trống, anh điền |
| Đồng gửi | Kế toán |
| Người duyệt đề xuất onboard | Kế toán, giám đốc |
| Tài khoản Phòng Nhân sự nhận việc trong app | Để trống cho tới khi tạo tài khoản |
| Lương thử việc, % lương chính thức | 85 |
| Thời gian thử việc | 2 tháng |
| Nhắc trước khi hết thử việc | 7 ngày |
| Tiêu đề và lời mở đầu email | Mẫu sẵn, sửa được |
| Từng mục hồ sơ: Bắt buộc / Không bắt buộc / Ẩn | Theo bảng 8.1 |
| Nén ảnh giấy tờ: cạnh dài, dung lượng tối đa | 1.600 điểm ảnh, 500 KB |
| Nhắc hoàn thiện hồ sơ trước ngày bắt đầu | 1 ngày |
| Thời hạn giữ ảnh giấy tờ sau khi nghỉ việc | 30 ngày (anh chốt 28/11) |
| Danh sách loại giấy tờ (thêm, bớt, bắt buộc, có hạn hay không) | Theo bảng 8.1 |
| Nhắc giấy tờ sắp hết hạn | 30 ngày |

Tham khảo SAP SuccessFactors: onboard bắt đầu từ chính hồ sơ ứng viên trong phần tuyển dụng, rồi quản lý tuyển dụng soát lại dữ liệu người mới trước khi các bước sau chạy.

### 8.2 Chuyển hồ sơ nhân viên hiện có từ iPOS HRM (anh yêu cầu tối 28/11, lần 5)

Đã đọc thử trên iPOS HRM ngày 28/11 (chỉ đọc, đếm số người có dữ liệu, không chép giá trị). 62 tài khoản đang làm, tương ứng 61 người:

| Dữ liệu trên iPOS HRM | Số tài khoản có | Chuyển vào |
|---|---|---|
| Họ tên, email, số điện thoại, giới tính, mã nhân viên, ngày gia nhập, chi nhánh, bộ phận, chức vụ | 61 đến 62 | Hồ sơ Nhân viên |
| Ngày sinh, nơi ở hiện tại | 60 | Thông tin cơ bản |
| Nơi thường trú | 40 | Thông tin cơ bản |
| Ảnh căn cước mặt trước, mặt sau | 60 | Căn cước, tệp riêng tư, đặt tên lại theo 8.1 |
| Số căn cước | 57; ngày cấp 46 | Căn cước |
| Ngân hàng, số tài khoản | 56 | Tài khoản nhận lương |
| Mã số thuế, nơi đăng ký thuế | 25 | Thông tin thêm |
| Liên hệ khẩn cấp, tình trạng hôn nhân | 21 | Thông tin thêm |
| Người phụ thuộc | 1 | Thông tin thêm |
| Tệp đính kèm (65 tệp ở 24 người: bằng tốt nghiệp, sơ yếu lý lịch, hợp đồng, văn bản lương) | 24 | Chỉ chuyển tệp nhận ra là bằng cấp, sơ yếu lý lịch, chứng chỉ, giấy khám sức khoẻ, vào Học vấn và giấy tờ. Không chuyển hợp đồng và văn bản lương. Tệp chưa rõ loại không tự chuyển (xem luật dưới) |
| Lịch sử thử việc | 49 | Ngày bắt đầu, kết thúc thử việc |
| Ảnh khuôn mặt chấm công | 4 | Không chuyển; đăng ký lại kèm ký đồng ý (mẫu chấm công) |
| Lương, lương đóng bảo hiểm, lương KPI | 61 | Không chuyển: Phòng Nhân sự giữ lương như hiện nay |
| Dân tộc, tôn giáo | 21 | Không chuyển (ẩn mặc định, 8.1) |

Luật:
- Làm trong đợt 1 của lộ trình, sau khi đã khoá quyền xem hồ sơ (chỉ chính nhân viên, Phòng Nhân sự, giám đốc xem giấy tờ và số tài khoản) và có nơi lưu tệp riêng tư. Không chuyển trước khi khoá quyền.
- Chạy thử trước: báo số người, số trường và danh sách người thiếu; tệp chia ba nhóm có đếm: Sẽ chuyển, Không chuyển (hợp đồng, văn bản lương), Chưa rõ loại. Không ghi gì.
- Tệp Chưa rõ loại mặc định không chuyển. Phòng Nhân sự xem tên tệp trong báo cáo chạy thử và chọn từng tệp chuyển hoặc bỏ; tệp có dấu hiệu lương (chữ lương, thu nhập, hợp đồng) không cho chọn chuyển. Phòng Nhân sự hoặc giám đốc xem rồi bấm "Chuyển thật".
- Khoá nối là mã nhân viên iPOS. Chạy lại không tạo trùng; trường đã có trên app thì không ghi đè, chỉ báo khác biệt để Phòng Nhân sự chọn.
- Chỉ đọc iPOS HRM, không sửa hay xoá gì bên đó. iPOS HRM vẫn chạy song song tới ngày chuyển hẳn; ngày đó chạy lại một lượt để lấy phần mới.
- Dữ liệu và tệp đi thẳng từ iPOS HRM vào site, không qua repo, không qua máy người làm. Repo chỉ có mã chuyển và ca kiểm dữ liệu giả.
- Sau khi chuyển, mỗi người nhận việc "Kiểm tra và bổ sung hồ sơ": thông tin cũ điền sẵn, bổ sung phần thiếu (ví dụ bằng THPT cho người chưa có tệp) rồi gửi duyệt theo luồng 8.1. Trước khi tải thêm giấy tờ, nhân viên bấm đồng ý dùng dữ liệu như người mới.
- Tài khoản không phải người (tài khoản dùng chung) không tạo hồ sơ Nhân viên.

## 10. Bổ sung anh Việt chốt 03/12/2026

Các việc dưới đây làm chung một đợt. Màn mới và màn gom lại là thay đổi giao diện lớn: gửi ảnh bản vẽ cho anh duyệt trước khi viết code.

**Yêu cầu chung về giao diện (anh nhắc 03/12):** trình bày đẹp, khoa học, đủ chip theo luật màn hình của repo. Màn danh sách có ba hàng chip (trạng thái có đếm số, nhóm hoặc bộ phận, khoảng ngày) và chip trạng thái trên từng dòng, màu kèm chữ. Ba trạng thái phụ (đang tải, rỗng, lỗi) có câu chữ. Nút, chip, dòng cao từ 44 điểm, chữ từ 13 điểm, máy 390 điểm không tràn.

| Việc | Nội dung | Ai dùng |
|---|---|---|
| 10.1 Đổi tên ô Duyệt | Thành **Cấp quản lý duyệt đơn**: ô ngoài mục Nhân sự, tiêu đề màn, dòng trong Quyền nhân sự, sổ tay. Đường dẫn và quyền giữ nguyên | Quản lý trở lên |
| 10.2 Gom Cài đặt nhân sự | Bốn ô đang rời (Cài đặt nhân sự, Cài đặt chấm công, Quyền nhân sự, Bảng chỉ tiêu và bậc hoa hồng) về một ô **Cài đặt nhân sự**. Chia nhóm, có ô tìm trên đầu (bỏ dấu, khớp cả tên nhóm lẫn tên ô) và chip nhảy tới nhóm kèm trạng thái đã khai, thiếu, chưa khai | Kế toán, giám đốc |
| 10.3 Xuất Excel | Nút **Xuất Excel** ở: bảng chấm công ngày và tháng, danh sách nhân viên, lịch tuần, danh sách đơn đã duyệt, báo cáo nhân sự tổng quan. Tệp theo đúng bộ lọc đang chọn | Theo quyền của từng màn |
| 10.4 Mẫu lịch | Ở Xếp lịch thêm **Lưu thành mẫu** và **Xếp theo mẫu** (ví dụ Tuần thường, Tuần lễ), theo từng điểm làm và bộ phận. Giữ Chép tuần trước | Người xếp lịch |
| 10.5 Báo cáo nhân sự tổng quan | Một màn: quân số theo bộ phận, người mới và người nghỉ trong tháng, tổng giờ công, số lần đi muộn, ngày phép đã dùng, thử việc sắp hết hạn | Kế toán, giám đốc |
| 10.6 Phép năm còn lại | Nhân viên thấy số ngày phép còn ngay trên màn gửi yêu cầu nghỉ; quản lý thấy khi duyệt | Mọi người |
| 10.7 Nhắc quên chấm công | Tới giờ ca mà chưa chấm vào, hoặc hết ca chưa chấm ra, thì nhắc qua Zalo. Bật tắt và số phút chờ nằm trong Cài đặt nhân sự | Mọi người |
| 10.8 Phiếu hoa hồng của tôi | Mỗi người xem số hoa hồng đang chạy trong tháng kèm từng dòng tính. Đi cùng PR tính hoa hồng (đề xuất hoa hồng mục 7) | Mọi người có hoa hồng |

**Nhóm của ô Cài đặt nhân sự sau khi gom (10.2):**

| Nhóm | Gồm |
|---|---|
| Chung | Email Phòng Nhân sự, mặc định onboard, thời gian thử việc |
| Hồ sơ | Mục hồ sơ bắt buộc và ẩn, loại giấy tờ, nén ảnh, hạn giữ giấy tờ sau nghỉ việc |
| Thử việc | Tiêu chí đánh giá, nhắc đánh giá |
| Điểm làm | Tên Wifi, địa chỉ mạng, toạ độ, bán kính |
| Ca và lịch | Ca làm việc, số người cần, mẫu lịch |
| Chấm công | Cách kiểm khi chấm, chấm sớm, ra muộn, nhắc quên chấm |
| Yêu cầu và nghỉ | Hạn mức Xin đi muộn, Xin về sớm, loại nghỉ, số ngày phép |
| Bộ phận | Bộ phận, người phụ trách, người thuộc bộ phận |
| Quyền | Ai được dùng Cấp quản lý duyệt đơn, Xếp lịch, Bảng chấm công, Nhân viên |
| Hoa hồng và thưởng | Mọi mức của chính sách hoa hồng (đề xuất hoa hồng mục 7.1), có ngày hiệu lực |

Luật chung ở mục 7 vẫn áp cho mọi nhóm: chỉ giám đốc và Kế toán sửa; ghi người sửa, giờ sửa, giá trị cũ và mới; cài đặt ảnh hưởng công hoặc thưởng áp từ kỳ sau; số 0 khác ô để trống.

**Luật cho từng việc, để Codex rà:**
- 10.3: tệp xuất không có ảnh khuôn mặt, vị trí, lương, số giấy tờ. Người chỉ được xem một bộ phận thì tệp chỉ có bộ phận đó. Xuất bảng công tháng chưa khoá kỳ thì dòng đầu tệp ghi rõ "Chưa khoá kỳ".
- 10.4: xếp theo mẫu chỉ tạo lịch nháp; người đã duyệt nghỉ hoặc đã có ca cùng giờ thì bỏ qua và liệt kê ra. Xếp theo mẫu hai lần cho cùng một tuần không tạo ca trùng. Người đã nghỉ việc còn trong mẫu thì bỏ qua và báo.
- 10.6: số phép còn tính ở một hàm dùng chung cho màn gửi, màn duyệt và báo cáo; yêu cầu đang chờ duyệt hiện riêng, không trừ trước.
- 10.7: mỗi ca nhắc một lần cho mỗi đầu (vào, ra); người đã được duyệt nghỉ ca đó không bị nhắc; tin đi theo kênh Zalo của hệ thống và giờ im đang có.

**Để đợt sau (anh chưa chọn):** cảnh báo khi xếp lịch vượt giờ tuần hoặc ca tối nối ca sáng; nhắc giấy tờ sắp hết hạn; ngày lễ và ca lễ.

## 9. Câu hỏi

**Cho anh Việt**
Đã chốt 28/11: giữ y ba cách tính của iPOS; hạn mức 3 lần mỗi tháng, sửa trong Cài đặt; địa chỉ mạng cố định; Claude soạn mẫu đồng ý.

Đã chốt tối 28/11: anh duyệt mẫu `mau-dong-y-du-lieu-cham-cong.md` (kể cả đường chấm công cho người không đồng ý chụp ảnh). Cách ký: nhân viên đọc và bấm đồng ý ngay trong app lúc đăng ký ảnh khuôn mặt lần đầu; hệ thống lưu người ký, giờ ký, phiên bản mẫu và ba ô đã tích; đổi nội dung mẫu thì hỏi ký lại. Bản in ký giấy dùng khi cần. Mẫu vẫn là bản Claude soạn, nên nhờ người có chuyên môn pháp lý xem lại.

Đã chốt tối 28/11: anh duyệt 6 ảnh onboard.

1. Email Phòng Nhân sự nhận onboard: anh điền trong Cài đặt khi có màn, không ghi vào repo.
Đã chốt tối 28/11 (lần 6): giấy khám sức khoẻ không bắt buộc cho mọi bộ phận; giữ giấy tờ 30 ngày sau khi nghỉ việc rồi xoá. Anh cho bắt đầu viết code.

**Cho Codex**
- Rà luồng: có chỗ nào một yêu cầu bị duyệt hai lần, hoặc ca bị xếp trùng người, khi hai quản lý cùng thao tác?
- Rà quyền: quản lý chỉ thấy điểm mình; kế toán, giám đốc thấy mọi điểm; nhân viên chỉ thấy của mình.
- Rà chuyển đổi: chạy song song iPOS một kỳ lương có đủ để phát hiện lệch công không?
