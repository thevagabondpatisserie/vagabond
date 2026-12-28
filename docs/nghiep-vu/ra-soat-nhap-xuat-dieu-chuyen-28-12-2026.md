# Rà soát nhập kho, xuất kho, điều chuyển (28/12/2026)

Anh Việt giao 28/12/2026: bàn tiếp với Codex về nhập kho, xuất kho, điều chuyển cho thật triệt để. Bản này nối tiếp `de-xuat-xin-chuyen-kho-28-12-2026.md`, không lặp lại chín nguyên nhân đã chốt ở đó.

Cách làm: đọc mã trên main 117e6668fb, rồi đếm trên site (chỉ đọc) xem lỗi nào đã xảy ra. Số liệu dưới đây là số tổng, không ghi mã phiếu hay tên người.

## A. Đang sai trên site

**X1. Phiếu xuất huỷ kẹt, sổ kho còn hàng đã bỏ.** 125 phiếu chờ ghi sổ, cũ nhất 01/10/2026, khoảng 15,4 triệu theo giá vốn hiện tại; từ 01/10 chỉ 14 phiếu được ghi sổ. Ba nguyên nhân:
- `xuat_kho.ds_phieu` lấy 40 phiếu Material Issue mới nhất rồi màn mới tách tab. Phiếu máy trừ kho bù cho hoá đơn (`vgb_hd_tru_bu`) cũng là Material Issue, hơn 11.000 phiếu trong một tháng, nên màn chỉ còn hiện 2 trong 125 phiếu chờ.
- `viec_can_lam._viec_xuat_kho` cắt 60 phiếu của cả tiệm rồi mới lọc theo kho.
- Kho NVHTN, Kho Sales Online, kho bếp Baker, Pastry và Kho Lab không có người giữ kho nào có quyền ghi sổ.

Hai chỗ đầu chữa trong v1171. Còn lại: ai ghi sổ, và xử 125 phiếu tồn. Không được ghi sổ hàng loạt: 23 phiếu có món đã kiểm kê sau ngày lập (ghi nữa là trừ hai lần), 47 dòng kho không đủ tồn. Đề nghị máy chia ba nhóm (ghi được, đã nằm trong kiểm kê, thiếu tồn) rồi anh Việt duyệt danh sách.

**X2. Một món hai dòng thì nhận đủ vẫn ra Nhận thiếu, máy trả nhầm.** 6 phiếu trả, 234 bánh. Chữa trong v1171.

**X3. Gửi hai lần thành hai phiếu.** Chỉ `lan_nhan` có mã chống trùng. `luu_dieu_chuyen`, `luu_xuat_huy`, `xuat_noi_bo.luu`, `xuat_ban.luu`, `tra_ncc.luu`, `nhan_hang.tao_phieu` (khi nhận một phần) đều tạo phiếu mới nếu gửi lại sau khi rớt mạng. Từ 01/09: 8 cặp phiếu chuyển giống hệt trong vòng 5 phút, 2 cặp cách nhau 1 giây. Hướng: một mã lần gửi dùng chung cho cả sáu cửa, cùng cách của `lan_nhan`.

**X4. Kiểm kê xong vẫn trừ bù cho hoá đơn bán trước lúc kiểm.** `tru_kho_bu.tru_bu` tính phần thiếu bằng số bán trừ số đã trừ, không xét kiểm kê. Số đếm đã phản ánh hàng bán đi, nên hàng về sau bị trừ thêm lần nữa. Sau phiếu điều chỉnh gần nhất còn 97 lượt hoá đơn, 160 cái đang chờ đúng món, đúng kho; chưa có dòng nào bị trừ. Hướng: phần thiếu của món đã có kiểm kê (đã ghi sổ, còn hiệu lực, cùng kho, sau giờ bán) thì coi là đã nằm trong kiểm kê, ghi rõ lý do, không trừ. Câu cần soi: giá vốn của phần này đang nằm ở tài khoản chênh lệch kiểm kê chứ không ở 632 của hoá đơn.

**X5. Đơn mua đã đóng hoặc huỷ vẫn để lại phiếu nhập nháp.** 45 phiếu nhập nháp, 14 phiếu thuộc đơn đã đóng hoặc huỷ, nằm trong danh sách chờ nhận của Kho. `nhan_hang.dong_phan_con_lai` không đụng tới phiếu nháp. Hướng: đóng, huỷ đơn thì đánh dấu huỷ phiếu nháp của đơn (không xoá), mở lại đơn thì khôi phục.

**X6. Phiếu chuyển lập trên Desk để trống kho ở đầu phiếu.** 7 phiếu từ 01/10. `_chan_khong_phai_kho_nhan` chỉ đọc `to_warehouse` ở đầu phiếu nên kho nhận không xác nhận được, trong khi danh sách vẫn hiện vì đọc theo dòng. Hướng: đầu phiếu trống mà mọi dòng cùng một kho thì điền từ dòng lúc lưu.

**X7. Phiếu xuất huỷ ghi vào 6328, sổ tay ghi 632.** `_tk_chi_phi` tìm bằng `startswith("632")` nên bắt nhầm 6328 tuỳ thứ tự trả về; `chon_tai_khoan` (khớp chính xác) đã có nhưng đường này chưa dùng. 14 phiếu, 38,9 triệu, đều vào 6328. Kế toán chốt một tài khoản rồi mã khai thẳng số đó.

## B. Sẽ sai khi dùng tới

**X8. Máy tự ghi sản xuất ban đêm cộng với đếm kho giữa ngày.** Từ 01/01/2027 máy ghi sản xuất lúc 23:35, trừ nguyên liệu cho cả ngày. Phiếu Đếm hôm nay vào sổ ngay lúc chốt. Bếp đếm lúc 14 giờ thì phần nguyên liệu dùng trước 14 giờ đã nằm trong số đếm, đêm lại bị trừ lần nữa. Hướng: phiếu đếm bếp chốt trước giờ làm; chốt muộn hơn thì màn nhắc. Cần Codex soi có cách nào máy tự xử mà không cần nhắc người.

**X9. Trả hàng nhà cung cấp khi phiếu nhập có một món hai dòng.** `luu` và `dong_cua_phieu` gom theo mã: số còn trả được lấy theo dòng cuối, hai dòng gửi lên không cộng lại trước khi so, và cùng nối vào dòng đầu của phiếu gốc. Hai dòng khác đơn vị thì cộng lẫn đơn vị. Không khoá phiếu gốc trước khi đọc số đã trả. 4 phiếu nhập từ 01/10 có món hai dòng; chưa có phiếu trả nào còn hiệu lực. Hướng: tính theo từng dòng phiếu nhập, theo đơn vị kho, dưới khoá.

**X10. Xuất bán sỉ không nối đơn thì hoá đơn trừ kho lần nữa.** Câu nhắc trên màn viết từ khi hoá đơn chưa trừ kho. Từ v542 hoá đơn bán tự trừ kho trừ khi dòng có nối phiếu giao. Màn Đơn sỉ web nối đúng; màn Xuất bán sỉ thì không. Chưa có phiếu nào. Hướng: màn này lập luôn hoá đơn từ phiếu giao, hoặc bỏ màn vì đã có Đơn sỉ web. Anh Việt chọn.

**X11. Màn Xuất huỷ ghi sổ được phiếu xuất dùng nội bộ và phiếu phục vụ bán.** `ghi_so_xuat_huy` chỉ kiểm loại Material Issue. Phiếu đưa công cụ vào dùng ghi qua đường này không dựng Bảng kê 242 ngay.

**X12. Hai dòng cùng món trên một phiếu xuất.** `_chan_qua_ton` so từng dòng với tồn, không cộng dòng cùng món, nên phiếu nháp qua được rồi kẹt lúc ghi sổ.

**X13. Cắt trước, lọc sau ở các danh sách việc khác.** `viec_can_lam._viec_nhap_kho` cắt 60 phiếu rồi mới lọc theo kho. Hiện 45 phiếu nên chưa rơi dòng nào.

**X14. Phiếu huỷ mang ngày ghi sổ, không mang ngày bỏ hàng.** Hàng bỏ tháng 10, 11 (72 phiếu) mà ghi sổ tháng này thì hao hụt dồn vào tháng này. Không ghi lùi ngày; giữ ngày lập phiếu trên báo cáo hao hụt.

**X15. Phần giao theo yêu cầu sản xuất không trừ phiếu trả.** `chuyen_nhanh._da_giao` cộng mọi phiếu chuyển nối dòng, không bớt phần đã trả. Cùng loại với chốt 7 của bản đề xuất, phải dùng chung một hàm.

## C. Đã soi, không thấy lỗi

- Nhận theo đơn và nhận phiếu nháp: khoá đơn mua rồi mới đọc số đã nhận, dư quá dung sai tách đơn chờ Thu mua.
- Ghi sổ kiểm kê: đọc dưới khoá, gửi lại trả phiếu cũ.
- Tồn âm: 0 mã. Hàng còn tồn mà giá vốn bằng 0: 0 mã.
- Phiếu trả phần thiếu còn sống trong khi phiếu gốc đã huỷ: 0.

## Đề nghị thứ tự

1. v1171: X1 (phần hiển thị), X2.
2. PR lớn, phần nền: X3, X4, X5, X6, X9, X11, X12, X13, X15.
3. Trước 01/01/2027: X8.
4. Chờ chọn: X1 (125 phiếu, ai ghi sổ), X7, X10.

## Xin Codex soi

- Còn cửa nào ghi sổ nhập, xuất, điều chuyển mà bản này chưa kể.
- X4: có ca nào bỏ trừ bù làm sổ kho cao hơn thật (kiểm kê một phần, kiểm kê bị huỷ, hoá đơn mang giờ bán sớm nhưng ghi sổ sau).
- X8: cách máy tự xử khi phiếu đếm chốt giữa ngày.
- X3: mã lần gửi đặt ở đâu để sáu cửa dùng chung mà không đẻ ô mới trên từng loại chứng từ.
