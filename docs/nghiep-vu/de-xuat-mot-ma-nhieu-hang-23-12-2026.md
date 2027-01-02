# Đề xuất: một mã cho nguyên liệu cùng tính chất, nhiều hãng

Ngày 23/12/2026. Tài liệu bàn hướng, chưa phải luật và chưa có mã. Số trong tài liệu là ví dụ.

## 1. Vấn đề
- Cùng một loại nguyên liệu (whipping cream, bơ lạt, cream cheese, puree cùng loại quả) đang có một mã cho mỗi hãng. Người lập công thức không biết chọn mã nào.
- Bếp có lúc trộn hai hãng (50-50), có lúc hết hãng A thì dùng toàn hãng B. Công thức ghi một mã hãng nên hệ thống trừ sai hãng: hãng ít dùng bị trừ hết, hãng dùng nhiều phình tồn ảo.
- Thu mua vẫn phải nói đúng hãng với nhà cung cấp, kể cả khi một nhà bán hai hãng.

## 2. Đã chốt (anh Việt 23/12/2026)
Hàng cùng tính chất thì MỘT mã cho cả mua, kho và công thức. Giá chạy bình quân theo lượng. Khác tính chất (phần trăm cacao, độ béo, độ ngọt) thì vẫn là mã khác.

Chưa chốt: cách ghi hãng lúc mua, và ai xác nhận một hãng mới là cùng tính chất.

## 3. Hai cách ghi hãng

### Cách 1: danh sách hãng khai riêng
- Gom yêu cầu mua: dưới món có khối "Mua hãng nào", ghi số cho từng hãng, chưa có hãng thì không chốt đơn.
- Thu mua đề xuất hãng mới, bếp trưởng xác nhận.
- Nhược điểm: thêm một danh mục phải nuôi, thêm một bước duyệt, thêm ô phải nhìn ở mỗi đơn.

### Cách 2: dùng chính tên hàng của nhà cung cấp (khuyên dùng)
Nguồn chuẩn là `MInvoice NCC Map`: mã số thuế nhà cung cấp + tên hàng nguyên văn trên hoá đơn, trỏ về mã của tiệm (`item_code`) và quy cách đã đối chiếu (`vgb_uom`). Bước Gắn mã hàng (`doi_chieu_mua.gan_ma_hang`) và `dung_lai_hddt.hoc_ma_hang` đều ghi vào đây. `Anh Xa Mat Hang NCC` là bảng cũ, chỉ còn được đọc dự phòng, không ghi thêm. Tên đó thường đã có hãng, nên không cần danh mục hãng mới:
- Mỗi dòng đơn mua mang thêm tên hàng nhà cung cấp VÀ quy cách của đúng tên đó. Máy điền sẵn tên của lần mua gần nhất ở nhà đó.
- Giá điền sẵn lấy từ hoá đơn gần nhất của đúng nhà cung cấp và đúng tên hàng đó (`Purchase Invoice Item.ten_hang_ncc`), không thêm bảng giá.
- Chỉ khi muốn mua hai loại trong một đơn thì thu mua mới bấm tách dòng.
- Đơn gửi đi và màn Nhận hàng hiện tên và quy cách này. Kho không nhập gì thêm khi quy cách đã xác nhận.
- Hoá đơn mang tên chưa ánh xạ: xác nhận một lần ở bước Gắn mã hàng đang có. Màn hỏi lại quy cách khi tên mới trỏ vào mã đã có tên khác, kể cả khi mã đã có hệ số cho đơn vị đó.
- Tên không có hãng (nhà cung cấp ghi chung chung): thu mua gõ thêm vào ghi chú dòng, máy không tự đoán hãng.

## 4. Số thao tác thêm cho từng bên
| Bên | Cách 1 | Cách 2 |
|---|---|---|
| Bộ phận xin hàng | 0 | 0 |
| Thu mua, mua như lần trước | nhìn và ghi theo hãng | 0 |
| Thu mua, mua hai hãng một đơn | ghi hai số | bấm tách dòng, ghi hai số |
| Kho nhận | 0, đọc tên hãng | 0, đọc tên hãng |
| Bếp Hoàn tất lệnh | 0 | 0 |
| Kế toán nối hoá đơn | như cũ | như cũ |
| Hãng hoặc quy cách mới | đề xuất rồi duyệt | một lần, ở bước Gắn mã hàng: chọn mã và xác nhận quy cách |

## 5. Chỗ trong mã đang ngầm hiểu "một mã là một loại hàng"
Đã đọc trên main `16fe7914`:
1. `gom_mua.doc_dong_chot` trả `{ma: số mua}` và `GM.sua` khoá theo mã: hai dòng cùng mã thì dòng sau đè dòng trước.
2. `gom_mua._lap_don` lấy MỘT giá cho mỗi mã. `gia_mua.ghi_gia` giữ một dòng giá chung theo (mã, bảng giá, đơn vị): hoá đơn hãng B về là đè giá hãng A, đơn sau điền sai giá.
3. `doi_chieu_mua._noi` nối hoá đơn với phiếu nhập theo mã hàng rồi lấy dòng đủ lượng ĐẦU TIÊN. Phiếu có hai dòng cùng mã khác giá thì dòng hoá đơn hãng A có thể nối vào dòng nhập hãng B, ra chênh giá giả.
4. `gom_mua._ncc_cua` chọn một nhà cung cấp cho một mã. Hai hãng ở hai nhà khác nhau thì hiện không tách được.
5. `lo_hang._cac_ma_thay_the` (mặt hàng thay thế) chỉ còn cần cho hàng thật sự khác mã; cặp thay thế giữa các hãng phải ngừng sau khi gom.
6. `dvt_mua.he_so_cua_mon` tra một hệ số theo (mã, đơn vị). Hai hãng cùng ghi "Hộp" mà một bên 1 lít, một bên 500 ml thì `gan_ma_hang` lấy hệ số đã có, không hỏi lại, lượng kho sai. `gan_ma_hang` hiện chỉ ghi `vgb_uom` khi người tự khai đơn vị, nên tên thường không có quy cách riêng. Đường chọn đúng theo tên đã có: `quy_cach_ncc.lay`, `minvoice_chung_tu.quy_doi_theo_ma`. Mỗi quy cách cần một đơn vị riêng trên mã chung (ví dụ "Hộp 1L", "Hộp 500ml") và `vgb_uom` trỏ đúng đơn vị đó.
7. `minvoice_chung_tu._tra_ma_hang` đọc `quy_cach_ncc.tim_mon` trước, `Anh Xa Mat Hang NCC` sau. `quy_cach_ncc.chan_tat_mon` chặn ngừng mã hãng khi còn ánh xạ trỏ vào.
8. `nhan_hang.tao_phieu` nhập kho theo mã trên đơn mua gốc: đổi ánh xạ không đổi mã của đơn đã gửi.

## 6. Chuyển từ nhiều mã sang một mã
Không gộp mã bằng đổi tên (rename merge) vì sẽ viết lại sổ kho đã ghi. Hướng dự kiến:
1. Khai mã chung đủ đơn vị theo quy cách. Chuyển ánh xạ ở `MInvoice NCC Map` cả mã lẫn quy cách, rồi chuyển bảng cũ cho khớp. Một tên trỏ hai mã khác nhau thì liệt kê cho người chọn, máy không tự quyết.
2. Từ ngày chuyển, đơn mua mới chỉ dùng mã chung. Đơn mua mã cũ còn mở: nhận cho hết hoặc đóng phần còn lại trước khi chuyển tồn.
3. Hoàn tất hoặc đóng lệnh sản xuất, phiếu xin và kiểm kê nháp còn mang mã cũ. Công thức chuyển qua luồng phiên bản mới đang có.
4. Bếp và kho kiểm kê thật các mã hãng, kế toán duyệt phiếu chuyển tồn sang mã chung, giữ nguyên tổng giá trị sau kiểm kê.
5. Hàng của đơn cũ vẫn về sau đó: mỗi đợt một phiếu chuyển bổ sung do kế toán duyệt.
6. Hàng đã nhận bằng mã cũ mà hoá đơn về sau ngày chuyển: phiếu nhập giữ nguyên mã cũ, `doi_chieu_mua._noi_tung_dong` chỉ nối cùng mã nên dòng hoá đơn đó phải mang mã cũ. Máy tự đặt mã cũ khi nhà cung cấp còn đúng một dòng nhập mã cũ chưa có hoá đơn khớp tên và lượng. Không rõ thì kế toán chọn. Ghi nhớ tên hàng vẫn trỏ mã chung (`gan_ma_hang` với `nho=0`), đơn mới không bị ảnh hưởng.
7. Chỉ ngừng mã hãng khi tồn bằng 0, không còn ánh xạ, không còn chứng từ mở và không còn phiếu nhập mã đó chờ hoá đơn.

Mã chung phải đặt cách tính giá bình quân di động, cùng đơn vị kho với các mã hãng.

## 7. Trả lời các câu đã đặt ra
1. Triệt để hơn cách 2: không để ai nhập hãng, máy lấy từ hoá đơn. Người chỉ chạm khi mua hai loại một đơn hoặc gặp tên mới.
2. Tên hàng đủ tin khi đi cùng quy cách đã xác nhận. Đổi cách ghi tên thì coi là tên mới, hỏi lại một lần.
3. Hai dòng cùng mã khác giá: nối theo tên hàng trước, rồi theo giá trùng khớp. Vẫn còn hơn một dòng hợp lệ thì để người chọn, không lấy dòng đầu tiên.
4. Giá điền sẵn theo (nhà cung cấp, tên hàng). Giá chung theo mã chỉ dùng khi chưa có. Cần đổi: `gom_mua._gia_anh`, `gom_mua._lap_don`; rà thêm `ke_hoach_mua` và so giá.
5. Không thêm bước duyệt: Gắn mã hàng hiện các tên đang dùng chung mã và câu hỏi "có cùng tính chất không". Chờ anh Việt chốt.
6. Đường ghi khi chuyển mã: xem mục 6, đã thêm lệnh sản xuất, phiếu xin, kiểm kê nháp và đơn mua về muộn.

## 8. Thứ tự làm
1. PR mã: tên hàng và quy cách trên dòng đơn mua, giá theo tên hàng, nối hoá đơn đúng dòng. Có ca bench đối chiếu lượng kho và tiền.
2. Whipping chạy thử trước. Đúng thì làm tiếp bơ lạt, sữa tươi, cream cheese, mascarpone, bột cacao, chocolate trắng, mật ong. Puree làm sau cùng, khi bếp xác nhận độ ngọt từng loại quả.
