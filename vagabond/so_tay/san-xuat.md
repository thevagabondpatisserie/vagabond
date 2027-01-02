# Sản xuất và công thức

## Lập kế hoạch sản xuất cho một ngày
Từ khoá: kế hoạch sản xuất, KHSX, production plan, lên kế hoạch, tính nguyên liệu trong ngày, nổ BOM, bao nhiêu bánh phải làm, phiếu kế hoạch, huỷ kế hoạch, lập lại kế hoạch

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Quản lý sản xuất, bếp trưởng; bếp phó chỉ xem | Lập kế hoạch sản xuất (/lap-ke-hoach-san-xuat) | [[Lập kế hoạch cho ngày này]] |

Máy gom mọi phiếu yêu cầu sản xuất hẹn cho một ngày (kể cả phiếu quá hạn) rồi tính ra thành phẩm, bán thành phẩm, nguyên liệu. Nửa đêm máy tự lập phiếu cho ngày mới.

**Các bước**
1. Bấm [[◀ Hôm trước]] hoặc [[Hôm sau ▶]] để chọn ngày bếp làm.
2. Ngày chưa có phiếu: bấm [[Lập kế hoạch cho ngày này]], rồi [[Lập kế hoạch]].
3. Đọc ba thẻ Thành phẩm, Bán thành phẩm, Nguyên liệu: mỗi món có Cần, Tồn đầu, Tồn giờ, Phải làm.
4. Lọc bếp: [[Cả hai bếp]], [[Pastry]], [[Baker]].
5. Lọc tình trạng: [[Phải làm]], [[Thiếu một phần]], [[Đã có lệnh]], [[Đủ tồn]].
6. Bấm vào thẻ một món để xem nguyên liệu của món đó.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Ngày ... đã có phiếu kế hoạch ... rồi, không lập thêm | Mỗi ngày một phiếu, mở phiếu đó ra dùng |
| Không có phiếu yêu cầu sản xuất nào hẹn ngày ... | Chưa điểm bán nào gửi yêu cầu cho ngày đó |

**Lưu ý**
- Huỷ phiếu: bấm [[Các phiếu kế hoạch]], chọn phiếu, bấm [[Huỷ phiếu]]. Phiếu đã có lệnh sản xuất thì phải huỷ các lệnh đó trước.
- Chỉ quản lý sản xuất và giám đốc lập, huỷ phiếu.

## Ra lệnh sản xuất từ kế hoạch
Từ khoá: tạo lệnh từ kế hoạch, ra lệnh, work order, LSX, lệnh sản xuất hàng loạt, tick chọn món, đổi kho nhập, sửa số cần, đặt lại tồn, tồn giờ

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Quản lý sản xuất, bếp trưởng | Lập kế hoạch sản xuất (/lap-ke-hoach-san-xuat) | [[Hoàn thành, tạo lệnh sản xuất]] |

Từ phiếu kế hoạch, bếp ra lệnh cho từng món hoặc nhiều món một lượt.

**Các bước**
1. Một món: bấm vào thẻ món, xem dòng Nhập vào, bấm [[đổi kho]] nếu cần.
2. Muốn làm khác số máy tính: gõ vào ô Cần trên thẻ.
3. Bấm [[Hoàn thành, tạo lệnh sản xuất]].
4. Nhiều món: tick ô vuông đầu các thẻ, bấm [[Tạo lệnh cho N món đã chọn]], rồi [[Tạo N lệnh]].
5. Chốt cả kế hoạch: chưa tick món nào, bấm [[Chốt kế hoạch: tạo lệnh cho N món còn phải làm]], rồi [[Tạo N lệnh]].
6. Bấm [[Xem lệnh đã tạo]] để sang màn Sản xuất.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Món ... đã ra lệnh đủ số rồi | Không cần ra thêm |
| Chọn kho nhập trước đã | Bấm [[chọn kho]] trên thẻ |
| Kho ... không phải kho bếp | Bánh nhập kho bếp trước, chuyển sang điểm bán bằng phiếu điều chuyển riêng |
| Món ... không quản tồn kho, nó tự nổ trong lệnh của món cha | Đây là mặt hàng ảo, không cần lệnh riêng |

**Lưu ý**
- Ô Tồn giờ gõ được: gõ số mới rồi rời ô, máy hỏi Đặt tồn, bấm [[Ghi phiếu kiểm kê]] là máy ghi một phiếu kiểm kê THẬT ngay lúc đó. Ô Tồn đầu không sửa được.
- Lệnh cấp 1, cấp 2 do Chốt kế hoạch tạo: bấm ✓ món chính mà cấp dưới còn thiếu thì máy dùng chính các lệnh này (v649), không tạo lệnh mới.

## Xin chuyển nguyên liệu từ kho tổng về bếp
Từ khoá: chuyển nguyên liệu, xin nguyên liệu, chuyển kho nguyên liệu cho sản xuất, material transfer, kho tổng 307, lấy hàng về bếp, thiếu nguyên liệu ở bếp

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, quản lý sản xuất; kho tổng ghi sổ | Lập kế hoạch sản xuất (/lap-ke-hoach-san-xuat), hộp báo thiếu khi Hoàn tất | [[Xin chuyển nguyên liệu]], [[📦 Gửi phiếu xin kho tổng]] |

Kho tổng giao và ghi sổ xong bếp mới Hoàn tất được.

**Các bước**
1. 00:15 mỗi đêm máy tự gửi phiếu cho kế hoạch hôm nay. Muốn xin thêm: mở phiếu kế hoạch, chọn [[Pastry]] hoặc [[Baker]] nếu chỉ xin một bếp, bấm [[Xin chuyển nguyên liệu]], [[Gửi phiếu xin]].
2. Hoàn tất mà kho bếp thiếu: bấm [[📦 Gửi phiếu xin kho tổng]] trên hộp báo.
3. Zalo báo nhóm Kho. Kho lập phiếu ở Xuất điều chuyển: món đã điền sẵn, sửa số rồi ghi sổ.
4. Bếp bấm Hoàn tất lại lệnh.

**Vì sao bị chặn**
| Máy báo Để riêng | Cách gỡ |
|---|---|
| Đã ngừng dùng | Thay bằng mã đang dùng trong công thức, kế hoạch |
| Chưa khai Bếp phụ trách | Mở món bánh, chọn Bếp phụ trách |
| Bán thành phẩm chưa có công thức | Lên công thức cho món đó |

**Lưu ý**
- Máy tính theo bánh CHƯA làm, trừ hàng kho bếp có và phần đã xin. Bấm hai lần không ra hai phiếu.
- Phiếu chỉ có món Kho tổng còn hàng. Món hết thì 06:00 tự vào Gom yêu cầu mua, cần gấp thì báo Thu mua.
- Phần Kho chưa giao của phiếu máy hôm trước tính lại vào phiếu mới.
- Hộp, túi và món làm ở quầy không nằm trong phiếu này.
- Bếp này thiếu mà bếp kia còn: xem mục "Chuyển nguyên liệu giữa hai bếp".

## Chuyển nguyên liệu giữa hai bếp
Từ khoá: chuyển kho giữa hai bếp, mượn nguyên liệu bếp kia, Baker sang Pastry, Pastry sang Baker, điều chuyển nội bộ, stock transfer, thiếu hàng bếp này còn bếp kia

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp trưởng, quản lý sản xuất, kho | Xuất điều chuyển (/xuat-dieu-chuyen) | [[Ghi sổ phiếu chuyển]] |

Khi bấm Hoàn tất bị báo thiếu kèm câu "Mã này đang còn ở ... tại kho ...", chuyển phần thiếu từ kho đang còn sang kho Nguyên liệu của bếp làm lệnh.

**Các bước**
1. Mở màn Xuất điều chuyển, bấm nút tròn dấu cộng.
2. Chọn Kho xuất là kho đang còn hàng, Kho nhận là kho Nguyên liệu của bếp đang làm.
3. Bấm [[+ Thêm hàng]], chọn mã, gõ số lượng.
4. Bấm [[Ghi sổ phiếu chuyển]].
5. Quay lại lệnh sản xuất, bấm Hoàn tất lại.

**Lưu ý**
- Ghi sổ xong hàng đã nằm ở kho nhận; bên nhận vẫn đếm lại khi nhận.
- Kho không hiện trong ô chọn là do tài khoản chưa được cấp kho đó, nhờ quản lý mở quyền.

## Xem bảng bếp hôm nay
Từ khoá: bảng bếp, việc bếp hôm nay, danh sách bánh cần làm, phiếu yêu cầu sản xuất, YCSX, đánh dấu đã làm, xác nhận đã giao, kitchen board

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, bếp phó | Bảng bếp hôm nay (/bang-bep-hom-nay) | [[Xác nhận đã giao N phiếu]] |

Gộp mọi phiếu yêu cầu sản xuất của một ngày theo món, để bếp biết tổng số bánh cần làm và giờ cần lấy.

**Các bước**
1. Chọn ngày: [[Hôm qua]], [[Hôm nay]], [[Ngày mai]] hoặc chip lịch (gõ nn/tt/nnnn).
2. Mặc định chỉ thấy phiếu gửi cho bếp mình; bấm [[Tất cả bếp]] để xem hết.
3. Ở phần Cần làm - gộp theo món, bấm một món để đánh dấu đã làm (bấm lại để bỏ).
4. Mọi món của phiếu đã đánh dấu thì phiếu hiện Sẵn sàng giao.
5. Bấm [[Xác nhận đã giao N phiếu]], rồi [[Xác nhận]]. Phiếu sang Đã giao.

**Lưu ý**
- Dòng "Còn N phiếu của những ngày trước chưa xác nhận xong": bấm [[Hôm qua]] để xem phiếu cũ.
- Đánh dấu đã làm ở đây KHÔNG trừ kho. Trừ nguyên liệu và nhập thành phẩm là lúc bấm Hoàn tất lệnh sản xuất.

## Tạo lệnh sản xuất
Từ khoá: tạo lệnh sản xuất, lệnh sản xuất mới, work order, LSX, ra lệnh, sản xuất bánh, làm bánh, chọn món cần làm, quét mã món

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, bếp phó, quản lý sản xuất | Sản xuất (/san-xuat) | [[Tạo N lệnh sản xuất]] |

**Các bước**
1. Bấm nút tròn dấu cộng góc dưới để vào Tạo lệnh sản xuất.
2. Kiểm Lấy nguyên liệu từ kho và Nhập thành phẩm vào kho (máy tự chọn theo chặng của món).
3. Chọn khoảng nhu cầu: [[Đến hôm nay]], [[Đến ngày mai]], [[Đến hết tuần]].
4. Gõ tên, mã vào ô Tìm tên hoặc mã món, hoặc bấm nút máy ảnh để quét mã vạch.
5. Bấm dấu cộng trên thẻ món. Lấy hết thì bấm [[✓ Chọn tất cả N món đang cần]].
6. Món ngoài phiếu yêu cầu: bấm [[+ Thêm món ngoài phiếu yêu cầu]].
7. Chỉnh Số lượng sẽ làm trên từng thẻ, bấm [[Tạo N lệnh sản xuất]].
8. Máy chuyển sang màn Bán thành phẩm cần làm (xem mục riêng).

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Chưa chọn món nào | Bấm dấu cộng trên ít nhất một thẻ |
| Chưa chọn kho nguyên liệu hoặc kho thành phẩm | Chọn hai ô kho ở đầu màn |
| Thẻ ghi Chưa có công thức | Bấm [[Khai nguyên liệu đã dùng]] |

**Lưu ý**
- Mỗi thẻ hiện Phòng ban cần, Đã có lệnh, Tồn thành phẩm để tránh làm trùng. Máy không tự tick sẵn món nào.

## Bán thành phẩm cần làm sau khi tạo lệnh
Từ khoá: bán thành phẩm, BTP, ruột bánh, bánh khuôn, C1, C2, lệnh bán thành phẩm, lệnh con, sub assembly, nhiều cấp, làm tươi, BTP còn thiếu

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, quản lý sản xuất | Sản xuất (/san-xuat), màn Bán thành phẩm cần làm | [[Duyệt và tạo N lệnh]] |

Ngay sau khi tạo lệnh, máy tính bán thành phẩm có giữ tồn (ruột bánh, bánh khuôn) còn thiếu: Công thức cần, Tồn kho NVL, Còn thiếu.

**Các bước**
1. Bấm dấu ✓ trên từng thẻ để chọn hoặc bỏ, chỉnh Số lượng sẽ làm.
2. Bấm [[Duyệt và tạo N lệnh]]. Máy có thể hỏi tiếp cấp dưới, tối đa bốn cấp.
3. Không cần làm thì bấm [[Bỏ qua bước này]].

**Lưu ý**
- Bán thành phẩm nhập về kho Nguyên liệu của bếp, không vào kho Thành phẩm.
- Mặt hàng ảo, loại làm tươi, ruột bánh cấp 1 và bánh khuôn cấp 2 KHÔNG hiện ở đây: máy tự trừ hoặc tự làm khi bấm Hoàn tất lệnh món cha.
- Hiện "Không cần làm thêm bán thành phẩm nào" là tồn đã đủ.

## Hoàn tất lệnh sản xuất
Từ khoá: hoàn tất lệnh, hoàn thành lệnh sản xuất, xong lệnh, nhập kho thành phẩm, trừ nguyên liệu, báo sản lượng, cân thực tế, hao hụt, manufacture, finish work order, ghi sổ nhiều lệnh, số cân, lấy kho tổng

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, bếp phó, quản lý sản xuất | Sản xuất (/san-xuat) | [[Hoàn tất]] |

Hoàn tất là lúc máy trừ nguyên liệu, nhập thành phẩm. Bút toán kho ghi xong không sửa lại được.

**Các bước**
1. Bấm dấu ✓ cuối dòng lệnh, hoặc mở lệnh rồi bấm [[Hoàn tất]].
2. Hộp Hoàn tất lệnh sản xuất: gõ Số lượng làm theo lệnh (để trừ nguyên liệu).
3. Gõ Thực tế cân được (để nhập kho), bắt buộc. Đổi đơn vị ở ô cạnh số nếu cần.
4. Chip Lần trước gợi ý số.
5. Bấm [[Hoàn tất]] ở cuối hộp.
6. Cấp 1, cấp 2, làm tươi thiếu: hộp Máy làm luôn giúp bếp, bấm nút xanh.
7. Kho bếp thiếu: máy dừng, bấm [[📦 Gửi phiếu xin kho tổng]], kho giao xong bấm lại.
8. Nhiều lệnh cùng món: ✓ thẻ gộp, gõ tổng số; máy kiểm nguyên liệu rồi [[Ghi sổ N lệnh]].

**Hạch toán** (từ 01/10/2026, mang trung tâm chi phí của bếp)
| Nợ | Có | Khi nào |
|---|---|---|
| 621 | 152 | Dòng nguyên liệu bị trừ |
| 1551 | 154 | Thành phẩm nhập kho Thành phẩm |
| 152 | 154 | Bán thành phẩm nhập kho Nguyên liệu của bếp |

**Lưu ý**
- Từ v648 chỉ bấm Hoàn tất món chính: máy làm phần cấp 1, cấp 2 thiếu (ghi máy làm thêm).
- Cân ít hơn số làm thì phần chênh là hao hụt, lệnh vẫn đóng.
- Số cân phải là số cân thật: xem mục "Ghi số cân thật để tính được hao hụt".
- Bị chặn: xem mục "Vì sao không hoàn tất được lệnh sản xuất".

## Xin bếp làm bánh để chụp hình, quay phim
Từ khoá: chụp hình bánh, chụp ảnh, quay phim, bánh marketing, bánh không bán, KHÔNG BÁN, xin bánh, hình quảng cáo, food styling, YCSX chụp hình

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Marketing lập; Bếp làm; Quản lý kho ghi sổ | Phiếu yêu cầu sản xuất (/phieu-yeu-cau-san-xuat) | [[Chụp hình]] |

Không nhờ Sales lên đơn, không nhắn Zalo. Marketing lập một phiếu, phần còn lại hệ thống lo.

**Các bước**
1. Marketing: mở Phiếu yêu cầu sản xuất, bấm nút +, chọn [[Chụp hình]] ở ô Làm bánh để.
2. Chọn bếp, ngày và giờ cần, bấm [[Tiếp tục]], chọn món đúng size, số lượng. Góc chụp, kiểu trang trí ghi ở Ghi chú.
3. Bấm [[Lưu và gửi]]. Bill bếp ra dải đen KHÔNG BÁN.
4. Bếp: làm như phiếu thường, hoàn tất lệnh sản xuất, để bánh lại kho thành phẩm của bếp, không giao ra cửa hàng.
5. Marketing nhận tin "Bánh chụp hình đã xong", tới bếp lấy bánh.
6. Quản lý kho: mở Xuất dùng nội bộ, phiếu đã soạn sẵn, bấm [[Ghi sổ phiếu này]].

**Vì sao chưa có phiếu xuất dùng**
| Trong phiếu hiện | Cách gỡ |
|---|---|
| Phiếu được soạn sẵn khi bếp làm xong và bánh vào kho | Chờ bếp hoàn tất lệnh sản xuất |
| Bánh đã có trong kho của bếp mà chưa có phiếu xuất dùng | Bấm [[Soạn phiếu xuất dùng]] |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| Marketing 641x | Tài khoản kho xuất | Khi quản lý kho ghi sổ |

**Lưu ý**
- Phiếu nhiều món thì chờ đủ món mới soạn phiếu xuất dùng. Cần lấy trước món đã xong thì bấm [[Soạn phiếu xuất dùng]].
- Huỷ yêu cầu thì phiếu xuất dùng chưa ghi sổ cũng bỏ theo.

## Bill bếp: Yêu cầu sản xuất tự in ra giấy
Từ khoá: bill bếp, máy in bill, tự in, Xprinter, yêu cầu sản xuất, in lại, hết giấy, đơn gấp, phiếu huỷ, chương trình in

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, quản lý sản xuất | Bill bếp (/bill-bep) | [[In lại]] |

Có Yêu cầu sản xuất là máy in của bếp nhận tự ra bill.

**Các bước**
1. Nghe kêu thì lấy bill. Dải đen GẤP: cần hôm nay. KHÔNG BÁN: bánh chụp hình.
2. Đếm món với dòng cuối bill, làm xong món nào tích ô món đó.
3. Bill có dải đen HUỶ: bỏ bill cũ cùng mã phiếu, không làm.
4. Bill mất hay mờ: Trang chủ, [[Bill bếp]], bấm [[In lại]] ở đúng dòng.

**Lắp máy lần đầu (quản lý sản xuất, giám đốc)**
1. Cắm máy in Xprinter khổ 80mm vào mạng của bếp, lắp giấy.
2. Trong [[Bill bếp]], bấm [[Cài đặt máy in]], giám đốc bấm [[Tạo khoá cho chương trình in]].
3. Cài chương trình in trên máy tính của Sales (chung mạng), dán khoá.
4. Chạm địa chỉ máy in tìm thấy, tích [[Tự in khi có Yêu cầu sản xuất]], bấm [[Lưu]] rồi [[In thử]].

**Vì sao bill chưa ra**
| Máy báo | Cách gỡ |
|---|---|
| Chương trình in mất kết nối | Mở máy tính của Sales, xem mạng; bill tự in bù |
| Máy in hết giấy, Máy in đang mở nắp | Thay giấy, đóng nắp; khoảng 30 giây sau bill tự ra |
| Không nối được máy in | Bật máy in, xem dây mạng |

**Lưu ý**
- Bill chờ quá 5 phút thì Zalo báo nhóm nhận tin Yêu cầu sản xuất mới.
- Bill ghi IN LẠI, xem đã có bill này chưa: so mã phiếu, bỏ tờ thừa.
- Phiếu đã qua ngày cần thì không in bù (Bỏ qua).
- Bill không thay Sổ lệnh sản xuất, Sổ kho bếp và phiếu cân mẻ. Đơn event chưa ra bill.

## In giấy cho bếp
Từ khoá: in giấy, phiếu máy soạn, yêu cầu sản xuất, tồn trong tủ, kiểm kê, sổ lệnh sản xuất, sổ kho bếp, danh mục bán thành phẩm, danh mục nguyên liệu, phiếu cân mẻ, món mới, event

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp trưởng, kế toán | In giấy cho bếp (/in-giay-cho-bep) | [[In]] |

**Các bước**
1. Trang chủ, bấm [[In giấy cho bếp]].
2. Tối: chọn [[Ngày mai]], bấm [[Máy soạn phiếu ngày ...]], in [[Sổ kho có sẵn tồn bán thành phẩm]] thay Sổ kho trống. Sáng bếp ghi Tồn ở phần 3, đánh dấu món làm, chụp gửi.
3. Kế toán chạm món bếp đánh dấu hoặc [[Chọn tất cả]] (thiếu thì [[+ Món khác ngoài danh sách]]), bấm [[In phiếu cân mẻ: ...]]. Món chưa có công thức ở cuối; cần tờ trống thì chọn số tờ.
4. Giấy ghi hằng ngày (chữ chìm theo loại): [[Sổ lệnh sản xuất]] (bánh thành phẩm), [[Sổ kho bếp]], [[Phiếu xuất làm event]], [[Danh mục bán thành phẩm]], [[Danh mục thành phẩm]], [[Danh mục nguyên liệu]].
5. Thêm: [[+ Bán thành phẩm]] hoặc [[+ Thành phẩm]], tối đa 30 món.
6. Chọn số tờ mỗi món, bấm [[In N tờ]].
7. Món chưa có trên hệ thống: bấm [[Phiếu cân mẻ trống (món mới)]]. Món đang thử: [[Tờ thử món trống]].
8. Xem "Tờ giấy Hướng dẫn chế biến".

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Trình duyệt đang chặn cửa sổ in | Cho phép cửa sổ bật lên rồi bấm lại |
| Chọn tối đa 30 món một lần | In nhiều lượt |

**Lưu ý**
- Ảnh phần 3 là phiếu kiểm kê, kế toán duyệt mới vào sổ kho.
- Tên nguyên liệu chép đúng Danh mục.
- Ô ★ viền đậm chỉ ghi GRAM phần dùng được; số cái điền vào ô đúng size. Cách điền đã in sẵn trong ô.

## Bán thành phẩm chỉ cân 3 lần
Từ khoá: cân 3 lần, ngày nào cũng cân, số trung bình, đủ 3 lần, thôi in phiếu, không thấy phiếu cân, lần cân, tiến độ cân, cân lại, ô sao

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp trưởng, bếp phó, kế toán | In giấy cho bếp (/in-giay-cho-bep) | [[Tiến độ cân 3 lần]] |

**Các bước**
1. Mỗi bán thành phẩm cân ở 3 ngày khác nhau rồi thôi. Phiếu in sẵn Lần cân 1, 2 hay 3 trên 3.
2. Cân xong ghi số gram vào ô ★ viền đậm, làm nhiều mẻ thì ghi thêm số mẻ. Chụp gửi nhóm Zalo của bếp, hệ thống tự đọc và đếm.
3. Món đủ 3 lần thì không còn phiếu cân và không bị đòi giấy. Cứ làm theo công thức.
4. Muốn biết món nào đủ: trang chủ, [[In giấy cho bếp]], bấm [[Tiến độ cân 3 lần]].
5. Hệ thống chưa đọc được một tờ: chạm món, chọn Ghi một lần cân, chọn ngày trên giấy, gõ số gram một mẻ. Đọc sai số của một ngày cũng làm vậy, số mới thay số cũ.
6. Đổi công thức hay đọc sai ngày: chạm món, chọn Cân lại từ đầu. Phiếu in trở lại.

**Lưu ý**
- Bỏ trống ô ★ thì lần cân đó không tính. Số mâm ghi trong ngoặc, sau số gram.
- Cân nhiều tờ trong một ngày vẫn là một lần, lấy tờ gửi sau.
- Mousse, cheesecake đủ 3 lần thì thôi cân, vẫn chọn được để in tờ chỉ ghi số cái.
- Món đã đủ thì số đã chốt, ảnh gửi thêm không cộng vào.
- Số trung bình chỉ để xem. Công thức chỉ đổi khi người có quyền sửa và ghi sổ.
- Hệ thống đọc cả ảnh chụp và tệp PDF gửi trong nhóm.

## Món thử của R&D: ghi giấy rồi chụp
Từ khoá: R&D, món thử, thử món, test món, thử công thức, tờ thử món, lần thử, mẫu thử, xuất kho thử món, Sonneto Lab

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, R&D | Giấy và nhóm Zalo của bếp | Chụp, gửi |

Bếp không nhập gì trên máy. Khoảng 15 phút sau khi gửi ảnh, lần thử hiện ở R&D, Món đang thử; phiếu xuất kho nháp hiện ở Hàng dùng thử.

**Các bước**
1. Món thử lần đầu: in [[Tờ thử món trống]] ở In giấy cho bếp. Lần sau: mở món ở Món đang thử, bấm [[In tờ thử lần ...]], tờ có sẵn số lần trước.
2. Cân tới đâu ghi vào cột Cân thật tới đó.
3. Đánh dấu Lấy ở (Lab, Pastry hoặc Baker), các ô nếm thử, Bếp trưởng chốt.
4. Chụp cả tờ, gửi nhóm Zalo của bếp.
5. Không có tờ in: ghi sổ hay giấy trắng, đầu trang ghi chữ THỬ, rồi tên món, nguyên liệu, số cân.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Trình duyệt đang chặn cửa sổ in. Cho phép cửa sổ bật lên rồi bấm lại. | Cho phép cửa sổ bật lên |

**Lưu ý**
- Ô Cân thật trống là chưa ghi, hệ thống không lấy số lần trước thay vào.
- Gửi lại cùng một tờ thì sửa số của lần đó, không lấy hàng hai lần.
- Nhóm Zalo phải được chọn ở Cài đặt, Tin Zalo thì hệ thống mới đọc ảnh.

## Xem các lần thử món và xuất kho hàng dùng thử
Từ khoá: món đang thử, hàng dùng thử, tờ chờ xem lại, xác nhận số cân, phiếu xuất món thử, R&D, chờ ghi sổ

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| R&D, kế toán giá thành | Món đang thử (/mon-dang-thu) | [[Xác nhận dòng này]] |
| Quản lý kho | Hàng dùng thử (/hang-dung-thu) | [[Ghi sổ]] |

**Các bước**
1. Mở [[Món đang thử]], chọn món, chạm một lần thử: ảnh giấy nằm cạnh số đọc được.
2. Dòng Chờ xác nhận: chạm vào, chọn nguyên liệu, sửa số, bấm [[Xác nhận dòng này]].
3. Giấy chưa đánh dấu Lấy ở: bấm [[Chọn kho]].
4. Quản lý kho mở [[Hàng dùng thử]], chọn phiếu Chờ ghi sổ, bấm [[Ghi sổ]].
5. Có [[... tờ chờ xem lại]]: mở ra, bấm [[Chọn món cho tờ này]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Dòng này đã ghi sổ kho nên không sửa được nữa. | Nhờ quản lý kho điều chỉnh |
| Đã có phiếu xuất ở kho ... | Bỏ phiếu nháp rồi đổi kho |
| Giấy này vừa được đọc lại. ... | Mở lại lần thử |
| Chỉ quản lý kho, kế toán giá thành và người soạn công thức được xác nhận tờ thử. | Nhờ một trong những người đó |

**Lưu ý**
- Số như 1.500 luôn chờ xác nhận vì có thể là 1,5.
- Tiền hàng chỉ người xem được giá vốn mới thấy.

## Phiếu mẻ lớn: giao công thức đã chốt cho bếp
Từ khoá: phiếu mẻ lớn, mẻ lớn, nhân công thức, bàn giao công thức, chốt công thức, nướng mẻ lớn, R&D, bếp pastry, cân thật

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, R&D | Món đang thử (/mon-dang-thu) | [[In phiếu mẻ lớn]] |

Lần thử gần nhất đã chốt Đạt thì nút mới hiện. Phiếu in sẵn số cần cân, cách làm và lưu ý của R&D.

**Các bước**
1. R&D đánh dấu Đạt trên tờ thử, chụp gửi nhóm Zalo.
2. Mở [[Món đang thử]], chọn món, bấm [[In phiếu mẻ lớn]].
3. Chọn số lần nhân từ mẻ thử.
4. Bếp cân tới đâu ghi vào cột Cân thật tới đó; ghi chỗ phải chỉnh, ra được, bỏ đi.
5. R&D đánh dấu Đạt hoặc Sửa tiếp. Chụp cả tờ, gửi nhóm Zalo.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Lần thử gần nhất chưa chốt Đạt. ... | Đánh dấu ô Đạt trên tờ thử, chụp gửi lại |
| Phiếu này đã có giấy gửi về. In phiếu mới. | Bấm In phiếu mẻ lớn, chọn In phiếu mới |
| Phiếu này in theo công thức cũ. ... | Bếp trưởng đã chốt công thức khác. Chọn In phiếu mới |

**Lưu ý**
- Bếp cân khác số in quá 2% thì mẻ lớn sau in theo số đã chỉnh.
- Dòng ghi Hỏi R&D là số trên tờ thử chưa rõ.
- Chụp thấy rõ mã ở góc trên của phiếu. Mã bị che thì giấy nằm ở Tờ chờ xem lại: bấm [[Chọn món cho tờ này]], chọn đúng phiếu mẻ lớn đã in.
- Bánh mẻ lớn đem bán thì trừ kho khi ghi sản xuất. Mẻ chỉ để thử: mở mẻ đó, bấm [[Chọn kho]] để có phiếu xuất.
- Cân đủ 3 mẻ thì lấy trung bình để lập công thức. Công thức chỉ đổi khi người có quyền duyệt.

## In thành bộ theo bánh
Từ khoá: in thành bộ, in theo bánh, bộ bánh, bộ dùng chung, kẹp giấy theo bánh, in theo bếp, bếp pastry, bếp baker

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp trưởng, kế toán | In giấy cho bếp (/in-giay-cho-bep) | [[Theo bánh]] |

**Các bước**
1. Trang chủ, [[In giấy cho bếp]], chọn ngày nhận, bấm [[Máy soạn phiếu ngày ...]].
2. Chip [[Theo bánh]] mở sẵn. Chọn [[Bếp Pastry]], [[Bếp Baker]] hoặc [[Cả hai bếp]].
3. Chạm bánh cần in hoặc [[Chọn tất cả]], bấm [[In bộ ...]] ở đáy màn.
4. Kẹp các tờ cùng tên trên dải đen thành một bộ. Tờ 1/3, 2/3, 3/3 là đủ bộ.
5. Cân bộ [[Dùng chung]] trước, rồi tới từng bánh.
6. Ghi số cân thật, số mẻ; số cái ghi vào ô đúng size. Ô nào cũng in sẵn đơn vị.

**Lưu ý**
- Bộ Dùng chung gồm bán thành phẩm từ 2 bánh đã chọn trong lần in cùng dùng. Nên chọn hết bánh của bếp rồi in một lần.
- Tờ ráp bánh in công thức cho 1 cái, số bánh cần làm ở góc phải đầu mục. Cột Cân lấy ra thật ghi tổng cho cả số bánh làm.
- Cột Lấy ở đâu chỉ đúng mục, đúng tờ. Phần bếp khác làm thì ghi tên bếp đó và nằm ở xấp của bếp đó.
- Bán thành phẩm đã đủ 3 lần cân không còn bảng cân trong bộ. Cột Lấy ở đâu ghi "đủ 3 lần cân, làm theo công thức".
- Bán thành phẩm còn sẵn trong tủ thì gạch chéo cả mục.
- Góc phải đầu mỗi tờ có ảnh món. Ảnh lấy từ hồ sơ món; thiếu hoặc sai ảnh thì đổi ảnh bìa ở thẻ Bánh.
- Số bánh làm ra vẫn ghi ở Sổ lệnh sản xuất.
- Bánh nằm sai bếp: sửa ô Bếp phụ trách trên món. Bánh chưa có công thức thì chưa in được bộ, tên hiện ở cuối danh sách.

## Ghi Sổ lệnh sản xuất
Từ khoá: sổ lệnh sản xuất, ghi sổ lệnh, làm xong, thiếu vì, làm thiếu bánh, giao D1, giao Sales, giao NVHTN, giao cho ai, nơi nhận, nhập kho nào, số bánh làm ra

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp trưởng, Bếp phó, nhân viên bếp | In giấy cho bếp (/in-giay-cho-bep) | [[Sổ lệnh sản xuất có sẵn thành phẩm]] |

**Các bước**
1. In tờ có sẵn thành phẩm: đã có mã, tên, số Yêu cầu sản xuất, số từng nơi cần.
2. Cuối ngày đếm bánh, ghi vào cột ★ LÀM XONG. Mỗi món một dòng.
3. Bếp Pastry: ghi số bánh đã giao vào ô Giao D1, Giao Sales, Giao NVHTN. Không giao nơi nào thì ghi 0. Ghi số giao thì phải ghi cả LÀM XONG.
4. Có bánh hỏng thì ghi cột Hỏng, bỏ.
5. Làm ít hơn số cần thì tích một ô ở cột Thiếu vì: Hỏng, Thiếu nguyên liệu, Dời ngày, Khác.
6. Chụp cả tờ giấy, gửi nhóm Zalo của bếp.

**Lưu ý**
- Chữ nhỏ "cần 5" trong ô Giao là số nơi đó xin. Ô xám là nơi không xin món này, giao thêm vẫn ghi được.
- Bánh còn ở bếp thì không cần ghi riêng.
- Tờ của bếp khác không có ô Giao: bếp đó vẫn lập phiếu chuyển kho.
- Làm thêm rồi gửi tờ nữa thì ghi TỔNG cả ngày, vì tờ sau thay tờ trước.
- Tờ trống dùng khi chưa có Yêu cầu sản xuất. Món trong tờ in sẵn mà không làm thì ghi 0.
- Tờ in từ trước vẫn gửi được, hệ thống đọc được cả hai mẫu.

## In phiếu cân mẻ thành phẩm
Từ khoá: phiếu cân mẻ thành phẩm, in cấp thành phẩm, cân bánh thành phẩm, ruột bánh, bánh khuôn, công thức bánh

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp trưởng, kế toán | In giấy cho bếp (/in-giay-cho-bep) | [[+ Thành phẩm]] |

**Các bước**
1. Trang chủ, [[In giấy cho bếp]], phần Phiếu cân mẻ, bấm [[+ Thành phẩm]], tìm và chọn bánh.
2. Chọn số tờ, bấm [[In N tờ]]. In chung với bán thành phẩm được.
3. Theo phiếu Yêu cầu sản xuất: chọn ngày, bấm [[Máy soạn phiếu ngày ...]], chọn chip [[Thành phẩm]], chạm bánh cần in rồi bấm [[In phiếu cân mẻ: ...]] ở đáy màn.
4. Bếp ghi ô ★ Cân cho mấy bánh (chữ nhỏ trong ô nhắc số phiếu cần) và số cân lấy ra thật, tổng cho cả số bánh.
5. [[Sổ lệnh sản xuất có sẵn thành phẩm]] (sau khi máy soạn): có sẵn mã, tên, số trên phiếu, mỗi bếp một tờ. Bếp ghi ngày làm và số đếm thật.
6. [[Danh mục thành phẩm]]: in dán cạnh Sổ lệnh để chép Mã món.

**Lưu ý**
- Tờ có dải đen THÀNH PHẨM và gờ đen bên trái là phiếu thành phẩm; tờ nền trắng là bán thành phẩm.
- Tờ này chỉ ghi nguyên liệu. Số bánh làm ra vẫn ghi ở Sổ lệnh sản xuất, không ghi hai nơi.
- Máy mở sẵn ruột bánh, bánh khuôn thành từng thứ cần cân. Đã làm sẵn trong tủ thì chỉ ghi số cái, không cân lại các dòng bên dưới.
- Tên nguyên liệu trên giấy lấy từ danh mục Hàng hoá. Đổi tên món thì in lại là có tên mới.
- Chỉ in công thức mặc định đang dùng. Bánh không thấy trong ô chọn là chưa có công thức hoặc đã ngưng.

## Ghi số cân thật để tính được hao hụt
Từ khoá: số cân, cân thật, lệnh không cân, dữ liệu hao hụt, Thực tế cân được, tin Zalo thứ Hai, kiểm kê kho bếp, hao hụt nguyên liệu

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, bếp phó, quản lý sản xuất | Sản xuất (/san-xuat) | [[Hoàn tất]] |

Hao hụt chỉ đo được khi số nhập kho là số cân thật của mẻ.

**Các bước**
1. Khi hoàn tất lệnh, cân mẻ thật rồi gõ ô Thực tế cân được.
2. Không chép lại Số lượng làm theo lệnh vào ô Thực tế cân được.
3. Thứ Hai 08:00 đọc tin Zalo của bếp, sửa từng việc trong tin trước Chủ nhật.

**Lưu ý**
- Tin thứ Hai nêu dấu hiệu cần kiểm số cân (mẻ đơn vị gram, ml có số nhập trùng đúng số của lệnh; mẻ đếm cái không xét), bánh giữ tồn bán ra không thấy phiếu hoàn tất lệnh và kho bếp lâu chưa kiểm kê. Đó là dấu hiệu, không phải kết luận bếp không cân. Xem mục "Dữ liệu hao hụt: tin thứ Hai và báo cáo đủ danh sách" (chương Kế toán).
- Hoàn tất lệnh trừ nguyên liệu đúng theo công thức, nên hao hụt nguyên liệu thật chỉ đo được bằng kiểm kê kho bếp.

## Máy tự ghi sản xuất bánh mỗi đêm
Từ khoá: máy tự ghi, tự hoàn tất lệnh, ghi sản xuất theo số bán, không bấm hoàn tất, Kiểm bánh, Bếp làm, chưa trừ kho

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, kế toán giá thành, Giám đốc | Sản xuất (/san-xuat), Dữ liệu hao hụt (/du-lieu-hao-hut) | [[Hoàn tất]] |

23:35 mỗi đêm hệ thống ghi sản xuất cho bánh đã bán chưa có phiếu làm, từ ngày ở ô "Máy tự ghi sản xuất từ ngày" (Vagabond Settings). Ô trống là tắt.

**Các bước**
1. Sales ghi đúng ô Bếp làm và Huỷ ở Kiểm bánh.
2. Đêm: hệ thống ghi lệnh theo số bán và phần dư ở Kiểm bánh, trừ nguyên liệu kho bếp, nhập bánh vào kho điểm bán, trừ kho cho hoá đơn. Kho bếp thiếu thì chuyển từ Kho tổng (nguyên chai, nguyên bao), Lab hoặc bếp kia sang.
3. Bếp thấy tồn lệch: báo kế toán giá thành huỷ phiếu sai hoặc kiểm kê lại. Phiếu huỷ không ghi lại.
4. Kế toán giá thành mở Dữ liệu hao hụt, xem "Máy chưa ghi đủ sản xuất đêm gần nhất".

**Lý do máy chưa ghi**
| Ghi chú | Cách xử lý |
|---|---|
| Chưa đủ nguyên liệu | Nhập hàng, hoặc khai Đơn vị mua là chai, bao cho món chưa khai |
| Bánh còn tồn ở kho khác, thiếu phiếu chuyển kho | Lập phiếu điều chuyển sang kho điểm bán |
| Đang có lệnh sản xuất mở | Bấm [[Hoàn tất]] lệnh đó, hoặc huỷ nếu tạo nhầm |
| Chưa rõ làm trước hay sau lần đếm kho | [[Hoàn tất]] lệnh rồi đếm lại kho bếp |
| Chưa có công thức đang dùng | Lập và ghi sổ công thức |

**Lưu ý**
- Bếp vẫn hoàn tất lệnh tay được.
- Hoá đơn trước ngày bật và bánh huỷ không được ghi.
- Đếm kho bếp trước hoặc sau khi làm bánh đều được, số đếm giữ nguyên.

## Máy ghi kho bánh Pastry theo Sổ lệnh bếp
Từ khoá: Sổ lệnh sản xuất, số làm xong, giao D1, giao Sales, giao NVHTN, phiếu chuyển bánh, bánh dư, dòng lệch

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp Pastry | Nhóm Zalo bếp | Không có |
| Kế toán giá thành | Dữ liệu hao hụt (/du-lieu-hao-hut) | [[Xuất Excel cho kế toán]] |

Chạy từ ngày ở ô "Bếp Pastry ghi kho theo Sổ lệnh từ ngày" (Vagabond Settings). Trống hoặc chưa tới ngày thì máy chỉ chạy thử: báo số trên tờ, không ghi kho. So khớp với ảnh rồi mới điền ngày.

**Các bước**
1. Bếp ghi ngày làm, số làm xong, số giao từng nơi. Chụp cả tờ gửi nhóm trước 23 giờ.
2. 23:35 máy nhập số làm xong vào kho Pastry - Thành phẩm, lập phiếu chuyển theo số giao. Bánh dư nằm lại kho bếp.
3. Nơi nhận đếm, xác nhận ở màn Hàng chuyển về kho tôi.
4. Sáng kế toán giá thành chỉ xem mục "Sổ lệnh bếp Pastry lệch, cần xem".

**Hay gặp**
| Việc | Máy làm gì |
|---|---|
| Quên gửi tờ | Ghi theo số bán. Hôm sau gửi bù thì ghi phần còn thiếu, muộn hơn thì không tự ghi |
| Món không có trên tờ, chưa ghi giao, chữ không rõ | Ghi theo số bán |
| Chụp lại tờ | Lấy tờ sau. Số nhỏ đi thì để người xem |
| Đã ghi phiếu tay trong ngày | Chỉ ghi phần còn thiếu |
| Vừa kiểm kê bánh đó | Không ghi theo tờ |

**Lưu ý**
- Kế toán huỷ phiếu máy thì máy không ghi lại.
- Bếp Baker không đổi.

## Máy tự chuyển nguyên liệu về kho quầy mỗi đêm
Từ khoá: máy tự chuyển, nguyên liệu quầy, món nước, District 1, D1, chưa trừ kho, phiếu điều chuyển, túi sốt Lab

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kho, Lab, quản lý cửa hàng, kế toán | Điều chuyển kho, Hoá đơn chưa trừ kho | [[Trừ bù]] |

23:35 mỗi đêm hệ thống xem hoá đơn món pha tại quầy District 1 còn chờ trừ nguyên liệu, chuyển phần thiếu về kho quầy rồi trừ kho cho hoá đơn.

**Các bước**
1. Giao hàng cho quầy: lập phiếu điều chuyển ngay trong ngày.
2. Lab làm xong túi sốt, trái cây: hoàn tất lệnh trong ngày.
3. Đêm: hệ thống lấy từ Kho tổng (nguyên chai, nguyên hộp), rồi Lab, rồi bếp. Món nào có thì chuyển món đó.
4. Món các kho đều hết: hoá đơn nằm ở Hoá đơn chưa trừ kho, có hàng thì đêm sau hệ thống trừ tiếp.

**Lưu ý**
- Phiếu có dấu "Máy tự ghi mỗi đêm" là hàng quầy đã nhận và dùng: không giao thêm, không lập phiếu nữa.
- Để hôm sau mới lập phiếu điều chuyển là trừ kho hai lần.
- Món Kho tổng chưa khai Đơn vị mua thì hệ thống không tự chuyển.
- Đếm kho quầy hay Kho tổng lúc nào cũng được, số đếm giữ nguyên.
- Dừng riêng việc này: tích ô "Dừng tự chuyển nguyên liệu về quầy" ở Vagabond Settings, bếp vẫn chạy.
- Báo "đã kiểm kê khớp sổ": kế toán xem hàng lấy ở kho nào rồi lập phiếu điều chuyển từ kho đó.

## Vì sao không hoàn tất được lệnh sản xuất
Từ khoá: không hoàn tất được, lỗi hoàn tất, bị chặn, thiếu hàng, thiếu nguyên liệu, không đủ tồn, kho không đủ, thiếu lô, batch mandatory, lệnh treo, lỗi sản xuất

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, quản lý sản xuất | Sản xuất (/san-xuat) | [[Hoàn tất]] |

Máy không ghi âm kho: thiếu là dừng, không để lại phiếu nháp. Xem chip "Thiếu N nguyên liệu" trên dòng lệnh hoặc chữ đỏ ở Nguyên liệu sẽ trừ trước khi bấm.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Kho ... không đủ ... để trừ / chưa đủ nguyên liệu | Bấm [[📦 Gửi phiếu xin kho tổng]] trên hộp báo, chờ kho tổng giao rồi bấm lại |
| ... Chưa tìm thấy tồn mã này ở kho khác | Kiểm tồn, nhập hàng hoặc kiểm kê lại |
| ... Mã thay thế đã khai đang còn ... | Mã thay nằm ở kho khác, chuyển về đúng kho rồi bấm lại |
| Số làm theo lệnh không được quá số còn lại là ... | Phần dư ghi vào ô Thực tế cân được |
| Lệnh này đã làm đủ số rồi | Không cần hoàn tất nữa |
| Lệnh Đã dừng / Đã đóng nên không hoàn tất được | Ra lệnh mới |
| Chỉ bếp, quản lý sản xuất hoặc giám đốc mới hoàn tất lệnh được | Nhờ quản lý mở quyền |
| Không xác định được kho đích theo chặng ... | Báo quản lý sản xuất |
| Phiếu kiểm kê KK-... đang mở, chưa ghi sổ được | Mã đang được đếm. Người duyệt mở phiếu ở Kiểm kê kho, ghi sổ chênh lệch rồi bấm lại |

**Lưu ý**
- Lỗi máy báo thiếu số lô gần như không còn: từ 30/09/2026 mọi mã đã tắt quản lý theo lô. Còn gặp thì báo kỹ thuật.

## Nguyên liệu hết hàng thì máy có tự dùng mã thay thế không
Từ khoá: mã thay thế, nguyên liệu thay thế, hàng thay thế, item alternative, alternative item, hết whipping, hết bơ, dùng mã khác, thay nguyên liệu, mã gốc hết hàng

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, quản lý sản xuất, kế toán giá thành | Sản xuất (/san-xuat) | [[Hoàn tất]] |

Có, từ 02/10/2026. Bấm Hoàn tất mà mã gốc thiếu ở kho nguyên liệu, máy tự lấy mã thay thế đã khai cho phần còn thiếu, cùng kho.

**Điều kiện để máy tự thay**
| Điều kiện | Kiểm ở đâu |
|---|---|
| Cặp thay thế đã khai | Desk: Mặt hàng thay thế |
| Mã gốc bật ô Cho phép mặt hàng thay thế | Desk: hồ sơ Món |
| Hai mã cùng đơn vị tính kho | Ví dụ ml thay ml |
| Mã thay còn tồn ở CÙNG kho nguyên liệu của lệnh | Màn Tồn kho |

Máy dùng hết mã gốc trước, thiếu bao nhiêu lấy mã thay bấy nhiêu. Dòng thay ghi "Dùng thay ... đang thiếu tại kho (mã thay thế đã khai)".

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Thiếu, kèm "Mã thay thế đã khai đang còn ..." | Gốc cộng thay vẫn không đủ ở kho này; chuyển hàng về rồi bấm lại |

**Lưu ý**
- Chỉ áp cho sản xuất. Nhận hàng điều chuyển không bao giờ tự đổi mã.
- Giá vốn thành phẩm đổi theo giá mã thay. Cặp nào được thay cho nhau do bếp trưởng và kế toán giá thành quyết.

## Khai mã thay thế cho nguyên liệu
Từ khoá: khai mã thay thế, khai nguyên liệu thay thế, mặt hàng thay thế, item alternative, cặp thay thế, hai chiều, two way, cho phép mặt hàng thay thế, allow alternative item

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán giá thành, quản lý sản xuất, quản lý danh mục | Desk: Mặt hàng thay thế | [[desk:Thêm Mặt hàng thay thế]] |

**Các bước**
1. Trên Desk mở hồ sơ Món của mã GỐC, tick ô Cho phép mặt hàng thay thế, bấm [[desk:Lưu]].
2. Mở danh sách Mặt hàng thay thế, bấm [[desk:Thêm Mặt hàng thay thế]].
3. Ô Mã món chọn mã gốc, ô Mã MH thay thế chọn mã thay.
4. Tick Hai chiều nếu hai mã thay được cho nhau.
5. Bấm [[desk:Lưu]].

**Cột cảnh báo trên danh sách**
| Máy ghi | Nghĩa |
|---|---|
| Không thay được | Khác đơn vị tính, mã thay đã ngừng, hoặc mã gốc chưa bật cho phép. Máy KHÔNG dùng cặp này |
| Cần xem | Mã thay hết ở mọi kho, chưa có giá vốn, giá vốn chênh trên 10 phần trăm, hoặc mã gốc chưa nằm trong công thức nào |
| Dùng được | Ổn |

**Lưu ý**
- Cảnh báo tính lại lúc lưu cặp và mỗi đêm.
- Thay bằng một mã chưa có giá vốn sẽ kéo giá vốn thành phẩm xuống mà không ai thấy.

## Sửa số lượng hoặc huỷ lệnh sản xuất
Từ khoá: sửa lệnh, sửa số lượng lệnh, huỷ lệnh sản xuất, xoá lệnh, tạo nhầm lệnh, lệnh trùng, đóng lệnh, dừng lệnh

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Quản lý sản xuất, giám đốc | Sản xuất (/san-xuat), chi tiết lệnh | [[Huỷ lệnh này]] |

**Các bước**
1. Mở lệnh trên danh sách.
2. Lệnh còn nháp: bấm [[Sửa số lượng]], gõ số mới.
3. Bỏ lệnh: bấm [[Huỷ lệnh này]], rồi [[Huỷ lệnh]]. Số của món trả lại cho kế hoạch, ra lệnh mới được ngay.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Lệnh ... đã ghi sổ nên không sửa số được | Huỷ lệnh rồi ra lệnh mới với số đúng |
| Lệnh ... đã làm ra ... rồi nên không huỷ được | Báo quản lý sản xuất để dừng lệnh |
| Lệnh ... đã chuyển nguyên liệu vào sản xuất nên không huỷ được | Trả nguyên liệu về kho trước |
| Số lượng phải lớn hơn 0 | Gõ lại số |

**Lưu ý**
- Phần đã hoàn tất là bút toán đã ghi sổ, không sửa trên app; cần xử lý thì liên hệ kế toán trưởng.

## Làm món chưa có công thức
Từ khoá: món chưa có công thức, chưa có BOM, khai nguyên liệu đã dùng, sản xuất không định mức, làm thử, ghi nhận nguyên liệu, lưu thành công thức

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, bếp phó | Sản xuất (/san-xuat) | [[Món chưa có công thức]] |

Món chưa có công thức thì không tạo lệnh được. Bếp khai đã dùng những gì và làm được bao nhiêu.

**Các bước**
1. Bấm [[Món chưa có công thức]], chọn món (hoặc [[Khai nguyên liệu đã dùng]] trên thẻ ở màn Tạo lệnh).
2. Kiểm ô Lấy nguyên liệu từ kho.
3. Gõ Số lượng làm được.
4. Bấm [[+ Thêm nguyên liệu]], chọn nguyên liệu, gõ Số lượng đã dùng, chọn đơn vị.
5. Giữ dấu ✓ ở Lần sau khỏi khai lại nếu muốn lưu thành công thức.
6. Bấm [[Xong - trừ kho nguyên liệu]], rồi [[Xác nhận trừ kho]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Chưa nhập số lượng làm được | Gõ số |
| Chưa khai nguyên liệu nào / Có nguyên liệu chưa nhập số lượng | Thêm hoặc điền số |
| Không thể dùng chính món đang làm làm nguyên liệu | Bỏ dòng đó |

**Lưu ý**
- Công thức lưu từ đây là bản NHÁP; bếp trưởng rà lại ở màn Công thức rồi bấm Ghi sổ thì lần sau mới tạo lệnh theo nó được.

## In tem cho mẻ bánh
Từ khoá: in tem, tem HACCP, tem nhãn, nhãn bánh, NSX, HSD, hạn dùng, mẻ, batch, in lại tem, máy in tem, QZ Tray, Brother, chưa bật theo dõi lô

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp | Sản xuất (/san-xuat), chi tiết lệnh | [[In tem]] |

Tem ghi tên món, khối lượng tịnh, điều kiện bảo quản, chất gây dị ứng, NSX, HSD, mã vạch món. Từ 03/10/2026 tem không cần lô: dòng lô cũ đổi thành "Ngày: ......" để bếp điền tay. Dị ứng dài thì tem bỏ dòng này; dài nữa thì ra thêm tem phụ, dán cạnh tem chính.

**Các bước**
1. Mở lệnh, bấm [[In tem]] hoặc [[In lại tem]]. Bấm [[Hoàn tất]] xong máy cũng tự mở màn In tem HACCP.
2. Chỉnh Số tem cần in.
3. Bấm [[In thử 1 tem]] hoặc [[In N tem]].
4. Dán tem, điền tay ngày vào dòng Ngày.

**In cả nhóm**: trên thẻ gộp bấm [[In tem cả N lệnh]], mỗi lệnh một xấp tem theo số đã làm.

**Lưu ý**
- Lệnh đã [[Hoàn tất]]: NSX là giờ lệnh được ghi xong (dù in lại lúc nào), HSD tính từ NSX. In trước khi Hoàn tất thì NSX là giờ bấm in; dán sau thì sửa tay cho đúng.
- Đừng tự bật lại Có quản lý lô trên Desk: tắt lô là quyết định của giám đốc 30/09/2026.
- Tem này cho mẻ của bếp. Tem dán hộp bánh do Sales, quầy in lúc nhận bánh, ở màn Nhận bánh.
- Bảo quản trên tem có hình kèm chữ: tủ đông, tủ mát 2 - 4°C, nhiệt độ phòng.
- Hạn dùng trên tem lấy từ số giờ hạn dùng hoặc Thời gian Sử dụng theo Ngày trên hồ sơ món.
- In cả nhóm cần máy in tem đã nối QZ Tray; chưa nối thì máy báo "chỉ in được từng lệnh một".

## Xem và tìm công thức
Từ khoá: công thức, BOM, định mức, định lượng, recipe, danh mục công thức, tra công thức, xem nguyên liệu của bánh, phiên bản công thức, bản cũ

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, bếp phó, quầy bar, quản lý sản xuất, kế toán giá thành | Công thức (/cong-thuc) | [[Pastry]] |

**Các bước**
1. Mở màn Công thức (tiêu đề Danh mục công thức).
2. Chọn khu: [[Pastry]], [[Baker]], [[Quầy Bar]], [[Chưa phân]].
3. Gõ ô Tìm theo tên hoặc mã món. Khi tìm, máy bỏ lọc khu và tìm cả tiệm.
4. Lọc thêm theo trạng thái (Đang dùng, Nháp, Bản cũ, Đã huỷ), tình trạng hướng dẫn, chặng.
5. Bấm vào công thức để xem mẻ ra bao nhiêu, nguyên liệu và số lượng cho một mẻ.
6. Phần Chuỗi phiên bản cho bấm sang bản trước hoặc bản sau.

**Lưu ý**
- Đang dùng là bản lệnh sản xuất nổ theo. Bản cũ vẫn tra được nhưng không dùng nữa.
- Nút hình quyển sách trên thẻ: cam là chưa soạn hướng dẫn, đỏ [[Soát lại HD]] là công thức đã đổi sau khi soạn.

## Tạo công thức mới
Từ khoá: tạo công thức, lập công thức, thêm BOM, định mức mới, recipe mới, công thức cho món mới, lưu nháp công thức, ghi sổ công thức

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp phó, quầy bar soạn; bếp trưởng, giám đốc ghi sổ | Công thức (/cong-thuc) | [[Lưu và ghi sổ]] |

**Các bước**
1. Bấm nút tròn dấu cộng, chọn món cần lập công thức.
2. Gõ Một mẻ ra được.
3. Bấm [[+ Thêm nguyên liệu]], chọn từng nguyên liệu, gõ Số lượng cho một mẻ.
4. Bấm [[Lưu nháp]], hoặc [[Lưu và ghi sổ]] nếu có quyền.
5. Không ghi sổ được: lưu nháp rồi nhờ bếp trưởng mở bản nháp, bấm [[Ghi sổ]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Công thức phải có ít nhất một dòng nguyên liệu | Thêm nguyên liệu |
| Có nguyên liệu chưa nhập số lượng / Chưa nhập mẻ ra được bao nhiêu | Điền số |
| Nguyên liệu này đã có trong công thức | Sửa số ở dòng cũ |
| Món này đang có bản nháp ... chờ duyệt, sửa tiếp bản đó | Mở bản nháp đó |
| Màn này chỉ bếp và quầy bar soạn công thức được | Nhờ người có quyền |
| Chỉ bếp trưởng (Manufacturing Manager) hoặc giám đốc mới ghi sổ công thức | Lưu nháp, nhờ bếp trưởng |

**Lưu ý**
- Ghi sổ xong, lệnh sản xuất và giá vốn tính theo bản này.

## Công thức hộp bánh theo mùa
Từ khoá: công thức hộp bánh, bánh trong hộp, bánh con, hộp Tết, hộp Trung thu, giá vốn hộp

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp phó soạn; bếp trưởng, giám đốc ghi sổ | Công thức (/cong-thuc) | [[+ Thêm bánh trong hộp]] |

**Các bước**
1. Khai trước ở màn Kiểm bánh theo mùa, mục Định mức: trong hộp có bánh nào, mỗi loại mấy cái.
2. Lập công thức hộp, bấm [[+ Thêm bánh trong hộp]]. Máy điền sẵn các bánh và số lượng cho cả mẻ.
3. Bấm [[+ Thêm nguyên liệu]] để thêm hộp, túi.
4. Làm bánh con và nhập kho trước, rồi mới hoàn tất lệnh đóng hộp. Máy trừ bánh con ở kho nhập hộp, không trừ lại bột, đường.

**Lưu ý**
- Không thấy nút: hộp chưa khai Định mức, hoặc công thức đã đủ bánh.
- Máy báo "khai ở mục Định mức": bánh đó chưa thuộc hộp này, khai rồi thêm lại.
- Giá vốn hộp gồm cả giá vốn bánh bên trong, nên bánh con cũng phải có công thức.

## Điều chỉnh công thức đang dùng
Từ khoá: sửa công thức, điều chỉnh công thức, đổi định mức, đổi định lượng, phiên bản mới, cập nhật BOM, sửa BOM, bỏ bản nháp

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp phó, quầy bar soạn; bếp trưởng, giám đốc ghi sổ | Công thức (/cong-thuc) | [[Điều chỉnh (ra phiên bản mới)]] |

Công thức đã ghi sổ không sửa thẳng được. Ghi sổ bản mới xong, bản cũ tự thành Bản cũ, vẫn tra được. Các bánh dùng công thức này tự chuyển sang bản mới, giá vốn cập nhật sau ít phút.

**Các bước**
1. Mở công thức đang dùng, bấm [[Điều chỉnh (ra phiên bản mới)]].
2. Máy chép ra bản nháp và mở màn sửa. Nguyên liệu đã ngừng dùng được đổi sang món thay đã khai; dòng nào còn ghi "Đã ngừng dùng" thì xoá rồi thêm món thay.
3. Sửa số lượng, bấm dấu × để bỏ dòng, [[+ Thêm nguyên liệu]] để thêm.
4. Bấm [[Lưu nháp]] hoặc [[Lưu và ghi sổ]].
5. Sửa tiếp bản nháp: mở nó, bấm [[Sửa nháp]]. Tạo nhầm: bấm [[Bỏ bản nháp này]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Món này đang có sẵn bản nháp ..., sửa tiếp bản đó | Mỗi món một bản nháp một lúc |
| Bản ... đã ghi sổ, muốn đổi thì bấm Điều chỉnh để ra bản mới | Dùng [[Điều chỉnh (ra phiên bản mới)]] |
| Bản ... đã ghi sổ, không bỏ được | Không bỏ bản đã ghi sổ |

**Lưu ý**
- Đổi công thức thì soát lại hướng dẫn chế biến (nút chuyển sang [[Soát lại HD]]).

## Chụp trang sổ công thức thành phiếu
Từ khoá: chụp sổ công thức, chụp ảnh công thức, sổ tay bếp, công thức viết tay, máy đọc ảnh sổ, dòng vàng, chọn đúng nguyên liệu

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, Lab, quầy bar | Sản xuất, ô [[Đề xuất công thức]] | [[Chụp trang sổ công thức]], [[Gửi Kế toán]] |

Bếp vẫn viết công thức vào sổ như cũ. Chụp trang sổ, máy đọc thành phiếu nháp; Bếp chỉ chọn những dòng máy chưa chắc rồi gửi Kế toán.

**Các bước**
1. Mở Sản xuất, bấm ô [[Đề xuất công thức]], bấm [[Chụp trang sổ công thức]] (nút có ở danh sách và trong phiếu mới còn trống).
2. Chụp hoặc chọn 1 đến 5 trang sổ (đủ sáng, thẳng trang, thấy rõ số).
3. Chờ máy đọc, thường dưới một phút. Sổ ghi kg, lít thì máy đổi theo đơn vị của mã. Sổ không ghi mẻ ra thì cân rồi gõ ô Một mẻ ra được.
4. Dòng nền vàng: bấm đúng nguyên liệu, hoặc [[🔍 Tìm mã khác]]. Dòng vàng ghi "nhập lại số" (máy không đọc được số, hoặc đơn vị như ml, muỗng không đổi được): gõ lại số.
5. Gõ Tên bánh, xem lại số. Size và gram từng size ghi nếu biết, không bắt buộc.
6. Bấm [[Gửi Kế toán]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| ... sổ ghi "...", chọn đúng nguyên liệu | Bấm một chip trong ô vàng hoặc Tìm mã khác |
| ... cần nhập lại số | Gõ số vào ô số của dòng đó |
| Máy đang đọc ảnh sổ của phiếu này | Chờ đọc xong rồi sửa |
| Máy chưa đọc được trang sổ | Bấm [[Đọc lại ảnh này]], hoặc chụp lại rõ hơn |
| Đã dùng đủ ... lượt đọc sổ trong tháng | Báo quản trị hệ thống |

**Lưu ý**
- Ảnh sổ đi kèm phiếu, Kế toán xem được để đối chiếu.

## Máy gợi ý nguyên liệu cho dòng sổ
Từ khoá: gợi ý nguyên liệu, công cụ dụng cụ, đứt hàng, chọn đúng nguyên liệu, chip vàng

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, Lab, Kế toán | Sản xuất, ô [[Đề xuất công thức]] | Chip gợi ý trong ô vàng, [[🔍 Tìm mã khác]] |

- Máy chỉ gợi ý nguyên liệu và bán thành phẩm, không bao giờ công cụ dụng cụ (cây đánh trứng, túi đá gel). Bao bì (hộp, đế) chỉ chọn được ở thành phần của bánh thành phẩm, không có trong công thức con (nhân, kem, cốt).
- Nguyên liệu không có hoá đơn hay phiếu nhập mua trong 180 ngày (hãng cũ đứt hàng) không lên chip gợi ý; vẫn tìm được ở [[🔍 Tìm mã khác]]. Bán thành phẩm luôn được gợi ý.
- Chữ viết tắt (Whip, Gel) máy hiểu theo danh sách Ký hiệu viết tắt của Bếp, xem mục dưới.

## Ký hiệu viết tắt của Bếp
Từ khoá: ký hiệu viết tắt, chữ tắt, Whip, Gel, gel mass, White C, Mas, máy nhớ, thêm ký hiệu, tắt ký hiệu

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, Lab, Kế toán | Sản xuất, ô [[Đề xuất công thức]], nút [[Ký hiệu viết tắt của Bếp]] | Nút tròn dấu cộng, bấm một dòng để Tắt |

Danh sách chữ Bếp viết tắt trên sổ và nguyên liệu nó chỉ. Máy đọc sổ dùng danh sách này.

**Có sẵn**: Whip là whipping cream, Gel là gel mass (gelatin 1 : 5 nước), White C là white chocolate, Dark-C, Milk-C, Mas là mascarpone.

**Các bước thêm**
1. Bấm nút tròn dấu cộng, gõ chữ Bếp viết (ví dụ Nors).
2. Chọn [[Chọn mã nguyên liệu]] (máy điền luôn mã đó) hoặc [[Gõ tên đầy đủ để máy tìm]].

**Máy tự nhớ**: Bếp chọn mã cho một dòng sổ rồi gửi phiếu thì máy ghi vào đây (chip Máy nhớ). Cùng một mã ở 2 phiếu thì lần sau máy tự điền; dòng ghi Gợi ý đầu là mới 1 phiếu.

**Ghi sai**: bấm dòng đó, chọn [[Tắt ký hiệu này]]. Không xoá, bật lại được ở chip Đã tắt.

## Đề xuất công thức bánh mới
Từ khoá: phiếu đề xuất công thức, bánh mới, recipe mới, gửi kế toán, gửi Khải, nhiều size, giá vốn dự kiến, mã gần giống

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp phó, Lab, quầy bar | Sản xuất, ô [[Đề xuất công thức]] (hoặc Công thức, nút [[Phiếu đề xuất công thức]]) | [[Gửi Kế toán]] |

Bếp ghi công thức bánh mới; Kế toán xếp cấp, lên mã và công thức.

**Các bước**
1. Mở Sản xuất, bấm ô [[Đề xuất công thức]], bấm nút tròn dấu cộng. Có sổ viết tay thì dùng [[Chụp trang sổ công thức]].
2. Gõ Tên bánh. Biết size thì bấm chip size (12cm, 16cm, 18cm, 20cm, Slice, [[+ Size khác]]).
3. Bấm [[+ Mã có sẵn]] hoặc [[+ Thành phần mới]] (thứ chưa có mã).
4. Gõ tên thành phần mới: máy báo mã gần giống thì bấm mã đó, hoặc [[Không phải, vẫn tạo mới]].
5. Có size thì chỉ gõ gram một size: size tròn còn lại máy tính theo diện tích khuôn lúc lưu.
6. Thành phần mới: thêm nguyên liệu (số cân lúc lấy ra). Ô Một mẻ ra được bắt buộc: cân phần dùng được sau cắt rìa, bỏ phần.
7. Bấm [[Lưu nháp]] để xem Giá vốn dự kiến, rồi [[Gửi Kế toán]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| ... là thành phần mới: ghi công thức con | Thêm nguyên liệu của nó |
| ... cân phần dùng được ... | Cân, gõ ô Một mẻ ra được |
| ... đang dùng lẫn nhau thành vòng | Hai thành phần mới không lấy lẫn nhau |

**Lưu ý**
- Chữ đỏ Thiếu giá: nguyên liệu chưa có giá, vẫn gửi được.
- Kế toán hỏi lại thì phiếu về Trả lại bếp (Việc cần làm).
- Lấy 100 g cốt, cắt rìa còn 78 g: nguyên liệu ghi 100, mẻ ra 78.

## Kế toán lên mã và ghi sổ phiếu đề xuất
Từ khoá: duyệt phiếu đề xuất công thức, tạo mã và công thức, ghi sổ tất cả, hỏi lại bếp, mã thành phẩm từng size, BTPB, NBTP

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán giá thành, bếp trưởng, giám đốc | Việc cần làm, hoặc Công thức, [[Phiếu đề xuất công thức]] | [[Tạo mã và công thức]], [[Ghi sổ tất cả]] |

**Các bước**
1. Mở phiếu Chờ Kế toán từ Việc cần làm (dòng 📝 Đề xuất công thức). Phiếu chụp từ sổ có ảnh sổ ở đầu, chạm để xem to.
2. Thêm size và gram nếu bếp chưa ghi. Máy chọn sẵn chip Vào đâu; dòng nền vàng thì bấm chọn lại.
3. Từng size bấm [[Chọn mã]], chọn mã thành phẩm bán ra của size đó.
4. Bấm [[Tạo mã và công thức]]: máy tạo mã thành phần, mã cấp 1, cấp 2 (đầu BTPB) và công thức nháp. Mã cấp đã chọn hay cùng tên thì dùng lại.
5. Bấm từng công thức ở mục Đã tạo để xem lại.
6. Bấm [[Ghi sổ tất cả]]: máy ghi sổ từ thành phần lên thành phẩm.
7. Cần bếp sửa: bấm [[Hỏi lại bếp]], gõ câu hỏi.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Size ...: chọn mã thành phẩm (mã bán ra) cho size này | Bấm [[Chọn mã]] cho size đó |
| ... chọn thành phần này vào ruột (cấp 1), khuôn (cấp 2) hay thành phẩm | Bấm chip Vào đâu |
| Size ... chưa có thành phần nào có gram / Chọn ít nhất một size | Thêm size, gõ gram |
| Mã ... đang có bản nháp công thức ... | Bỏ hoặc ghi sổ bản đó ở Danh mục công thức rồi bấm lại |
| Chưa có nhóm hàng ... / chưa khai tiền tố mã | Khai trên Desk rồi bấm lại |

**Lưu ý**
- Giá vốn từng size và % giá bán hiện khi đã chọn mã thành phẩm có giá bán.

## Ghi công thức cho mã bán thành phẩm đã có mã
Từ khoá: mã BTP Kế toán tạo trước, chưa có công thức, không chọn được mã, mã gần giống mất công thức, tạo mã trùng, BTPB

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, Lab | Sản xuất, ô [[Đề xuất công thức]], phiếu bánh mới | Chip mã gần giống, [[+ Mã có sẵn]] |

Kế toán đã tạo mã bán thành phẩm (ví dụ BTP Banana cremeux) nhưng chưa có công thức: Bếp ghi công thức cho đúng mã đó, máy không tạo mã mới.

**Các bước**
1. Bấm [[+ Thành phần mới]], ghi nguyên liệu, gõ tên. Máy báo mã gần giống thì bấm đúng mã Kế toán đã tạo: công thức con vẫn giữ.
2. Hoặc bấm [[+ Mã có sẵn]], chọn mã đó: phiếu mở sẵn phần công thức con để ghi.
3. Dòng ghi "mã có sẵn, chưa có công thức". Gửi Kế toán như thường.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| ... là mã có sẵn chưa có công thức: ghi công thức con | Thêm nguyên liệu, hoặc bấm [[Mã này đã có cách làm, không ghi công thức ở đây]] |
| ... đã có công thức hoặc không phải bán thành phẩm tính bằng gram | Bấm [[Mã này đã có cách làm, không ghi công thức ở đây]]; sửa công thức đang dùng thì lập Đề xuất điều chỉnh |
| Mã ... có hai dòng ghi công thức con | Xoá một dòng |
| ... vừa có công thức (phiếu khác vừa tạo) | Mở lại phiếu, bỏ công thức con ở dòng đó |

**Lưu ý**
- Mã đã có công thức thì bấm vào như cũ: dùng nguyên, không ghi công thức con.

## Kế toán chọn mã cấp 1, cấp 2 có sẵn và chỉnh gram từng size
Từ khoá: chọn mã cấp, mã cấp 2 có sẵn, BTP CAP2, máy tạo mã cấp trùng, hai mã cùng tên, gram từng size, máy tính, diện tích khuôn

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán giá thành, bếp trưởng, giám đốc | Phiếu đề xuất công thức Chờ Kế toán, phần Kế toán lên mã | [[Chọn mã có sẵn]], [[Đổi mã]], [[Bỏ chọn]] |

Dưới mỗi size có dòng Ruột (cấp 1), Khuôn (cấp 2) báo trước mã máy sẽ dùng: mã Kế toán chọn, mã có sẵn cùng tên, hay Máy sẽ tạo mã mới.

**Các bước**
1. Đã tạo mã cấp trước: bấm [[Chọn mã có sẵn]] (hoặc [[Đổi mã]]) ở dòng cấp đó, chọn mã.
2. Muốn máy tìm lại theo tên: bấm [[Bỏ chọn]].
3. Ô gram có chữ "máy tính theo khuôn" là máy suy từ size Bếp ghi. Sửa ô nào lệch thì ô đó giữ số đã sửa.
4. Bấm [[Tạo mã và công thức]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Size ...: đã có N mã cấp 2 cùng tên | Bấm [[Chọn mã có sẵn]] ở dòng cấp đó, chọn một mã |
| Size ... cấp 2: mã ... đã dùng cho ... | Mỗi size, mỗi cấp một mã riêng; mã máy tìm theo tên cũng tính, bấm Chọn mã có sẵn chọn mã khác |
| ... không phải mã bán thành phẩm bánh đang dùng | Chọn mã nhóm Bán thành phẩm Bánh |

**Lưu ý**
- Mã đã chọn có công thức thì màn ghi "Ghi sổ tất cả sẽ thay bản cũ": bản cũ lui về làm bản lưu.

## Máy gợi ý cấp cho thành phần
Từ khoá: gợi ý cấp, xếp cấp, cấp 1, cấp 2, ruột bánh, khuôn bánh, thành phẩm, Vào đâu, dòng vàng, máy chọn sẵn, chưa chắc cấp

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán giá thành, bếp trưởng, giám đốc | Phiếu đề xuất công thức đang Chờ Kế toán | Chip Vào đâu |

Bếp không cần biết cấp. Mở phiếu Chờ Kế toán là máy đã chọn sẵn Vào đâu cho từng thành phần.

**Máy dựa vào đâu**
| Máy ghi dưới chip | Nghĩa |
|---|---|
| ✓ Máy chọn sẵn. Mã này nằm ở ... trong N/M công thức đang dùng | Chắc: ít nhất 2 công thức, 80% cùng cấp |
| ⚠️ Máy đoán, chưa chắc ... mã tên gần giống ... | Thành phần mới, lấy theo mã có tên gần giống |
| ⚠️ Máy đoán, chưa chắc ... Đoán theo tên | Chưa có công thức cũ, đoán theo chữ như mousse, glaze, confit |
| ⚠️ Máy chưa đoán được, chọn tay | Không có gì để dựa |

**Các bước**
1. Đọc dòng tóm tắt đầu mục Thành phần: máy đã xếp sẵn bao nhiêu, còn bao nhiêu dòng vàng.
2. Dòng nền vàng: bấm đúng chip, kể cả chip đang sáng nếu máy đoán đúng.
3. Dòng không vàng: liếc qua, sai thì bấm chip khác.
4. Bấm [[Tạo mã và công thức]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Còn N thành phần chưa chắc cấp | Bấm chip ở các dòng vàng |
| ...: máy đoán vào ... nhưng chưa chắc, bấm chọn lại ở ô Vào đâu | Bấm một chip ở dòng đó |

**Lưu ý**
- Máy không đổi cấp người đã chọn.
- Máy chỉ chọn trên màn, bấm Lưu nháp hoặc Tạo mã mới lưu vào phiếu.

## Nhập phiếu đề xuất công thức từ Excel
Từ khoá: nhập công thức từ Excel, tệp mẫu công thức, tính thử công thức, import công thức, đề xuất công thức Excel

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, Lab, quản lý sản xuất | Đề xuất công thức, phiếu bánh mới | [[Nhập từ Excel]] |

Tính thử công thức trên Excel rồi nạp cả tệp vào phiếu, không gõ lại từng dòng. Tiện khi làm trên máy tính.

**Các bước**
1. Mở phiếu Đề xuất công thức mới, bấm [[Tải tệp mẫu]].
2. Sheet Thành phần: mỗi thành phần một dòng, cột Vào đâu ghi Cấp 1, Cấp 2 hoặc Thành phẩm, mỗi cột Size là số gram của size đó. Thêm size thì thêm cột.
3. Sheet Công thức con: chỉ ghi cho thành phần chưa có mã. Mỗi nguyên liệu một dòng, kèm Một mẻ ra bao nhiêu gram.
4. Bấm [[Nhập từ Excel]], chọn tệp. Phiếu hiện đủ thành phần và giá vốn dự kiến.
5. Xem lại, gõ Tên bánh rồi bấm [[Lưu nháp]] hoặc [[Gửi Kế toán]] như thường.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Không thấy ... trong danh mục | Ghi đúng mã hàng. Thành phần mới thì ghi công thức của nó ở sheet Công thức con |
| Tên ... trùng nhiều mã | Ghi mã thay cho tên |
| Cột Vào đâu ghi Cấp 1, Cấp 2 hoặc Thành phẩm | Điền một trong ba chữ đó |

**Lưu ý**
- Nhập tệp chưa lưu gì: phiếu chỉ được lưu khi bấm Lưu nháp.
- Phiếu đang có thành phần thì hệ thống hỏi trước khi thay bằng tệp.
- Sheet Ví dụ trong tệp mẫu chỉ để xem, hệ thống không đọc.
- Kế toán bấm Tạo mã và công thức xong thì bánh mùa được tính ngay ở màn Kế hoạch mua hàng (chip Công thức còn nháp cho tới khi ghi sổ).

## Đề xuất điều chỉnh công thức đang dùng
Từ khoá: đề xuất điều chỉnh, sửa công thức qua phiếu, bảng trước và sau, lý do sửa, duyệt và ghi sổ, giá vốn chênh

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp phó, Lab đề xuất; Kế toán duyệt | Công thức (/cong-thuc) | [[Đề xuất điều chỉnh]], [[Duyệt và ghi sổ]] |

Bếp muốn đổi định lượng công thức đang dùng thì gửi phiếu, Kế toán duyệt mới ra phiên bản mới. Lịch sử ghi người đề xuất, người duyệt, lý do.

**Các bước**
1. Mở công thức đang dùng, bấm [[Đề xuất điều chỉnh]].
2. Sửa số lượng, bấm dấu × để bỏ dòng, [[+ Mã có sẵn]] để thêm. Ô Một mẻ ra được ghi sai (chưa trừ rìa cắt, phần bỏ) thì cân lại phần dùng được rồi sửa.
3. Gõ Lý do sửa, bấm [[Lưu nháp]]: máy hiện bảng Trước, Sau, mẻ ra đổi và giá vốn chênh.
4. Bấm [[Gửi Kế toán]].
5. Kế toán mở phiếu, bấm [[Duyệt và ghi sổ]] hoặc [[Hỏi lại bếp]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Phiếu không đổi dòng nào so với công thức đang dùng | Sửa ít nhất một dòng hoặc Một mẻ ra được |
| Chưa ghi Một mẻ ra được | Cân phần dùng được rồi gõ vào |
| Công thức ... không còn là bản đang dùng | Có người đã ra bản mới; mở bản mới, đề xuất lại |
| Dòng ...: chọn mã có sẵn | Thành phần chưa có mã thì lập phiếu đề xuất bánh mới |

**Lưu ý**
- Màn công thức hiện Giá vốn một cái và % giá bán; chữ đỏ Thiếu giá là nguyên liệu chưa có giá.

## Xuất công thức (BOM) ra Excel
Từ khoá: xuất BOM, xuất excel công thức, tải BOM, export BOM, định mức ra excel, file BOM, hướng dẫn tôi xuất file BOM ra excel

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp trưởng, quản lý công thức, giám đốc | Danh mục công thức (/cong-thuc) | [[Xuất Excel]] |

Tệp tải về có một dòng cho từng nguyên liệu và giữ đúng bộ lọc đang xem.

**Các bước**
1. Mở Danh mục công thức, chọn khu, trạng thái, chặng và gõ ô tìm nếu cần.
2. Bấm [[Xuất Excel]] ở đáy màn để tải toàn bộ kết quả đang lọc.
3. Muốn xuất một công thức, mở chi tiết công thức rồi bấm [[Xuất Excel]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Chỉ bếp trưởng, quản lý công thức hoặc giám đốc được xuất Excel công thức | Nhờ người có quyền xuất tệp |

**Lưu ý**
- Mặc định màn chỉ xuất các bản Đang dùng. Chọn trạng thái khác trước khi xuất nếu cần bản nháp hoặc bản cũ.

## Xem ai đã sửa công thức
Từ khoá: lịch sử BOM, ai sửa BOM, nhật ký công thức, truy vết, sửa công thức lúc nào

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, quầy bar, quản lý công thức | Danh mục công thức (/cong-thuc) | [[Nhật ký sửa]] |

Nhật ký cho biết người sửa, lúc sửa và nội dung đã đổi, gồm cả các bản trước.

**Các bước**
1. Mở một công thức và kéo tới mục Lịch sử chỉnh sửa để xem riêng món đó.
2. Hoặc bấm [[Nhật ký sửa]] ở Danh mục công thức để xem toàn bộ.
3. Chọn người sửa, món và khoảng 7, 30 hoặc 90 ngày.
4. Bấm một dòng nhật ký để mở đúng công thức.

**Lưu ý**
- Nhật ký mới nhất nằm trên cùng. Các dòng máy tự dựng lại để tính giá vốn không hiện ra.

## Đầu mã món NVLT, BTPB, BTPN, BAWC nghĩa là gì
Từ khoá: đầu mã, tiền tố mã, mã hàng, mã món, NVLT, BTPB, BTPN, NBTP, BAWC, BAWS, BANU, BAEN, BACF, BASS, BPKG, CCDC, VVPP, nguyên liệu, bán thành phẩm, thành phẩm, prefix

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Mọi bộ phận | Mọi màn có mã món | |

Bốn chữ đầu của mã cho biết loại món. Mã chuẩn là đầu mã kèm 5 chữ số, ví dụ BAWC00098.

| Đầu mã | Loại | Chặng máy hiểu |
|---|---|---|
| NVLT | Nguyên vật liệu thô | Nguyên liệu |
| BPKG, CCDC, VVPP | Bao bì, công cụ dụng cụ, văn phòng phẩm | Nguyên liệu |
| BTPB | Bán thành phẩm bánh | Bán thành phẩm |
| BTPN | Bán thành phẩm nước (quầy bar) | Bán thành phẩm |
| NBTP | Bán thành phẩm bánh ổ, mã cấp 1, cấp 2 cũ (mã mới từ 19/12/2026 dùng BTPB) | Bán thành phẩm |
| BAWC | Bánh ổ (sinh nhật) | Thành phẩm |
| BAWS | Bánh sỉ | Thành phẩm |
| BAEN, BACF | Bánh lạnh, bánh khô (bánh lẻ) | Thành phẩm |
| BANU | Bánh nướng | Thành phẩm |
| BASS | Hộp bánh theo mùa | Thành phẩm |

**Lưu ý**
- Chặng cụ thể của bán thành phẩm xem mục "Chặng bán thành phẩm là gì".
- Thêm đầu mã mới: Việc này do giám đốc quyết.

## Đặt tên bán thành phẩm và kho mặc định
Từ khoá: tên bán thành phẩm, tên BTP, đặt tên, đổi tên, dấu phẩy, tiếng Anh tiếng Việt, kho mặc định, Kho tổng 307, bếp phụ trách, chặn tên

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, bếp trưởng | Mã hàng (Item) trên Desk, phiếu Đề xuất công thức | [[Lưu]] |

Từ 23/12/2026 mọi mã bán thành phẩm (BTPB, BTPN, NBTP) giữ nguyên mã, đặt tên theo một khuôn: "Tên tiếng Anh/Pháp, tên tiếng Việt (ghi chú)". Ví dụ "Vanilla Chantilly, kem tươi vani".

**Các bước**
1. Gõ tên tiếng Anh hoặc tiếng Pháp trước, rồi một dấu phẩy, rồi tên tiếng Việt viết thường.
2. Phần thêm (hãng, biến thể) để trong ngoặc ở cuối, ví dụ "(Cát Chu)".
3. Chọn ô Bếp phụ trách. Bấm [[Lưu]].
4. Máy tự bỏ mã, ngày, chữ BAKER, PASTRY, NEW và chữ BTP ở đầu tên, sửa vài lỗi chính tả quen (Pitaschio, Creamux...).
5. Tên còn mã hàng hoặc có hơn một dấu phẩy ngoài ngoặc thì máy chặn và chỉ cách sửa.

**Lưu ý**
- Mã lắp ráp theo size giữ kiểu "BTP CAP2 Tên bánh Size 14".
- Kho mặc định đang trống hoặc là Kho tổng 307 thì máy đặt về kho nguyên liệu của bếp phụ trách (Pastry, Baker) hoặc Kho Lab. Kho tổng 307 chỉ chứa hàng mua về, không chứa bán thành phẩm.
- Mã cũ lưu vì việc khác (sửa giá, ô khác) không bị chặn vì tên cũ; chỉ khi sửa tên mới kiểm khuôn.
- Tên trên phiếu, hoá đơn cũ giữ nguyên tên lúc lập.

## Bếp phụ trách Quầy D1 và kho mặc định của thành phẩm
Từ khoá: Quầy D1, bếp phụ trách, pha tại quầy, đồ uống, kho mặc định thành phẩm, Kho tổng 307, kho thành phẩm, Kho Sales Online, Kho D1, mã BTP đã tắt

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Kế toán, bếp trưởng, quản lý quầy D1 | Mã hàng (Item) trên Desk, ô Bếp phụ trách và bảng Mặc định của món | [[Lưu]] |

Từ 24/12/2026 ô Bếp phụ trách có thêm lựa chọn "Quầy D1" cho bán thành phẩm và đồ uống pha ngay tại quầy D1. Máy đã tự điền một lần cho món có công thức lấy nguyên liệu ở Kho D1.

**Các bước**
1. Món pha tại quầy D1: mở mã hàng trên Desk, ô Bếp phụ trách chọn "Quầy D1", bấm [[Lưu]]. Kho mặc định của bán thành phẩm loại này là Kho D1.
2. Thành phẩm (bánh, bánh mì, món mặn, topping bán kèm): ô kho mặc định chọn kho thành phẩm của bếp làm ra (Pastry - Thành phẩm, Baker - Thành phẩm) hoặc kho điểm bán đang bán món đó (Kho D1, Kho Sales Online). Chưa rõ thì để trống.
3. Chọn Kho tổng 307 cho thành phẩm thì máy chặn và chỉ chọn kho khác.

**Lưu ý**
- Kho tổng 307 là kho hàng mua về. Nến, thiệp, hộp quà (mã BAPK) là hàng mua để bán nên vẫn được để kho 307.
- Máy đã điền một lần bếp, kho của thành phẩm theo lệnh sản xuất từ 01/10/2026 và nơi bán 30 ngày qua, chỉ ở ô còn trống hoặc còn 307. Món không làm, không bán thì để trống kho.
- 18 mã bán thành phẩm cũ không còn công thức nào dùng, không tồn, không phiếu đã được tắt. Cần dùng lại thì mở mã, bỏ tích Đã tắt (Disabled), bấm [[Lưu]].

## Chặng bán thành phẩm là gì
Từ khoá: chặng, chặng bán thành phẩm, BTP thành phần, BTP sơ cấp, BTP sẵn sàng, cấp 1, cấp 2, ruột bánh, bánh khuôn, C1, C2, kho đích, kho nhập thành phẩm, máy sửa kho đích theo chặng

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Quản lý sản xuất, kế toán giá thành, bếp | Desk: hồ sơ Món, ô Chặng bán thành phẩm | |

Mỗi món đứng ở một chặng: Nguyên liệu, BTP sơ cấp, BTP sẵn sàng, Thành phẩm.

| Lựa chọn ô Chặng bán thành phẩm | Ví dụ | Giữ tồn |
|---|---|---|
| BTP thành phần | Lớp bông lan, nhân bơ, kem dâu, làm xong ghép ngay | Không, đa số là mặt hàng ảo |
| BTP sơ cấp (cấp 1) | Ruột bánh, ghép các lớp | Có |
| BTP sẵn sàng (cấp 2) | Khuôn bánh đã bọc mousse, chờ trang trí | Có |

Máy xác định chặng theo thứ tự: ô khai tay trên hồ sơ món, đầu mã, chữ Cấp 1 / Cấp 2 trong tên, cuối cùng suy từ công thức.

**Kho theo chặng**
| Hàng | Kho |
|---|---|
| Nguyên liệu mọi lệnh | Kho Nguyên liệu của bếp |
| Bán thành phẩm làm xong | Kho Nguyên liệu của bếp |
| Thành phẩm làm xong | Kho Thành phẩm của bếp |

**Lưu ý**
- Chọn nhầm kho nhập thì máy tự đổi và báo "Máy sửa kho đích theo chặng".
- Hai kho BTP sơ cấp và BTP sẵn sàng của hai bếp đã tắt từ 28/08/2026, không chuyển hàng qua đó.

## Xem tồn kho theo chặng và chuyển hàng sai kho
Từ khoá: tồn kho theo chặng, tồn bán thành phẩm, hàng đang ở chặng nào, sai kho, hàng nằm sai kho, chuyển về đúng kho, tồn bếp

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, quản lý sản xuất, kế toán giá thành | Tồn kho theo chặng (/ton-kho-theo-chang) | [[Chuyển về ...]] |

Cho biết hàng của bếp đang đứng ở chặng nào (màn Tồn kho thì cho biết một kho có gì).

**Các bước**
1. Chọn bếp: [[Cả hai bếp]], [[Pastry]], [[Baker]].
2. Bấm chip chặng: Nguyên liệu, BTP sơ cấp, BTP sẵn sàng, Thành phẩm, hoặc [[Chưa phân chặng]]. Số trên chip là số mã có tồn.
3. Gõ ô tìm theo tên hoặc mã. Mỗi dòng ghi tổng tồn và tồn từng kho.
4. Bấm [[Sai kho]] để lọc hàng nằm ở kho khác chặng của nó.
5. Quản lý sản xuất bấm [[Chuyển về ...]] trên dòng, rồi [[Lập phiếu nháp]].
6. Ghi sổ phiếu kho nháp đó trên Desk (bấm [[desk:Xác nhận]]).

**Lưu ý**
- Chuyển kho hay nhập tay vào kho bếp sai chặng thì máy chỉ NHẮC, vẫn ghi được; hàng sẽ hiện ở chip Sai kho.
- Kiểm kê thấy hàng nằm sai kho thì cứ ghi đúng thực tế, rồi chuyển về bằng phiếu chuyển.
- Chữ làm tươi đỏ trên dòng là bán thành phẩm làm tươi.

## Mặt hàng ảo (phantom) là gì
Từ khoá: phantom, mã phantom, BTP phantom, mặt hàng ảo, công thức ảo, không quản tồn, không theo dõi tồn kho, is phantom, bán thành phẩm không có tồn, vì sao không thấy tồn, nổ thẳng nguyên liệu

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, quản lý sản xuất, kế toán giá thành | Công thức (/cong-thuc), Sản xuất (/san-xuat) | |

Mặt hàng ảo là bán thành phẩm CÓ công thức nhưng KHÔNG có kho: sinh ra và dùng hết trong cùng một ca bếp (lớp bột, lớp kem trộn xong đổ ngay). Phần lớn BTP thành phần là mặt hàng ảo.

**Trên Desk nhận ra bằng**
| Chỗ | Ô |
|---|---|
| Hồ sơ Món | Quản lý tồn kho bỏ tick |
| Công thức của chính nó | Là ĐMNVL ảo có tick |
| Dòng của nó trong công thức cha | Là MH ảo có tick |

**Hệ quả**
- Không có tồn kho, tồn trống hoặc 0 là đúng, không phải lỗi.
- Không tạo lệnh riêng. Hoàn tất lệnh món cha thì máy trừ thẳng nguyên liệu bên trong.
- Không chuyển kho, nhập kho, kiểm kê được.

**Lưu ý**
- BTP sơ cấp (cấp 1), BTP sẵn sàng (cấp 2) và bán thành phẩm nước (BTPN) thì ngược lại, PHẢI giữ tồn vì được làm sẵn, đóng gói hoặc chuyển kho.
- Ranh giới: thứ nào rời tay người làm thành một gói riêng, sang kho khác hay sang ca khác thì giữ tồn.

## Muốn chuyển kho một mặt hàng ảo thì làm sao
Từ khoá: tắt phantom, bỏ phantom, bỏ ảo, chuyển kho mã phantom, theo dõi tồn lại, bật quản lý tồn kho, maintain stock, phantom BOM, phantom item, giữ tồn bán thành phẩm

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Quản lý sản xuất, giám đốc | Chuyển Phantom (/chuyen-phantom), hoặc Desk: hồ sơ Món | [[Bỏ ảo một mã]], [[desk:Bỏ ảo (có tồn kho trở lại)]] |

Mặt hàng ảo không có tồn nên không chuyển kho được. Bán thành phẩm làm sẵn, cất tủ hay chuyển giữa hai bếp thì bỏ ảo để có tồn trở lại.

**Các bước trên app**
1. Mở Chuyển Phantom, bấm [[Bỏ ảo một mã]].
2. Bấm [[Chọn mã hàng]], chọn mã: máy kể công thức cha nào sẽ lấy mã này từ kho.
3. Ghi lý do, bấm [[Bỏ ảo mã này]].

**Trên Desk**: mở hồ sơ Món của mã đó, bấm [[desk:Bỏ ảo (có tồn kho trở lại)]], ghi lý do.

**Máy làm gì**
| Chỗ | Đổi thành |
|---|---|
| Hồ sơ Món: Quản lý tồn kho | Bật |
| Công thức của mã: Là ĐMNVL ảo | Tắt |
| Dòng của mã trong công thức cha | Chặn nổ, lấy từ kho |

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Mã ... đang theo lô (hoặc số máy) | Báo kỹ thuật làm tay |
| Chỉ quản lý sản xuất hoặc giám đốc mới bỏ ảo mã hàng. | Nhờ đúng người |
| ... cũng không phải mã ảo | Mã dịch vụ, phí: không cần bỏ ảo |
| Chưa bỏ ảo ..., máy đã quay lui | Báo kỹ thuật kèm tên công thức hỏng |

**Lưu ý**
- Mã đã từng có giao dịch kho thì ERPNext chặn đổi Quản lý tồn kho; công cụ ghi thẳng, vượt chặn.
- Từ đó phải làm lệnh riêng cho mã, nhập kho rồi mới dùng cho món cha.
- Chỉ áp từ nay, lệnh và phiếu kho đã có giữ nguyên.

## Chuyển bán thành phẩm sang mặt hàng ảo hàng loạt
Từ khoá: chuyển phantom, chuyển sang phantom, chuyển sang ảo, bỏ ghi sổ kho BTP, dọn chứng từ thử, đóng lệnh treo, chạy thử, chạy thật

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Giám đốc, quản lý hệ thống | Chuyển phantom (/chuyen-phantom) | [[Chạy thật, ghi xuống hệ]] |

Chuyển hàng loạt các mã BTP thành phần sang mặt hàng ảo (bỏ quản lý tồn, sửa dòng công thức cha). Không có nút hoàn tác.

**Các bước**
1. Mở Dọn chứng từ thử. Đóng hết lệnh còn treo bằng [[Đóng lệnh này]] (đóng chứ không xoá).
2. Mã còn tồn thì xuất hết hoặc kiểm kê về 0.
3. Khi mọi thứ xanh, bấm [[Xong, sang bước chuyển Phantom]].
4. Đọc BẢN CHẠY THỬ: số mã bỏ theo dõi tồn, số dòng công thức đổi, số công thức cha dựng lại, và phần DÒNG CHƯA XỬ ĐƯỢC.
5. Bấm [[Chạy thật, ghi xuống hệ]], rồi [[Ghi thật]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Khung đỏ CHƯA CHẠY THẬT ĐƯỢC (còn lệnh treo, còn tồn) | Bấm [[Sang màn Dọn chứng từ thử]] để xử lý |

**Lưu ý**
- Chạy ngoài giờ bếp đang làm. Việc này do giám đốc quyết.

## Soạn hướng dẫn chế biến
Từ khoá: hướng dẫn chế biến, cách làm, quy trình làm bánh, SOP món, các bước làm, tiêu chí QC, CCP, OPRP, Brix, pH, ảnh món đạt, in A4

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp trưởng, bếp phó, quản lý sản xuất | Hướng dẫn chế biến (/huong-dan-che-bien) | [[Lưu]] |

**Các bước**
1. Ở màn Công thức bấm nút hình quyển sách trên thẻ món, hoặc [[Hướng dẫn chế biến]] trong chi tiết công thức.
   Món gần giống món đã soạn thì bấm [[Chép từ món khác]]. Ghi giấy: xem "Tờ giấy Hướng dẫn chế biến".
2. Điền Mẻ chuẩn theo mẻ lớn làm thật, Ra bao nhiêu thành phẩm, thời gian.
3. Bấm [[Nạp từ công thức đang dùng]]: máy nhân nguyên liệu theo Mẻ chuẩn.
4. Bấm [[Thêm bước]]: Công đoạn, Cách làm, Thông số, Nhiệt độ, Thời gian, Điểm tới hạn (Bước thường, OPRP, CCP).
5. Bấm [[Thêm tiêu chí]]: bấm chip Tiêu chí, chọn Đo bằng (nhìn, nếm, Brix, gram, nhiệt độ, pH), gõ số Đạt từ và tới, bấm chip Không đạt thì làm gì.
6. Chọn hạn dùng, bảo quản, dị ứng (mục riêng bên dưới), bấm [[Lưu]].
7. Sau khi lưu: [[Chụp ảnh món đạt]], [[In A4]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Lưu lại một lần rồi mới in được / mới đính ảnh được | Bấm Lưu trước |
| Mẻ chuẩn ghi bằng ..., công thức tính theo ... | Ghi Mẻ chuẩn cùng đơn vị công thức |

**Lưu ý**
- Bấm khung cam "dòng lệch tỷ lệ công thức" xem dòng lệch trên 5%. Cân lại, hoặc đề xuất điều chỉnh nếu công thức sai.
- Trạng thái hướng dẫn: Nháp, Đang dùng, Ngừng dùng.
- Nạp lại chỉ thay phần Định lượng.
- Nút đỏ [[Soát lại HD]]: công thức đã đổi sau khi soạn; soát rồi lưu để gỡ.

## Tờ giấy Hướng dẫn chế biến
Từ khoá: tờ hướng dẫn chế biến, viết tay, ghi giấy, chụp ảnh hướng dẫn, mẻ lớn, soát tờ giấy, in hai mặt, hướng dẫn chế biến

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp trưởng, bếp phó, quản lý sản xuất | In giấy cho bếp (/in-giay-cho-bep) | [[In tờ hướng dẫn]] |

Mỗi món ghi một lần theo mẻ lớn, sửa khi đổi cách làm. Không ghi mỗi ngày.

**Các bước**
1. Trang chủ, [[In giấy cho bếp]], phần Hướng dẫn chế biến, bấm [[+ Chọn món]] (món chưa có hướng dẫn nằm trên), rồi [[In tờ hướng dẫn: N món]]. Chọn in hai mặt.
2. Bếp cân mẻ lớn thật, ghi gram từng nguyên liệu, đánh số nguyên liệu vào từng bước. Nguyên liệu không dùng thì ghi 0: app giữ dòng "Không dùng" và báo lệch công thức để bếp trưởng xem lại.
3. Hạn dùng ghi số giờ và ghi lại bằng ngày bên cạnh. Mọi ô phải có dấu: không dùng thì Không áp dụng, Không có hoặc "-".
4. Bếp trưởng ký, chụp đủ các mặt gửi quản lý để nhập vào app.
5. Bếp trưởng mở món ở màn Hướng dẫn chế biến, đối chiếu tờ giấy, bấm [[Lưu]], chọn [[Đã soát, lưu]].
6. Món chưa có trên hệ thống: bấm [[Tờ Hướng dẫn chế biến trống]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Ô trên tờ bị trả lại | Ghi nốt đúng ô được nêu, chụp lại |
| Tờ in theo công thức cũ | In tờ mới rồi chép lại |
| Hạn dùng, bảo quản nhập từ tờ giấy, chưa ai soát | Tải lại màn, đối chiếu tờ giấy rồi Lưu |

**Lưu ý**
- Tem giữ hạn dùng cũ cho tới khi bếp trưởng bấm [[Đã soát, lưu]].
- Nguyên liệu có ghi thêm ngoài dòng in sẵn thì quản lý chọn mã trên app.

## Chép hướng dẫn chế biến từ món khác
Từ khoá: chép hướng dẫn, sao chép, copy, mẫu hướng dẫn, món tương tự, món giống nhau, hướng dẫn chế biến

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp trưởng, bếp phó, quản lý sản xuất | Hướng dẫn chế biến (/huong-dan-che-bien) | [[Chép từ món khác]] |

**Các bước**
1. Mở hướng dẫn của món mới, bấm [[Chép từ món khác]] dưới các chip trạng thái.
2. Gõ tên vào ô tìm hoặc bấm chip lọc (trạng thái, nhóm món, ngày sửa), bấm món làm gần giống (chỉ hiện món đã soạn hướng dẫn).
3. Bấm bỏ chip phần không muốn chép: Các bước làm, Hạn dùng bảo quản, Tiêu chí QC.
4. Bấm [[Chép N phần vào món này]]. Món đang có chữ hay số ở phần đó (kể cả thời gian, dụng cụ, số giờ hạn dùng) thì máy hỏi lại trước khi thay. Bấm [[Mỗi phần chép gì]] để xem từng phần gồm những gì.
5. Soát và sửa cho đúng món này, bấm [[Lưu]].

**Lưu ý**
- Chép xong máy CHƯA lưu: rời màn không bấm Lưu là không đổi gì.
- Không chép: dị ứng, có thể lẫn vết, phù hợp ăn kiêng, định lượng, mẻ chuẩn, ảnh. Dị ứng máy tự suy từ công thức của chính món này.
- Các bước làm đi kèm thời gian chuẩn bị, làm, nghỉ và dụng cụ.

## Chọn hạn dùng, bảo quản, dị ứng của món
Từ khoá: hạn dùng, hạn sử dụng, số giờ, bảo quản, rã đông, dị ứng, nhãn dị ứng, gluten, ăn kiêng, tem, hướng dẫn chế biến

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp trưởng, bếp phó, quản lý sản xuất | Hướng dẫn chế biến (/huong-dan-che-bien) | [[Lưu]] |

**Các bước**
1. Mỗi nhóm là một dòng: tên bên trái, lựa chọn hiện tại bên phải (vàng "Chưa chọn" là bắt buộc). Bấm dòng để xổ chip, chọn xong tự gộp lại.
2. Hạn dùng (tính bằng giờ): chọn Bắt đầu tính từ lúc, rồi số giờ từng chặng. Chặng không dùng thì bấm Không áp dụng.
3. Bảo quản: chọn Điều kiện bảo quản, Cách đựng, Cách dùng cho khách.
4. Dị ứng: máy tự suy từ nhãn nguyên liệu. Còn nguyên liệu chưa gắn nhãn thì bấm [[Gắn nhãn dị ứng]], bấm chip rồi [[Lưu nhãn]].
5. Danh mục chưa có thì bấm chip Khác rồi gõ (số giờ, số phút, chữ). Bấm [[Lưu]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Chưa chọn mốc / số giờ / điều kiện bảo quản, hoặc chọn Khác mà chưa gõ | Bấm đủ ở phần Hạn dùng và Bảo quản |
| Còn N nguyên liệu chưa gắn nhãn dị ứng | Bấm [[Gắn nhãn dị ứng]] rồi [[Lưu nhãn]] |

**Lưu ý**
- Chưa chọn thì theo mục Chuẩn chung bảo quản, hạn dùng.
- Chỉ gõ khi chọn Khác. Chữ gõ trước đây hiện mờ để đối chiếu.
- Lưu một chỗ trên món: tem (số giờ hạn chính), trang bánh web, báo giá, bản in A4 cùng đọc.
- Nhãn gắn trên nguyên liệu, dùng chung cho mọi món có nguyên liệu đó. Gắn nhầm thì bấm [[Xem, sửa nhãn]] để sửa lại.
- Hạn trên web và tin giao tính từ mốc Bếp chọn (ra lò...), khách xem giờ hết hạn trên tem.
## Chuẩn chung bảo quản, hạn dùng của từng loại bánh
Từ khoá: chuẩn bảo quản, hạn dùng, tủ mát, trưng quầy, cấp đông, panettone, dị ứng, tự áp

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, Sales xem; Bếp trưởng đổi khi cần | Hướng dẫn chế biến (/huong-dan-che-bien) | [[Lưu]] |

Hệ thống đề xuất theo nhóm bánh ở bảng này, kể cả món mới. Không ai sửa thì dùng luôn số đó; có người chọn thì theo người.

| Loại bánh | Bảo quản | Hạn dùng |
|---|---|---|
| Bánh kem, mousse, cheesecake, bánh crepe | Tủ mát, ngoài tủ tối đa 1 giờ | 3 ngày |
| Croissant, chocolatine, bánh nướng có nhân | Tủ đông, nướng lại thẳng từ tủ đông; có nhân thì trưng quầy tối đa 4 giờ | 30 ngày từ lúc ra lò |
| Bánh mì, brioche, bông lan không nhân ướt | Nhiệt độ phòng | 24 giờ từ lúc ra lò |
| Canelé | Nhiệt độ phòng | 2 ngày |
| Madeleine, financier không nhân ướt | Hộp kín | 72 giờ |
| Cookie, biscotti, tuile, palmier trong hũ | Hộp kín | 45 ngày |
| Panettone | Nhiệt độ phòng; cấp đông 30 ngày | 3 ngày; sau rã đông 24 giờ |
| Bánh Tết nhỏ có nhân mứt | Nhiệt độ phòng | 7 ngày |
| Sốt, kem chấm, pate trong hũ | Tủ mát | 48 giờ từ lúc nấu xong |

**Lưu ý**
- Dị ứng theo công thức đã duyệt. Chưa có công thức thì hệ thống ghi sẵn gluten, trứng, sữa và các chất thấy trong tên món, thành phần: báo dư chứ không báo thiếu.
- Bếp thấy chuẩn chưa hợp món nào thì chọn lại rồi bấm [[Lưu]]: từ đó món theo lựa chọn của Bếp, hệ thống không ghi đè. Nên chọn đủ các mục.

## Xem event sắp tới và khách đổi gì
Từ khoá: event sắp tới, đơn event, tea break, teabreak, catering, khách đổi món, bếp đã xem, đồng ý đổi sát giờ, xuất cho event, mã EV

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, bếp trưởng, kho | Event sắp tới (/event-sap-toi) | [[Bếp đã xem bản]], [[Đồng ý đổi]], [[Xuất cho event]] |

Mỗi đơn event Sales lên trên app hiện ở đây kèm từng món, số lượng. Tin Zalo Bếp có link mở thẳng đúng đơn.

**Các bước**
1. Trang chủ, nhóm Sản xuất, ô Event sắp tới (hoặc bấm link trong tin Zalo). Đơn event chưa qua cũng hiện ngay trong danh sách Phiếu yêu cầu sản xuất, chip [[Event]], bấm dòng là mở đơn.
2. Chip [[Bếp chưa xem]] là đơn mới hoặc khách vừa đổi: phần đổi tô vàng (ví dụ +20 Su kem vani (80 → 100)).
3. Bấm [[Xem chi tiết]], đọc lại món, ghi chú, bấm [[Bếp đã xem bản]] ở đáy.
4. Chip [[Khách xin đổi]] là Sales xin đổi khi còn dưới 24 giờ tới giờ giao. Bếp trưởng mở đơn, bấm [[Đồng ý đổi]] hoặc [[Không đồng ý]].
5. Xuất nguyên liệu: bấm [[Xuất cho event]], làm như mục Xuất nguyên liệu cho đơn tiệc.

**Lưu ý**
- Chưa bấm Đồng ý đổi thì bếp làm theo bản đang có trên đơn.
- Không đồng ý thì báo Sales để Sales nói lại với khách.
- Đơn có món làm từ món có sẵn: chọn kho ở màn Xuất cho event, máy điền sẵn nguyên liệu theo công thức bánh gốc nhân cỡ và mỗi cái một hộp. Sửa số, bỏ dòng rồi xuất như thường.

## Xuất nguyên liệu cho đơn tiệc
Từ khoá: đơn tiệc, tiệc, B2B, catering, teabreak, bánh thiết kế, bán sỉ, xuất nguyên liệu cho tiệc, xuất kho theo hợp đồng, giá vốn tiệc

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, kho, kinh doanh | Đơn tiệc (/don-tiec) | [[Ghi sổ phiếu xuất]] |

Gói tiệc làm theo đơn, không có công thức cố định, nên không qua lệnh sản xuất. Bếp xuất thẳng nguyên liệu đã dùng cho từng tiệc.

**Các bước**
1. Lọc [[Sắp tới]], [[Tuần này]] hoặc [[Tất cả]], chọn đơn.
2. Xem Ngày sự kiện, Giao lúc, Giá trị, Thực đơn.
3. Bấm [[Xuất kho nguyên liệu]], chọn Kho xuất trước.
4. Gõ ô Tìm tên hoặc mã nguyên liệu (chỉ hiện mã còn tồn), bấm [[Thêm]].
5. Gõ số lượng theo ĐƠN VỊ KHO hiện cạnh ô, ghi chú nếu cần (ví dụ: đợt 1).
6. Bấm [[Ghi sổ phiếu xuất]], đọc lại số dòng và kho, bấm [[Ghi sổ]].

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Chưa chọn kho xuất | Chọn kho |
| Chưa có dòng nào có số lượng lớn hơn 0 | Gõ số |
| Có dòng gõ nhiều hơn tồn kho | Kiểm đơn vị: mã tính bằng Kg mà gõ số gram là lệch nghìn lần |

**Hạch toán**
| Nợ | Có | Khi nào |
|---|---|---|
| 632 | Tài khoản của kho xuất | Khi bấm Ghi sổ, gắn theo đơn tiệc |

**Lưu ý**
- Phiếu vào thẳng sổ kho và sổ cái. Ghi nhầm thì huỷ phiếu (phải ghi lý do), không sửa được.

## Mua hàng phát sinh cho nghiên cứu phát triển
Từ khoá: nghiên cứu phát triển, R&D, RnD, làm thử món mới, test bánh, mua hàng phát sinh, mua hàng test, hàng ngoài danh mục, mua lẻ, quỹ tạm ứng

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, R&D, thu mua, kế toán | Nghiên cứu phát triển (/nghien-cuu-phat-trien), tiêu đề Mua hàng phát sinh | [[Gửi yêu cầu]] |

Phiếu cho hàng ngoài danh mục hoặc trên 500.000 một hoá đơn, thường để test món mới: không tạo mã, không theo dõi tồn kho. Đây là màn duy nhất của địa chỉ này; làm thử theo công thức có mã thì dùng màn Sản xuất.

**Các bước**
1. Bấm nút tròn dấu cộng để tạo phiếu.
2. Ghi Mục đích / dự án (bắt buộc), Ngày cần hàng, Ghi chú chung.
3. Bấm [[+ Thêm hàng cần mua]]: tên hàng, số lượng, link tham khảo, ảnh.
4. Bấm [[Gửi yêu cầu]].
5. Thu mua bấm từng dòng ghi kết quả mua (nhà cung cấp, giá), hoặc [[Không mua được]].
6. Mua xong bấm [[Hoàn thành phiếu]].
7. Kế toán bấm [[Lập phiếu ghi chi phí (nháp)]] để dựng hoá đơn mua nháp trả từ quỹ tạm ứng.

**Vì sao bị chặn**
| Máy báo | Cách gỡ |
|---|---|
| Chưa ghi mục đích của phiếu | Điền Mục đích / dự án |
| Chưa ghi tên hàng cần mua | Điền tên hàng |

**Lưu ý**
- Có được mua ngoài danh mục hay không: Việc này do giám đốc quyết.

## Xem ai đổi BTP sẵn, Đủ decor, Bếp làm
Từ khoá: BTP sẵn, đủ decor, bếp làm, lịch sử BTP, ai sửa, nhật ký BTP

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, Sales | Kiểm bánh (/kiem-banh) | Bấm dòng chữ nhỏ dưới số |

Trước đây: số BTP đổi mà không biết ai đổi. Từ nay: dưới BTP sẵn, Đủ decor hiện lần đổi gần nhất (ví dụ: tên người sửa kèm giờ và "nhập tay", hoặc "Máy trừ · Bếp làm 13/11" kèm tên người làm); dưới Bếp làm hiện tên người sửa và giờ sửa.

**Các bước**
1. Mở Kiểm bánh, tìm bánh cần xem.
2. Bấm dòng chữ nhỏ dưới BTP sẵn hay Đủ decor: hộp hiện 10 lần đổi gần nhất.

**Lưu ý**
- Nhật ký bắt đầu từ bản v653, số trước đó không có.
- Sửa ô Bếp làm là máy trừ vỏ, nhật ký ghi tên người sửa và bảng Kiểm bánh nguồn.

## Tìm mã hàng trong ô chọn: gõ vài chữ đầu
Từ khoá: tìm mã, ô chọn mã hàng, gõ không ra, tìm món, tìm theo hãng, tên hãng, thương hiệu, bảng nguyên liệu công thức, sai chính tả

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp, Kho, Kế toán, Thu mua | Ô tìm món trên app; ô chọn mã hàng trên máy tính bàn: công thức, phiếu kho, đơn mua, hoá đơn | Gõ vài chữ đầu của tên hoặc tên hãng |

Trước đây: ô chọn chỉ ra món khi chữ gõ đứng liền nhau đúng như trong tên, nên gõ "pitaschio s" không ra "Pistachio sponge". Từ nay: gõ vài chữ đầu của từng chữ, cách nhau dấu cách, không cần đúng thứ tự, không cần dấu.

**Các bước**
1. Bấm vào ô Mã món (ví dụ dòng trong Bảng nguyên liệu / BTP của công thức).
2. Gõ vài chữ đầu, ví dụ "pista spon" hoặc "bong lan cuon".
3. Chọn đúng món trong danh sách.

**Lưu ý**
- Món có tên khớp nguyên chuỗi vẫn đứng đầu như trước.
- Các chữ quen viết sai trước đây (pitaschio, creamux, daquoise...) vẫn tìm ra món đã đổi sang tên đúng.
- Gõ tên hãng cũng ra món, dù tên món không ghi hãng. Gõ Pauls ra Whipping cream, gõ "whipping pauls" cũng được.
- Máy tự nhớ hãng từ mọi lần đã mua (hoá đơn mua, đơn mua) và từ ô Thương hiệu của mã hàng. Hàng mới mua thì khoảng 30 phút sau tải lại app là gõ ra.
- Gõ hãng mà không ra: hoá đơn của hàng đó chưa được chọn mã hàng, hoặc tên trên hoá đơn không ghi hãng. Báo Kế toán ghi thêm hãng vào ô Thương hiệu.

## Hộp, đế, túi trong công thức bánh trừ ở kho đang có hàng
Từ khoá: bao bì, đế bánh, hộp bánh, túi bánh, Bûche, trừ hộp, xoá dòng bao bì, Kho Sales, hoàn tất lệnh

| Ai dùng | Màn hình | Nút chính |
|---|---|---|
| Bếp Pastry, Baker | Lệnh sản xuất, phiếu hoàn tất lệnh | Hoàn tất |
| Kho, Sales | Phiếu điều chuyển Kho tổng 307 sang kho Sales | Ghi sổ |

Bánh nhập thẳng kho Sales (hay kho điểm bán) thì máy xét từng món hộp, đế, túi: kho bếp còn đủ thì trừ ở bếp, không đủ thì trừ ở kho nhận bánh.

**Các bước**
1. Kho chuyển hộp, đế, túi về kho bếp hoặc kho Sales trước ngày làm bánh.
2. Bếp hoàn tất lệnh như thường, KHÔNG xoá dòng hộp, đế, túi.
3. Máy đổi kho trừ của dòng nào thì phiếu báo tên kho dòng đó.

**Lưu ý**
- Bánh nhập kho thành phẩm của bếp thì hộp, túi vẫn trừ ở kho bếp như cũ.
- Ai xoá dòng hộp, đế, túi rồi ghi sổ thì kế toán kho nhận tin "Phiếu sản xuất thiếu bao bì so với công thức".
- Cả hai kho đều thiếu thì phiếu hoàn tất báo thiếu: Kho chuyển thêm rồi bấm Hoàn tất lại.
- Lệnh tạo trước bản này cũng được máy đổi lúc hoàn tất.
