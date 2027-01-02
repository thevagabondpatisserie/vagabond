# Đề xuất: mua hàng ít thao tác hơn nữa (bàn với Codex, 24/12/2026)

Tài liệu để bàn. Chưa có mã, chưa phải luật đã chốt.

## Mục tiêu

Anh Việt, 24/12/2026: giảm thao tác của con người và nhầm lẫn tới mức thấp nhất trong khâu mua hàng, giải phóng bếp khỏi việc đặt hàng, giữ tồn kho trong một mức tiền.

## Đã có hoặc đang làm, không đề xuất lại

- Xin mua chỉ hiện một mã chung mỗi loại, thấy tồn Kho tổng, hãng được mua (PR 993, đã merge).
- Tồn tối thiểu Kho tổng tự tính, trần tiền, hệ thống soạn, Thu mua chốt, một màn Gom yêu cầu mua (PR 997, đang rà).
- Kế hoạch mua hàng cho bánh theo mùa từ số dự bán (`ke_hoach_mua.py`); kế hoạch sản xuất ngày (`ke_hoach_sx.py`).
- Nhắc khi đơn cũ quá hẹn chưa giao (`don_mua_cho.py`, chỉ nhắc, không chặn); một nguồn giá mua (`gia_mua.py`).
- Tự gửi phiếu xin chuyển nguyên liệu theo kế hoạch sản xuất lúc 00:15 (`viec_tu_dong.lam_chuyen_nvl`, `ke_hoach_sx.xin_chuyen_nvl`). Xem ý 1: đường này đang không ra phiếu.

## Chỗ con người còn phải làm sau PR 997, và ý của Claude

1. **Tự chuyển nguyên liệu cho bếp đã có mà không chạy được.** Đọc hệ thống thật 24/12: đường 00:15 đang bật nhưng chưa ra phiếu nào dùng được, kho phần lớn chuyển hàng không theo phiếu xin. Ba lỗi nối nhau, mỗi lỗi làm hỏng cả bảng thay vì một dòng: kho nhận trùng Kho tổng; một dòng số lượng 0 làm phiếu không gửi được; một món thiếu hệ số quy đổi làm `_nap_nvl` bỏ trống toàn bộ bảng nguyên liệu. Ý: sửa đường đang có trước. Dòng hỏng thì để riêng và báo đúng người, dòng tốt vẫn đi. Tồn tối thiểu cho kho bếp chỉ thêm sau, cho món ngoài kế hoạch sản xuất, và trừ phần kế hoạch đã xin.
2. **Thu mua vẫn bấm chốt từng nhà cung cấp mỗi ngày.** Ý: đơn nào mọi món đều quen, một nhà cung cấp, giá không đổi quá vài phần trăm so với lần trước, tổng tiền dưới một mức anh Việt đặt, trong trần, không có đơn cũ quá hẹn của món đó, thì hệ thống tự chốt; Thu mua chỉ xem đơn lệch. Đây là chính sách mới, phải có anh Việt duyệt mức tiền và cách dừng.
3. **Chưa tính bánh khách đã đặt trước.** Ý (sửa theo góp ý của Codex): bù trừ ở cấp bánh, theo món và ngày, rồi mới nhân công thức. Yêu cầu sản xuất là nguồn chính; đơn đặt trước chỉ thêm phần chưa vào yêu cầu sản xuất (`don_ve_erp.goi_y_cho`). Nhu cầu ngoài mức bán thường ngày thì cộng, không lấy số lớn hơn.
4. **Lịch và mức đặt tối thiểu của nhà cung cấp nằm trong đầu Thu mua.** Ý: rút từ đơn cũ ra ngày hay giao và mức tiền hay đặt, hệ thống gom món sắp hết trong vài ngày tới vào cùng chuyến. Có cần ô khai tay không, hay suy ra là đủ?
5. **Hỏi nhà cung cấp có giao không, giao ngày nào.** Ý: gửi đơn kèm link để nhà cung cấp bấm Nhận đơn, chọn ngày giao, báo thiếu món. Dùng lại cách đăng nhập và cổng nhà cung cấp đang có.
6. **Số tồn sai thì mọi gợi ý đều sai.** Ý: hệ thống chỉ ra vài món mỗi ngày có dấu hiệu lệch (tồn âm, xuất nhiều hơn nhập, lâu không có dòng kho mà vẫn xin mua) để kiểm đúng món đó.
7. **Hàng nằm lâu ăn hết trần tiền.** Ý: tách trần thành phần hàng quay nhanh và phần nằm lâu, hoặc nhắc dùng hết món nằm lâu trước khi mua món thay được.

Thứ tự Claude nghiêng về: 1, 3, 2, 5, 4, 6, 7. Điểm 2 chỉ làm sau khi danh sách của PR 997 chạy đúng ít nhất hai tuần.

## Câu hỏi cho Codex

1. Trong bảy ý, ý nào bỏ được nhiều thao tác nhất, ý nào nên bỏ hẳn, vì sao? Đối chiếu với mã đang có, chỉ rõ tệp.
2. Còn thao tác nào trong đường xin mua, gom, đơn mua, nhận hàng, nối hoá đơn mà bảy ý trên chưa thấy?
3. Ý 1: dùng chung một phép tính cho Kho tổng và kho bếp có bị vòng lặp không (bếp thiếu kéo Kho tổng thiếu, rồi mua dư)? Cách chặn?
4. Ý 2: điều kiện tối thiểu nào để tự chốt đơn mà không mở đường mua sai, và ERPNext có sẵn gì nên dùng thay vì tự viết (Reorder, Material Request Plan, Supplier Quotation, Blanket Order)?
5. Ý 3: cách tránh đếm hai lần giữa đơn đặt trước và mức dùng thường ngày?
6. Phần mềm lớn (SAP, Odoo, NetSuite) xử lý các chỗ này thế nào mà hợp với tiệm nhỏ, không thêm ô khai tay?

Xin trả lời theo từng số, nêu một phương án khuyên chọn. Không cần viết mã.
