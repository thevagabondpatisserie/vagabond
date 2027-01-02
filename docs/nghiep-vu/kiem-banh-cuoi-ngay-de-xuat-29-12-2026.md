# Đề xuất: Kiểm bánh cuối ngày cho Sales và cửa hàng (29/12/2026)

Trạng thái: anh Việt chọn làm trọn cả ba đợt ngày 29/12/2026. Đã viết mã trong bản v1200, chưa merge, chưa deploy. Phần dưới giữ nguyên bản đề xuất đã rà ở PR #1211.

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

## Đề xuất (bản hai, sau khi người rà phản biện ngày 29/12)
Tên việc: **Kiểm bánh cuối ngày**. Không màn mới, mở rộng Kiểm bánh và Đơn hàng.

### Hai tờ giấy, hai việc
| Tờ | Ở đâu | Có gì |
|---|---|---|
| In danh sách món | Đơn hàng, Giao nhiều đơn | Đúng năm ý Sales xin: tổng món theo đơn, đơn đã giao có tính, đơn huỷ bỏ, đồ kèm riêng, cột trống Thực tế, Lệch |
| Phiếu đếm bánh | Kiểm bánh, mọi tab | Chỉ mã, tên, size, ô ghi số đếm. KHÔNG in tồn, nhận, bán: có mấy số đó là tự tính ra được, hết ý nghĩa đếm thật |

- In danh sách món dùng lại cách bấm chọn của In phiếu giao hàng, nhưng tập đơn được chọn riêng: mọi đơn không huỷ của ngày và điểm, theo khoá dòng đơn, kể cả đơn đã giao và đơn chưa có vận đơn. Hàm `sddChonDuoc` hiện bỏ đơn đã giao và đòi có vận đơn.
- Phép cộng món giữ `sddTongMon`, chỉ đổi tập đơn đưa vào.
- Tờ theo đơn không phải tờ tồn tủ. Tên trên giấy ghi rõ "Món theo đơn" để không ai lấy nó so với tủ.

### Nguồn đơn
- Tổng món theo đơn chỉ lấy từ một nguồn là Sổ đơn (`so_don.danh_sach()`): đã gộp chat, web, vận đơn, quầy, đơn sỉ, đã khử trùng, lọc theo ngày nhận và điểm. Đọc hỏng một nguồn thì tờ in ghi rõ nguồn đang thiếu, không in một tổng trông như đủ.
- "Quầy" ở đây là đơn web Tại quầy, không phải hoá đơn khách mua thẳng tại quầy. Tờ của quầy ghi rõ là món theo đơn.
- Bảng Kiểm bánh đi nguồn khác: tab Sales đọc Pancake, hoá đơn kênh khác và phiếu đặt bánh ổ đã ghi sổ (cột Giữ chỗ, `dat_banh.dong_phieu_dat`), không lọc điểm; tab quầy đọc hoá đơn đúng quầy theo ngày bán. Các tổng này không đương nhiên bằng tổng theo đơn, nên không trình bày như cùng một con số.
- Đơn lên thẳng ERP chưa có hoá đơn: phiếu đặt đã ghi sổ thì đã trừ ở Giữ chỗ, nhưng chỉ với bánh ổ; phiếu nháp thì chưa trừ. Bước 2 phải đối chiếu hai chỗ này và không trừ một đơn hai lần.

### Đếm kín
- Đang đếm thì máy chủ không trả số máy cho màn đếm. Lưu số đếm xong mới trả số máy và lệch của món đó.
- Đây là để khỏi chép số, không phải bảo mật: màn Tính tiền và web vẫn hiện số còn để bán.

### Phép tồn trong tủ
Tồn đầu + bánh thực nhận hoặc làm - huỷ - bánh đã thực sự rời tủ.
- Đơn giao: rời tủ khi có `roi_bep_luc`, hãng xe báo đã lấy hàng, hoặc Đã giao. Đã phân công người mà chưa đi thì bánh vẫn trong tủ.
- Khách tự lấy: rời tủ khi bấm Khách đã lấy. Bánh giữ chỗ, chờ chốt vẫn trong tủ.
- Không lấy ô Bán được làm mốc: ô đó đã trừ cả giữ chỗ, chờ chốt và bán sau chốt.

### Tab của Sales: đếm theo ngày làm
Một ô tổng không đủ, vì chốt ngày phải biết bánh còn lại thuộc lô nào. Bánh chỉ có một ngày làm thì một ô; có nhiều ngày làm thì mỗi ngày một ô, đọc theo tem hộp. Dùng tiếp cơ chế Đã kiểm đếm (`ghi_dem_tay`).

### Nối Nhận bánh với đợt nhập
Mỗi đợt ở Kiểm bánh nhớ mình lấy từ dòng nhận nào. Sửa, xoá bên Nhận bánh thì đợt đó đổi theo số tuyệt đối, không cộng thêm. Đợt quầy đã gõ tay thì máy hỏi "cùng chuyến này không", không tự đoán theo số bằng nhau. Kiểm bánh chỉ có 6 đợt, nhận nhiều hơn thì gộp vào đợt cuối.

### Máy chỉ chỗ lệch
Nhầm size (size này thiếu đúng số size kia dư), đơn quên bấm giao, đơn huỷ hoặc đổi món sau khi làm, bánh nhận chưa ghi. Bấm vào mở đúng đơn. Không ra thì chọn lý do: hỏng, tặng, ăn thử, chưa rõ. Còn lệch vẫn chốt được, chỉ nhắc (QT-35).

### Không làm
Không ghi vào sổ kho ERPNext, không sinh bút toán. Không đếm đồ kèm hằng ngày.

## Thứ tự
1. In danh sách món; Phiếu đếm bánh và đếm kín cho tab hai quầy (đã có sẵn phép tồn, ô đếm, ô lệch).
2. Nối Nhận bánh, phép tồn trong tủ, đếm theo ngày làm cho tab Sales. Nguồn số phải sạch trước thì gợi ý lệch mới đúng.
3. Máy chỉ chỗ lệch, chụp phiếu đếm cho máy đọc, dòng báo giám đốc ở màn Hôm nay.
