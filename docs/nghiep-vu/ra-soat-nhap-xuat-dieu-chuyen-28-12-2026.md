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

**X3. Gửi hai lần thành hai phiếu.** Chỉ `lan_nhan` có mã chống trùng. `luu_dieu_chuyen`, `luu_xuat_huy`, `xuat_noi_bo.luu`, `xuat_ban.luu`, `tra_ncc.luu`, `nhan_hang.tao_phieu` (khi nhận một phần) đều tạo phiếu mới nếu gửi lại sau khi rớt mạng. Từ 01/09: 8 cặp phiếu chuyển giống hệt trong vòng 5 phút, 2 cặp cách nhau 1 giây. `tiec.xuat_nvl` (xuất nguyên liệu cho tiệc) cũng vậy. Hướng: một mã lần gửi dùng chung cho cả bảy cửa, cùng cách của `lan_nhan`. Lúc làm phải quét lại mọi chỗ `submit()` phiếu kho, phiếu nhập, phiếu giao, không dựa vào danh sách này.

**X4. Kiểm kê xong vẫn trừ bù cho hoá đơn bán trước lúc kiểm.** `tru_kho_bu.tru_bu` tính phần thiếu bằng số bán trừ số đã trừ, không xét kiểm kê. Số đếm đã phản ánh hàng bán đi, nên hàng về sau bị trừ thêm lần nữa. Sau phiếu điều chỉnh gần nhất còn 97 lượt hoá đơn, 160 cái đang chờ đúng món, đúng kho; chưa có dòng nào bị trừ. Hướng: phần thiếu của món đã có kiểm kê (đã ghi sổ, còn hiệu lực, cùng kho, sau giờ bán) thì coi là đã nằm trong kiểm kê, ghi rõ lý do, không trừ. Phải gồm cả đường hoá đơn tự trừ kho: hoá đơn đổi ngày (`ban_hang._doi_ngay_ban_nhap`) ghi sổ sau kiểm kê thì `hach_toan_kho.ban_chuan_bi` bật trừ kho ngay trên hoá đơn. So bằng ngày bán gốc (`vgb_ngay_ban` nếu có), không bằng ngày ghi sổ. Câu cần soi: giá vốn của phần này đang nằm ở tài khoản chênh lệch kiểm kê chứ không ở 632 của hoá đơn.

**X5. Đơn mua đã đóng hoặc huỷ vẫn để lại phiếu nhập nháp.** 45 phiếu nhập nháp, 14 phiếu thuộc đơn đã đóng hoặc huỷ, nằm trong danh sách chờ nhận của Kho. `nhan_hang.dong_phan_con_lai` không đụng tới phiếu nháp. Hướng: xét theo từng dòng. Dòng của đơn đã đóng, huỷ thì không còn chờ nhận; cả phiếu chỉ bị đánh dấu huỷ khi mọi dòng đều như vậy, kèm lý do riêng "đơn đã đóng". Mở lại đơn chỉ khôi phục phiếu mang đúng lý do đó, không đụng phiếu do người bỏ.

**X6. Phiếu chuyển lập trên Desk để trống kho ở đầu phiếu.** 7 phiếu từ 01/10. `_chan_khong_phai_kho_nhan` chỉ đọc `to_warehouse` ở đầu phiếu nên kho nhận không xác nhận được, trong khi danh sách vẫn hiện vì đọc theo dòng. Hướng: đầu phiếu trống mà mọi dòng cùng một kho thì điền từ dòng lúc lưu. Bảy phiếu cũ đã ghi sổ không sửa: một hàm đọc kho nhận, đầu phiếu trống thì lấy kho duy nhất trên các dòng, dùng chung cho kiểm quyền và lập phiếu trả. Các dòng về nhiều kho thì giữ như nay và báo rõ, không chọn thay.

**X7. Phiếu xuất huỷ ghi vào 6328, sổ tay ghi 632.** `_tk_chi_phi` tìm bằng `startswith("632")` nên bắt nhầm 6328 tuỳ thứ tự trả về; `chon_tai_khoan` (khớp chính xác) đã có nhưng đường này chưa dùng. 14 phiếu, 38,9 triệu, đều vào 6328. Kế toán chốt một tài khoản rồi mã khai thẳng số đó.

## B. Sẽ sai khi dùng tới

**X8. Máy tự ghi sản xuất ban đêm cộng với đếm kho giữa ngày.** Từ 01/01/2027 máy ghi sản xuất lúc 23:35, trừ nguyên liệu cho cả ngày. Phiếu Đếm hôm nay vào sổ ngay lúc chốt. Bếp đếm lúc 14 giờ thì phần nguyên liệu dùng trước 14 giờ đã nằm trong số đếm, đêm lại bị trừ lần nữa. Đếm đầu ca cũng chưa đủ: sản xuất tồn đọng từ hôm trước ghi sau lần đếm vẫn trừ lần nữa. Hướng: máy tách phần sản xuất trước và sau mốc đếm rồi đặt phiếu đúng phía của mốc đó. Phần này làm ở PR #1167, không làm ở đây.

**X9. Trả hàng nhà cung cấp khi phiếu nhập có một món hai dòng.** `luu` và `dong_cua_phieu` gom theo mã: số còn trả được lấy theo dòng cuối, hai dòng gửi lên không cộng lại trước khi so, và cùng nối vào dòng đầu của phiếu gốc. Hai dòng khác đơn vị thì cộng lẫn đơn vị. Không khoá phiếu gốc trước khi đọc số đã trả. 4 phiếu nhập từ 01/10 có món hai dòng; chưa có phiếu trả nào còn hiệu lực. Hướng: tính theo từng dòng phiếu nhập, theo đơn vị kho, dưới khoá.

**X10. Xuất bán sỉ không nối đơn thì hoá đơn trừ kho lần nữa.** Câu nhắc trên màn viết từ khi hoá đơn chưa trừ kho. Từ v542 hoá đơn bán tự trừ kho trừ khi dòng có nối phiếu giao. Màn Đơn sỉ web nối đúng; màn Xuất bán sỉ thì không. Chưa có phiếu nào. Hướng: màn này lập luôn hoá đơn từ phiếu giao, hoặc bỏ màn vì đã có Đơn sỉ web. Anh Việt chọn.

**X11. Màn Xuất huỷ ghi sổ được phiếu xuất dùng nội bộ và phiếu phục vụ bán.** `ghi_so_xuat_huy` chỉ kiểm loại Material Issue. Phiếu đưa công cụ vào dùng ghi qua đường này không dựng Bảng kê 242 ngay.

**X12. Hai dòng cùng món trên một phiếu xuất.** `_chan_qua_ton` so từng dòng với tồn, không cộng dòng cùng món, nên phiếu nháp qua được rồi kẹt lúc ghi sổ.

**X13. Cắt trước, lọc sau ở các danh sách việc khác.** `viec_can_lam._viec_nhap_kho` cắt 60 phiếu rồi mới lọc theo kho. Hiện 45 phiếu nên chưa rơi dòng nào.

**X14. Phiếu huỷ mang ngày ghi sổ, không mang ngày bỏ hàng.** Hàng bỏ tháng 10, 11 (72 phiếu) mà ghi sổ tháng này thì hao hụt dồn vào tháng này. Không ghi lùi ngày; giữ ngày lập phiếu trên báo cáo hao hụt.

**X15. Phần giao theo yêu cầu sản xuất không trừ phiếu trả.** `chuyen_nhanh._da_giao` cộng mọi phiếu chuyển nối dòng, không bớt phần đã trả. Cùng loại với chốt 7 của bản đề xuất, phải dùng chung một hàm.

**X16. Duyệt phần giao dư sau khi đã kiểm kê.** Đặt 10 giao 12: phiếu đầu nhập 10, phần dư 2 nằm trong kho chờ Thu mua. Kiểm kê đếm ra 12 và vào sổ 12. Thu mua duyệt sau đó, `nhan_du._nhap_kho` nhập thêm 2 theo ngày duyệt, sổ thành 14. Site 28/12: chưa có đơn giao dư nào. Hướng: theo quy tắc mốc đếm ở dưới.

**X17. Trả hàng nhà cung cấp sau khi đã có hoá đơn mua.** `tra_ncc.luu` chỉ lập phiếu nhập trả lại. Hoá đơn mua đã ghi sổ thì công nợ vẫn nguyên, trái với lời ở đầu tệp. Chưa có phiếu trả nào. Hướng: máy soạn sẵn hoá đơn điều chỉnh giảm bản nháp nối đúng hoá đơn gốc và phiếu trả, kế toán xem rồi ghi sổ; màn nói rõ công nợ chưa giảm cho tới lúc đó. Phiếu nhập chưa có hoá đơn thì giữ như nay.

### Một quy tắc cho cả X1, X4, X8, X16: mốc đếm

Bốn điểm này là một lỗi: chứng từ vào sổ sau lần đếm, trong khi hàng đã vào hoặc đã ra trước lần đếm. Làm một hàm chung trả mốc đếm gần nhất của từng món ở từng kho, mọi đường ghi sổ muộn đều hỏi hàm này:

| Đường ghi sổ muộn | Lúc hàng thật sự di chuyển |
|---|---|
| Phiếu xuất huỷ chờ ghi sổ | lúc lập phiếu |
| Trừ bù và hoá đơn tự trừ kho | ngày bán gốc |
| Máy ghi sản xuất ban đêm (#1167) | ngày làm bánh |
| Duyệt phần giao dư | lúc nhận chuyến hàng |
| Phiếu nhập nháp ghi sổ sau | lúc hàng thật sự vào kho. Không lấy lúc soạn nháp (có thể trước khi hàng về), cũng không lấy lúc bấm nhận (có thể sau khi đã đếm) |
| Phiếu tự trả phần nhận thiếu | kho nhận: lúc hàng tới. Kho đi: lúc lập phiếu chuyển, vì phần thiếu có thể chưa từng rời kho |

**Cách tính, xét riêng từng kho và từng món.** Có ba giờ: giờ ghi sổ, giờ hàng thật sự đi hoặc về, giờ đếm gần nhất. Sau lần đếm, mỗi lượng hàng chỉ được tính đúng một lần:

| Ghi sổ | Hàng đi, về | Việc phải làm |
|---|---|---|
| trước lần đếm | trước lần đếm | không làm gì: số đếm đã đúng |
| sau lần đếm | sau lần đếm | ghi sổ bình thường |
| sau lần đếm | trước lần đếm | không đổi tồn thêm: số đếm đã gồm |
| trước lần đếm | sau lần đếm | ghi bù đúng lượng thật đi, về: lần đếm đã xoá phần ghi trước |

Dòng cuối là hàng đang đi trên đường: 08:00 phiếu chuyển 10 ghi sổ, 09:00 kho nhận đếm ra 0 vì hàng chưa tới, 10:00 nhận 8 thì tồn phải là 8, nhận đủ 10 thì phải là 10. Máy nêu phiếu này cho thủ kho bấm một lần để ghi bù, không tự lập phiếu trả 2.

Phần thiếu ở kho đi: giao 10 mà chỉ 8 rời kho, đếm sau giờ lập phiếu ra 12 thì giữ 12, không cộng lại 2. Kho đi chưa đếm lại thì cộng lại 2. Phần thất lạc trên đường, hoặc sau này mới tìm thấy, là việc đối chiếu của thủ kho.

**Đọc lần đếm từ đâu.** Từ Phiếu kiểm kê đã ghi sổ (các dòng đã đếm), không chỉ từ Stock Reconciliation: món đếm khớp sổ thì ERPNext bỏ dòng đó khỏi Stock Reconciliation, nhưng vẫn là đã đếm.

**Khi không biết giờ hàng về (nhập mua).** Không dựa vào giờ soạn nháp, cũng không suy từ chênh lệch của lần đếm: sổ 100, thực còn 80, nhập 10 chưa ghi mà đếm ra 90 thì lần đếm vẫn báo thiếu dù đã gồm 10 món đó. Có món nào trên phiếu được đếm từ ngày đặt đơn tới lúc bấm nhận thì màn nhận hỏi một câu: "Hàng về lúc nào?", các nút là khoảng giữa những lần đếm, ví dụ Trước 09:00, Từ 09:00 tới 11:00, Sau 11:00. Máy so khoảng đó với lần đếm của từng món ở từng kho, không áp một kết quả cho cả phiếu. Chưa trả lời thì vẫn nhận được hàng, phiếu vào việc chờ đối chiếu. Không có lần đếm nào trong khoảng đó thì không hỏi.

Ca kiểm bench phải có đủ, kèm đối chiếu sổ cái và gửi lại lần hai:
- phiếu trả thiếu: chỉ kho nhận đã đếm, chỉ kho đi đã đếm, cả hai, không kho nào;
- đếm lúc hàng đang đi: nhận 8 ra tồn 8, nhận đủ 10 ra tồn 10, kho đi xét riêng;
- hàng về 09:00, đếm 10:00 đã gồm, bấm nhận 11:00: tồn không cộng thêm, kể cả khi soạn nháp sau lần đếm;
- đếm 10:00, hàng về 10:30, bấm nhận 11:00: tồn cộng đủ;
- sổ 100, thực còn 80, nhập 10 chưa ghi, đếm 90: hàng về trước lần đếm thì giữ 90, về sau thì thành 100; thử cả nhận một phần, đối chiếu tồn, giá trị kho và công nợ;
- món A đếm 09:00 còn 5, chuyến giao 10 A và 10 B lúc 10:00, món B đếm 11:00 được 15 khớp sổ nên không có dòng điều chỉnh, bấm nhận 12:00: A cộng 10, B không cộng, cả hai còn 15.

Hàng di chuyển trước mốc đếm thì số lượng tồn không được đổi thêm. Phần tiền (giá vốn, công nợ nhà cung cấp) vẫn phải ghi đúng, và cách ghi phải có ca bench đối chiếu sổ cái trước khi dùng. Cùng ngày với lần đếm thì so theo giờ; chứng từ không có giờ thì máy nêu ra để người xem, không tự đoán.

## C. Đã soi, không thấy lỗi

- Nhận theo đơn và nhận phiếu nháp: khoá đơn mua rồi mới đọc số đã nhận, dư quá dung sai tách đơn chờ Thu mua.
- Ghi sổ kiểm kê: đọc dưới khoá, gửi lại trả phiếu cũ.
- Tồn âm: 0 mã. Hàng còn tồn mà giá vốn bằng 0: 0 mã.
- Phiếu trả phần thiếu còn sống trong khi phiếu gốc đã huỷ: 0.

## Đề nghị thứ tự

1. v1171: X1 (phần hiển thị), X2.
2. PR lớn, phần nền: X3, X4, X5, X6, X9, X11, X12, X13, X15, X16, X17.
3. Trước 01/01/2027: X8, ở PR #1167.
4. Chờ chọn: X1 (125 phiếu, ai ghi sổ), X7, X10.

## Codex soi (28/12/2026)

Năm góp ý, đã đối chiếu với mã, đều đúng và đã đưa vào X3, X4, X5, X6, X8. Vòng 2 thêm X16, X17. Vòng 3 sửa bảng mốc đếm: giờ nhận thật của phiếu nhập nháp, và phiếu tự trả phần thiếu xét riêng từng kho. Tất cả đã đối chiếu với mã và đều đúng. Bản rà QA thêm hai ca phản ví dụ về giờ bấm nhận và mốc của kho đi, đã đưa vào bảng.
