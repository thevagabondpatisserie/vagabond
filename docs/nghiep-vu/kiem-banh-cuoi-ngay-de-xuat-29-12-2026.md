# Đề xuất: Kiểm bánh cuối ngày cho Sales và cửa hàng (29/12/2026)

Trạng thái: bàn cách làm, chưa viết mã, chưa có màn nào đổi. Nhờ người rà góp ý CÁCH LÀM và trả lời sáu câu hỏi cuối tài liệu.

## Yêu cầu gốc
Sales cần tờ "In danh sách món" để kiểm cuối ngày, như nút In danh sách của Pancake:
1. Chọn cả ngày hoặc tick từng đơn.
2. Cộng tổng theo món: mã, tên, size, số lượng. Tính cả đơn đã giao, bỏ đơn huỷ.
3. Bánh riêng, đồ kèm (dĩa, nĩa, nến) riêng.
4. Cột trống Thực tế, Lệch để ghi tay.
5. In A4, ghi ngày, điểm bán, số đơn.

Anh Việt hỏi: nâng lên thành việc chung thì là nút gì, có phải như Sổ kho bếp không, thêm được tính năng gì để không chỉ là in danh sách.

## Việc thật phía sau
Ai: Sales, quầy. Việc: cuối ngày biết bánh trong tủ có khớp với bánh đã nhận, đã bán, đã giao không. Kết quả: số đếm thật, chỗ lệch và lý do, tồn đầu cho ngày mai.

Đây là sổ kho BÁNH của cửa hàng, đối ứng với Sổ kho bếp (nguyên liệu, bán thành phẩm). Tổng món theo đơn chỉ là một vế (bánh đi ra). Không có tồn đầu và bánh nhận thì cột Lệch không nói được thiếu bánh.

## Đang có gì (đọc mã và đọc số trên hệ thống, 14 tới 29/12)
| Chỗ | Có | Thiếu |
|---|---|---|
| Kiểm bánh, tab của từng quầy (`kiem_kho.py`) | Tồn đầu, 6 đợt nhập, đã bán, hỏng, còn, ô Kiểm tay, ô Lệch, Chốt ngày chuyển số đếm sang ngày mai | Tờ in. Cột CÒN nằm ngay cạnh ô Kiểm tay |
| Kiểm bánh ngày, tab của Sales (`kiem_banh.py`) | Tồn theo tuổi, Bếp làm, Huỷ, đơn, Bán được, Chốt ngày | Không có ô đếm thật và ô lệch |
| Đơn hàng, Cần chuẩn bị (`sddTongMon`) | Tổng món của đơn CÒN PHẢI LÀM, tách đồ kèm | Trừ đơn đã giao nên cuối ngày không dùng được; không in |
| Nhận bánh, Sổ trong ngày (`nhan_banh.py`) | Tồn đầu, đợt nhận, chốt sổ | Trùng ô với Kiểm bánh của quầy, hai nơi không nối nhau |

Số đo:
- Quầy District 1 đếm gần đủ mọi món mỗi ngày. Từ khi có bảng tới nay 5.630 lượt đếm, chỉ 14 lượt có lệch; từ 14/12 không lượt nào lệch. Suy luận: phần lớn là chép lại số CÒN đang hiện ngay bên cạnh, chưa phải đếm thật.
- Quầy NVHTN: 2 lượt đếm trên 2.626 dòng. Ngày nào cũng Chốt theo số máy.
- Tab của Sales: 10 trên 16 ngày có bánh âm (bán nhiều hơn số ghi nhận), không có chỗ ghi số đếm.

Kết luận: chỉ thêm nút in thì Sales có tờ giấy, nhưng lệch vẫn không lộ ra.

## Đề xuất
Tên việc: **Kiểm bánh cuối ngày**. Không màn mới, mở rộng Kiểm bánh và Đơn hàng.

### Phần 1: tờ in (đúng năm ý Sales xin)
- Đơn hàng, Giao nhiều đơn, thêm dòng "In danh sách món". Chọn cả ngày hoặc từng đơn bằng đúng cách chọn của In phiếu giao hàng.
- Kiểm bánh, mọi tab, thêm nút "In phiếu kiểm": cùng mẫu giấy, thêm Tồn đầu, Nhận trong ngày, Huỷ.
- Một hàm cộng món dùng chung ở máy chủ. Mỗi size là một mã nên một dòng. Đơn huỷ không tính, đơn đã giao tính.
- Đơn chưa giao, khách chưa lấy là bánh CÒN trong tủ: in cột riêng "Chờ giao" để người đếm không tưởng dư.

### Phần 2: đếm thật
- Tab của Sales có ô Đếm thật và Lệch như tab của quầy.
- Đang đếm thì che số máy (cùng cách với đếm kho ở PR 1191). Gõ xong món nào mới hiện lệch món đó.
- Đếm trên điện thoại, hoặc ghi trên tờ in rồi chụp: máy đọc số vào ô, người xem lại rồi mới lưu.

### Phần 3: máy chỉ chỗ lệch
Món nào lệch thì máy liệt kê khả năng, xếp theo mức khớp số:
1. Nhầm size: cùng bánh, size này thiếu đúng số size kia dư.
2. Đơn đã đánh dấu giao mà không có người giao, hoặc đơn đã giao quên bấm.
3. Đơn huỷ, đổi món sau khi bánh đã làm.
4. Bánh nhận chưa ghi Bếp làm hoặc chưa ghi đợt nhập.
5. Bán sau giờ chốt.
Bấm vào là mở đúng đơn. Không tìm ra thì chọn lý do: hỏng, tặng, ăn thử, chưa rõ.

### Phần 4: chốt và theo dõi
- Chốt lấy số đếm thật làm tồn đầu ngày mai (tab của quầy đã làm vậy).
- Còn lệch vẫn chốt được, chỉ nhắc. Không chặn bán, không chặn hoá đơn (QT-35).
- Giám đốc thấy một dòng ở màn Hôm nay: điểm nào chưa đếm, món nào lệch lặp lại trong tuần.
- Số nhận ở Nhận bánh tự vào ô đợt nhập, để khỏi gõ hai nơi.

### Không làm trong đợt này
- Không ghi vào sổ kho ERPNext, không sinh bút toán. Phiếu kiểm kê thật vẫn là đường riêng.
- Không đếm đồ kèm (dĩa, nĩa, nến) hằng ngày, chỉ in tổng đã dùng.

## Thứ tự
Đợt 1: phần 1 và phần 2 (trừ chụp giấy). Đợt 2: phần 3. Đợt 3: phần 4 và chụp giấy.

## Sáu câu nhờ người rà trả lời
1. "Bán được" của tab Sales trừ mọi đơn của ngày, kể cả đơn chưa giao và phần giữ chỗ. Để so với số đếm trong tủ thì phép "phải còn trong tủ" nên tính từ đâu, đơn ở trạng thái nào tính là đã rời tủ? Có tính trùng với `sau_chot` hay `giu_cho` không?
2. Hai cửa in (Đơn hàng, Kiểm bánh) đọc hai nguồn đơn khác nhau. Có trường hợp nào hai tờ ra hai tổng khác nhau cho cùng ngày, cùng điểm không, nên gom về nguồn nào?
3. Che số máy khi đếm: các cửa nào của `kiem_kho.py`, `kiem_banh.py` còn trả số CÒN xuống máy người đang đếm?
4. Chốt tab Sales theo số đếm thật thì `chuyen_ton` chia phần lệch vào lô nào (cũ hơn, D-2, D-1, Bếp làm)?
5. Nối Nhận bánh vào đợt nhập: làm sao để không cộng hai lần khi quầy đã gõ tay đợt đó?
6. Còn tính năng nào đáng làm hơn, hoặc phần nào ở trên thừa, nên bỏ?
