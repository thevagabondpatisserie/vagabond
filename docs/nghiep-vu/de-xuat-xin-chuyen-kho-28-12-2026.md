# Đề xuất: sửa tận gốc luồng xin, giao, nhận hàng giữa các kho (28/12/2026)

Tài liệu bàn, không có mã, không merge. Nền đọc: main 117e666, v1167. Số đếm đọc trên site chiều tối 28/12/2026, chỉ đọc. Không ghi mã phiếu, tên người vì repo công khai.

## Việc cần giải

Sales góp ý: nút "Đã nhận hàng" trên phiếu xin thật ra trừ kho và chuyển hàng; kho giao một phần thì phiếu xin phải cho thấy món nào đã vào kho, món nào còn thiếu. Anh Việt yêu cầu sửa triệt để và chỉ ra máy làm được khâu nào.

## Luật đã chốt, không bàn lại

- Không làm kho đi đường. Kho xuất ghi sổ là hàng sang kho nhận. Chỉ Kho D1 và Kho NVHTN phải bấm xác nhận (`nhan_dieu_chuyen.KHO_PHAI_NHAN`, 27/12/2026).
- Kho tổng giao nguyên chai, nguyên bao, nguyên hộp.
- Chỉ nhắc, không chặn người đang làm. Mở rộng màn đang có, không vẽ màn mới.
- Không sửa chứng từ quá khứ đã ghi sổ, chỉ liệt kê.

## Hiện trạng đo được

- 79 phiếu xin chuyển đang mở, 69 phiếu gửi Kho tổng, cũ nhất từ tháng 7. 19 phiếu đã giao một phần.
- Phiếu gửi từ 29/10: 39 phiếu (2 phiếu máy tự đóng), 27 chưa giao gì, 5 giao một phần, 5 giao đủ.
- 91 dòng còn mở của nhóm đó: 31 dòng kho xuất đủ hàng, 27 dòng kho khác mới có, 33 dòng không kho nào có.
- Kho tổng lập 107 phiếu chuyển từ 28/11, chỉ 7 phiếu nối với phiếu xin.
- Nút "Đã nhận hàng" trên phiếu xin: 0 lần dùng từ 29/10.
- 9 cặp món và kho đang có nhiều phiếu cùng xin mà tổng xin vượt tồn.

## Nguyên nhân trong mã

| # | Chỗ hỏng | Nơi |
|---|---|---|
| N1 | Trừ `ordered_qty` (đơn vị kho) thẳng vào `qty` (đơn vị xin) | `xuat_kho.dong_cua_yeu_cau`, `canReceive`, `scrRecvTransfer` |
| N2 | Phiếu giao một phần mang trạng thái Partially Received, bộ lọc việc của Kho chỉ lấy Pending, Partially Ordered | `viec_can_lam`, `xuat_kho.yeu_cau_cho_chuyen`, `viec_he_thong.CHO_SOAN`, `ton_toi_thieu._bep_dang_xin`, `02-trang-chu.js` |
| N3 | Phiếu xin chuyển lấy đơn vị mua làm mặc định | `04-tao-phieu.js` |
| N4 | Hai đường cùng ghi sổ một lần giao: Kho soạn hàng và bên nhận bấm Đã nhận hàng | `lan_nhan.nhan_theo_phieu`, `xuat_kho.luu_dieu_chuyen` |
| N5 | **Đang gây sai tồn.** Kho giao nhiều hơn số xin thì `chia_theo_yeu_cau` tách một món thành hai dòng. Màn xác nhận đếm gom số nhận theo mã (`doc_so_nhan`), dòng sau đè dòng trước, nên bên nhận bấm đủ vẫn thành Nhận thiếu và máy tự lập phiếu trả. Chạy phép thuần với hai dòng 200 và 50, nhận đủ cả hai: ra thiếu 150 | `nhan_dieu_chuyen._xac_nhan_trong_khoa` |
| N6 | Nhận thiếu thì phiếu trả không nối phiếu xin, nên phiếu xin vẫn tính là đã giao đủ, phần thiếu không ai giao bù | `nhan_dieu_chuyen._lap_phieu_tra_thieu` |
| N7 | Danh sách phiếu xin cho Kho chọn chỉ lấy 30 phiếu mới nhất, phiếu cũ không hiện | `xuat_kho.yeu_cau_cho_chuyen` |
| N8 | Lập phiếu chuyển không có mã lần gửi: mạng rớt, bấm lại là hai phiếu. `lan_nhan` đã có cách chống, đường Kho dùng hằng ngày thì chưa | `xuat_kho.luu_dieu_chuyen` |
| N9 | Việc "Hàng đã chuyển, chờ bạn xác nhận nhận" lấy theo phiếu xin (`per_ordered`), không theo phiếu chuyển chưa xác nhận | `viec_can_lam` |

N5 đo trên site, từ 17/12 tới 25/12: 6 phiếu trả lập nhầm, tổng 234 bánh bị trả về kho bếp trên sổ trong khi dòng dư cho thấy cửa hàng để nguyên số nhận đủ. Thêm 2 phiếu báo thiếu oan nhưng chưa lập phiếu trả.

## Phương án

**0. Chữa N5 trước, tách PR nhỏ.** Đếm nhận theo từng dòng hoặc theo tổng của mã rồi phân lại vào dòng; màn nhận gộp một món một hàng. Phần nối tự động ở mục 4 sẽ sinh nhiều dòng tách hơn nên mục 0 là điều kiện của mục 4.

**1. Phiếu xin hiện đúng số.** Một hàm máy chủ trả từng món: xin, đã chuyển, còn thiếu, đơn vị kho kèm quy đổi, các phiếu chuyển liên quan. Mọi màn đọc hàm này, không nơi nào tự trừ.

**2. Một nơi ghi sổ.** Bỏ nút "Đã nhận hàng" trên phiếu xin. Bên nhận đếm ở "Hàng chuyển về kho tôi", mở thẳng từ phiếu xin. Lần nhận còn chờ trong máy người dùng vẫn phải tra lại được sau khi bỏ nút.

**3. Đơn vị.** Phiếu xin chuyển mặc định đơn vị kho. Số vượt xa tồn hoặc mức chuyển thường ngày thì nhắc, có nút đổi đơn vị.

**4. Máy tự nối phiếu.** Kho lập phiếu chuyển không chọn phiếu xin: máy khớp cùng món, cùng kho xuất, cùng kho nhận, phiếu cần sớm nhất trước, giữ khoá dòng. Không nối phiếu quá cũ. Phiếu giao một phần vẫn nằm trong việc của Kho khi Kho còn hàng.

**5. Tìm đúng kho.** Kho được xin hết hàng thì máy chỉ kho đang có, soạn sẵn phiếu nháp. Không đâu có thì đưa Gom yêu cầu mua hoặc báo bếp. Phần còn thiếu chỉ được tính một lần giữa phiếu xin chuyển, tồn tối thiểu và yêu cầu mua.

**6. Phiếu xin lặp.** Món đang chờ mà xin lại thì báo và cho gộp.

**7. Nhận thiếu thì phiếu xin mở lại phần thiếu** (N6), để Kho giao bù mà cửa hàng không phải xin lại.

**8. Chống gửi hai lần cho đường Kho** (N8), dùng lại cách của `lan_nhan`.

**9. Chia hàng khi nhiều phiếu cùng xin.** Khi soạn, hiện số các phiếu khác đang chờ cùng món; máy gợi ý chia theo ngày cần, người soạn quyết.

**10. Vòng đời phiếu xin.** Người xin thu lại hoặc giảm số được khi Kho chưa giao; Kho báo "không giao phần này" kèm lý do và người xin nhận tin; phiếu quá hạn máy hỏi người xin còn cần không. Danh sách không cắt 30 (N7).

**Trước khi bật lại bộ lọc N2:** xử 79 phiếu đang mở. Đóng phiếu là đổi trạng thái, không đụng sổ kho, nhưng chỉ làm sau khi anh Việt duyệt danh sách. Riêng dòng xin nhầm đơn vị phải ngoài số cần mua.

## Câu hỏi cho Codex

1. N5 có đúng không, còn đường nào khác gom theo mã làm mất dòng?
2. Mục 7: nối phiếu trả vào phiếu xin bằng cách nào mà không hỏng `update_completed_qty` và trạng thái của ERPNext? Hay để phần giao bù thành số tính riêng?
3. Mục 4: khớp sai phiếu thì gỡ thế nào? Rủi ro khoá chéo với `kho_san_xuat.gui_xin_kho_tong`, `dong_phieu_cu`?
4. Mục 5: chỗ nào có nguy cơ tính nhu cầu hai lần?
5. Còn lỗ hổng nào ngoài mười mục trên? Nên chia mấy PR, thứ tự nào?
