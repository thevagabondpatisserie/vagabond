# Quy tắc nghiệp vụ đã chốt

<!-- Chuyển nguyên văn ngày 22/11/2026 (PR luật gọn), từ AGENTS.md dòng 377 tới 446. Luật gốc: [AGENTS.md](/AGENTS.md). -->

## 4. Các quy tắc nghiệp vụ đã chốt

- **QT-19. Máy chủ chốt số.** Mọi con số tiền và số lượng đều tính lại ở
  máy chủ. Màn hình chỉ hiển thị, không được là nguồn của sự thật.
- **QT-20. Không xoá vĩnh viễn.** Huỷ mềm, đóng, gỡ liên kết - giữ nguyên
  vết để tra lại. Không `delete_doc` trên dữ liệu nghiệp vụ.
- **QT-24. Câu báo lỗi phải nói việc làm tiếp.** "Không đủ hàng" là câu
  hỏng. "Kho Pastry còn thiếu 78 Gram men tươi, kho Baker đang còn 13.000,
  anh chị chuyển kho rồi bấm lại" mới là câu đạt.
- **QT-28. Kiểm tên trước khi đặt tiền tố mới.**
- **QT-31. Chọn từ danh mục thì phải là Ô CHỌN, không được là ô gõ.**
  Tên gọi trong phiên làm việc: `SKILL_BANK_ROUTING`. Anh Việt chốt
  23/08/2026, sau khi cùng một lỗi quay lại lần thứ hai.

  Mọi trường mà giá trị hợp lệ đến từ một danh mục có sẵn - ngân hàng,
  nhà cung cấp, kho, tài khoản sổ cái, loại chứng từ - đều phải là ô chọn
  có tìm nhanh, trỏ thẳng vào danh mục đó. **Tuyệt đối không dùng ô nhập
  tự do.** Ô gõ tự do sinh ra rác trong cơ sở dữ liệu và làm hỏng đồng bộ.

  Riêng ngân hàng thì danh mục là 581 dòng Napas trong
  `vagabond/du_lieu/napas.json`, một nguồn duy nhất. Màn hình gọi
  `nhChon()`, máy chủ gọi `ngan_hang.chuan_hoa_hoac_bao()` ngay trước khi
  ghi vào bất kỳ ô `Link -> Bank` nào.

  Vì sao phải chặn ở CẢ HAI tầng chứ không chỉ sửa giao diện: sửa giao
  diện là hết lỗi hôm nay, nhưng một màn khác mai mốt lại dựng một ô
  `Data` là lỗi quay lại y nguyên. Đã quay lại đúng như vậy hai lần:
  17/08/2026 gõ "MB", 22/08/2026 gõ "VietinBank", cùng một câu báo lỗi
  "Không tìm thấy Ngan hang". Tầng máy chủ mới là tầng giữ được dữ liệu
  sạch, vì nó đúng kể cả khi một phiên khác viết lại màn hình.

  Ca kiểm `thu_dinh_tuyen_ngan_hang.py` soi mã nguồn `bep/` và sẽ đỏ nếu
  có ai dựng lại một ô nhập tự do cho ngân hàng.
- **Không dùng AI hay công cụ tự động đọc tệp của khách để ghi đè số liệu
  xuống cơ sở dữ liệu.** Đọc để trình ra cho người xác nhận thì được.
- **Người mua không có mã số thuế Việt Nam (anh Việt chốt 08/10/2026, #456).**
  Công đoàn, trường, hội và khách nước ngoài xuất hoá đơn được mà không cần
  MST: màn Chi tiết đơn Sales có nút "Không có MST Việt Nam", bắt buộc tên và
  địa chỉ ghi đúng như khách đưa. Mã số thuế nước ngoài (nếu có) ghi kèm sau
  tên dạng `TÊN (MST nước ngoài: X)`, không ghi vào ô MST. Máy chủ `luu_xhd`
  vốn đã nhận tên không MST; tờ m-invoice đi vào `inv_buyerDisplayName`, ô
  mã số thuế để trống. Nút "Công ty / HKD" vẫn bắt buộc MST 10/12/13 số.
- **Mã số thuế không bắt buộc ở mọi cửa nhập (anh Việt chốt 27/12/2026).** "Có những trường hợp
  công ty nhưng không có mã số thuế, hoặc là các cơ quan của nhà nước, nên phần này cũng không cần
  bắt buộc." Thẻ Tạo đơn, sửa đơn, quầy, web, link khách tự điền: để trống thì qua, gõ dở mã thì
  nhắc. Không có mã thì cần tên; khách tự điền thì cần cả địa chỉ. Một nguồn: `hoa_don_vat.doc_mst`.
- **Hoá đơn điện tử đã gửi cơ quan thuế là vùng cấm.** Không tự động sửa,
  không tự động huỷ, không tự động gửi lại. Rất khó sửa chữa.
- **Trang Vagabond Settings: Desk và app luôn đủ cả hai (anh Việt 04/10/2026).**
  *"Mỗi lần em thêm gì trong trang này thì phải thêm cả trên bản desk và bản
  app."* Màn app "Cài đặt lõi và API" (`bep/51-cai-dat-loi.js`) KHÔNG giữ danh
  sách ô: máy chủ (`vagabond/cai_dat_loi.py`) đọc cấu trúc doctype, gồm cả
  Custom Field, rồi gửi xuống. Thêm ô vào trang (JSON hoặc TRUONG_MOI) là app
  tự có, nhưng phải tự kiểm ba việc:
  1. Ô kiểu mới mà `ep_kieu` chưa biết thì app không sửa được: thêm nhánh và ca kiểm.
  2. Ô cần hộp chọn riêng (như ngân hàng, nhóm Zalo) thì làm cả hai bên; phần
     dùng chung (nhãn, giải thích, chip tình trạng, tóm tắt, tìm) đặt trong
     `public/js/cai_dat_loi_chung.js`, không chép sang từng bên.
  3. Ô chỉ đọc trên Desk mà app phải ghi được thì khai trong
     `GHI_QUA_HOP_CHON` / `GHI_QUA_HOP_CHON_TRANG`, đừng bỏ read_only.
  Khoá bí mật không bao giờ gửi xuống máy. Ca chốt: `thu_cai_dat_loi_570.py`
  (app phủ đủ mọi ô Desk, đúng tab, đúng mục) và `hanh_vi/cai_dat_loi_570.js`.
- **Bộ phận lấy từ Nhân sự, một nguồn (anh Việt 17/12/2026).**
  *"Em phải lấy bộ phận theo những bộ phận đã khai trong phân hệ nhân sự. Đây
  là cái phải ghi vào memory lõi bởi vì sẽ dùng rất nhiều nơi."* Mọi màn có ô
  bộ phận (bảo trì thiết bị, và các màn mới) đọc Department qua
  `bo_phan_chung.py`, không tự liệt kê bộ phận. Tin Zalo theo bộ phận đi theo ô
  "Nhóm Zalo nhận tin" trên Department (Bếp, Bán hàng, Kho), để trống thì đoán
  theo tên. Ca chốt: `thu_bao_tri_tem_889.py`.
- **Ưu đãi trên website: ERP là nguồn duy nhất (anh Việt 09/10/2026).**
  *"Anh muốn erp là nguồn duy nhất, các nơi khác chỉ việc đồng bộ theo thôi."*
  Ưu đãi tạo, sửa, bật tắt trong Chương trình khuyến mãi (mục Website). Trang
  khách đọc thẳng từ đó; màn biên tập web chỉ XEM, máy chủ chặn ghi khối
  ưu đãi gõ tay. Đặt bánh trên web dùng CHUNG `khuyen_mai.tinh` của quầy, không
  viết bộ tính riêng. Luật "dùng được trên web" có hai bản (`ly_do_khong_web`
  ở Python và `kmLyDoWeb` ở app) và ca chốt đối chiếu hai bản trên cùng bảng
  ca; sửa một bên phải sửa bên kia. Mã dùng một lần phải giữ (khoá hàng, đặt
  Đã dùng) TRƯỚC khi gửi Pancake. Ca chốt: `thu_uu_dai_web_589.py`.

- **QT-32. Công thức chỉ gồm nguyên liệu và bán thành phẩm (LUẬT LÕI).** Anh Việt
  chốt 19/12/2026 sau khi phiếu Đề xuất công thức đọc sổ "Kem Gạo Rang" gợi ý
  Cây đánh trứng cho dòng "Whip", Túi đá gel cho dòng "Gel" ("chết tiền").

  - Mọi chỗ máy gợi ý hay cho chọn mã cho một dòng công thức chỉ lấy mã thuộc
    nhóm Nguyên vật liệu Thô, Nguyên vật liệu Sonneto, Bán thành phẩm Bánh, Bán
    thành phẩm Nước, Nhân bán thành phẩm và nhóm con của chúng. Không bao giờ
    công cụ dụng cụ, tài sản cố định, văn phòng phẩm, dịch vụ.
  - Bao bì (hộp, đế) chỉ được ở dòng thành phần của bánh thành phẩm, không bao
    giờ trong công thức con (nhân, kem, cốt, sốt).
  - Lọc ở MÁY CHỦ (câu tìm mã theo cây nhóm), không chỉ ở màn. Một nguồn:
    `de_xuat_cong_thuc.NHOM_NL_CONG_THUC`, `NHOM_BAO_BI`, màn dùng `dxNhomChon()`.
    Ca chốt: `thu_goi_y_nguyen_lieu_916` (khung và bench).
  - Ngoại lệ duy nhất (anh Việt chọn trên thẻ 26/12/2026, v1073): công thức của hộp
    bánh theo mùa ghi được đúng các bánh con đã khai ở Định mức của hộp đó. Bánh
    khác vẫn bị chặn. Bánh con trừ bằng chính cái bánh ở kho nhập hộp, không phân
    rã ra nguyên liệu. Một nguồn: `hop_qua.banh_con_theo_hop`. Ca chốt:
    `thu_cong_thuc_hop_1073` (khung và bench).
  - Chữ viết tắt của Bếp (Whip là whipping cream, Gel là gel mass tức gelatin 1 : 5 nước, White C, Mas)
    đổi sang tên đầy đủ trước khi tìm, chỉ khi cả tên viết là chữ tắt. Một nguồn là
    màn Ký hiệu viết tắt của Bếp (bảng `Vagabond Ky Hieu Bep` cộng chữ có sẵn
    `VIET_TAT`, `vagabond/ky_hieu_bep.py`): Bếp thêm được; gửi phiếu thì máy ghi mã
    Bếp đã chọn (Máy nhớ); dòng sai thì Tắt, không xoá.
  - Nguyên liệu không có hoá đơn hay phiếu nhập mua trong 180 ngày không lên chip
    gợi ý (`uu_tien_mua`, anh Việt 19/12: chocolate hay đứt hàng); bán thành phẩm luôn giữ.
  - Thêm màn mới có chọn nguyên liệu cho công thức thì dùng đúng nguồn trên.

- **QT-33. Chấm công chỉ dùng Wifi tiệm.** Anh Việt 23/12/2026: "Chỉ cho phép sử dụng Wi-Fi
  ở cửa hàng thôi". Dùng 4G hay mạng khác thì lượt chờ quản lý duyệt, dù định vị đang ở tiệm;
  định vị chỉ là bằng chứng cho người duyệt. Hệ thống tự duyệt lượt đủ bằng chứng
  (`vagabond/tu_duyet_cham.py`), không tự thêm mạng mới vào danh sách Wifi của điểm làm.
  - Ngoại lệ 24/12/2026 (anh Việt: "phải xử lý thêm phần chấm công bằng 4G", v1022): bộ phận bật Chấm công bằng 4G
    (nhân viên giao hàng) thì Ra ca, nghỉ, vào lại bằng 4G ở đâu cũng được, Vào ca bằng 4G phải có định vị ở điểm làm.
    Vẫn cần ảnh, đúng điện thoại, có định vị; thiếu thì chờ duyệt. Mạng 4G của các lượt này không bao giờ thành gợi ý
    Thêm mạng này (`cham_cong.bo_mang_4g`). Ca chốt: `thu_cham_hoi_1022`.
  - 01/01/2027, v1345: anh Việt chọn giữ cách kiểm "Wifi hoặc định vị" (một trong hai đúng là đủ), thay câu chốt chỉ Wifi ở trên.
  - 01/01/2027, v1345, anh Việt: "nhân viên giao hàng thì ra ca là ra ca thôi chứ duyệt làm gì. Giờ thì cứ tính 8 tiếng thôi, tăng ca làm gì".
    Bộ phận bật Chấm công bằng 4G: Ra ca, nghỉ ở đâu, mạng nào cũng ghi ngay, kể cả không có định vị; Vào ca vẫn phải ở điểm làm, điện thoại
    mới vẫn chờ duyệt. Ô Chỉ tính giờ trong ca của bộ phận tắt tăng ca (`cham_cong.co_tang_ca`). Bộ phận khác Ra ca ở ngoài (bán hội chợ) là
    trường hợp hiếm, vẫn chờ duyệt.

- **QT-44. Không ai mất công vì bấm lệch.** Anh Việt 24/12/2026: đừng để nhân viên phải ra ca rồi vào lại mới tính làm
  thêm; chấm công phải "nhân văn, có tình người, dễ thao tác". Anh chọn cả 4 màn, v1022:
  - Mỗi ca một lượt vào, một lượt ra. Lượt bấm khó đoán thì hỏi MỘT câu, không tự đoán, không để 0 công im lặng.
  - Ra ca rồi vào lại thì nối tiếp ca cũ (`cham_cong.ca_vua_ra`), không đẻ Ca phát sinh.
  - Nhân viên KHÔNG tự chọn lại giờ đến, giờ về (anh Việt 25/12/2026: "Chọn lại giờ về là không cho nhé", "Check out là phải check
    out đúng giờ"). Giờ công chỉ lấy từ lượt bấm. Ca thiếu một đầu là 0 công, màn báo rõ. Tăng ca vẫn phải duyệt mới có hệ số.
  - Luật chọn ca một nguồn `cham_cong.chon_ca_cham`; câu hỏi một nguồn `cham_hoi.py`.
  - Từ lúc hết ca (v1057): bấm Ra ca thì hỏi về bây giờ hay còn làm tiếp; điện thoại đã bật thông báo được nhắc riêng, mỗi giờ
    một lần, nhiều nhất 3 lần. Thông báo chỉ mở app, không tự ghi. Ra ca VẪN chụp ảnh (anh Việt chọn 25/12/2026).

  - App ngưng đúng giờ vào ca thì máy tự bù (anh Việt chọn 01/01/2027 "Máy tự bù giờ", v1349): "Ca bắt đầu đúng lúc app ngưng,
    bấm trong 10 phút sau khi app chạy lại thì tính đúng giờ. Không ai phải sửa tay." Chỉ giờ vào của ca có lịch; giờ ngưng do
    máy chủ tự ghi, không tin giờ trên điện thoại; cập nhật phiên bản cũng là app ngưng. Không tính lại ngày cũ. Một nguồn
    `app_ngung.lan_duoc_bu`; ca chốt `thu_app_ngung_1342` (khung và bench).

- **QT-34. Hoá đơn của MỌI nguồn đơn đều phải xuất hoá đơn điện tử.** Anh Việt chốt
  23/12/2026, sau khi 61 tờ gọi món QR tại bàn và đơn web đã ghi sổ mà không có hoá
  đơn điện tử vì tên nguồn không nằm trong danh sách xuất, và không chuông nào kêu.

  - Điểm bán đang bật xuất thì mọi nguồn có trên phiếu của điểm đó đều xuất. Thêm
    nguồn đơn mới trong mã thì không cần nhớ sửa danh sách: `hddt_cho_xuat.bo_sung_nguon`
    tự thêm trước mỗi lượt phát hành và trước phép đếm tờ sót.
  - Danh sách nguồn luôn đi qua `hddt_cho_xuat.du_nguon`, không chỗ nào tự ghi.
  - Đây là chính sách tự động đã duyệt cho việc PHÁT HÀNH tờ đã ghi sổ; không thêm
    đường ghi sổ mới. Điểm bán tắt, phiếu không mang nguồn, đơn nội bộ: giữ như cũ.
  - Ca chốt: `thu_moi_nguon_xuat_988` (khung), `kiem_hddt_266` (bench).
  - **Không phép kiểm nào được chặn xuất hoá đơn.** Anh Việt chốt 02/01/2027: *"tất cả các phép kiểm dù dưới hình
    thức nào không được phép chặn việc xuất hóa đơn. Cứ xuất rồi sau đấy nếu như mà có sai thì tự hủy hoặc là đi
    xuất bù. Dù sót phương thức thanh toán, sót bất cứ cái gì đều có thể xuất được hóa đơn hết"*. Đây là chính sách
    tự động đã duyệt cho đường GHI SỔ cuối ngày và đơn hôm trước (H10.5), rộng hơn dòng "không thêm đường ghi sổ" ở
    trên. Trong ngày vẫn nhắc điền cho đủ; hết ngày thì thiếu gì cũng đi, điều thiếu ghi ở `vgb_thieu_khi_ghi`, cả
    tiền nằm ở 131, không tự sinh phiếu thu. Một nguồn: `xuat_khong_chan.py`.
  - Vẫn chờ người: đơn tặng chưa duyệt (anh Việt chọn giữ bước duyệt, cùng ngày), phiếu tạm tính, đơn 0 đồng chưa
    có giá, đơn chưa có dấu Đã giao, vận đơn Không giao được, đơn có bill gợi ý trùng.
  - **Đơn cũ bị sót máy tự xử mỗi tối 21:35.** Anh Việt 02/01/2027: *"Máy xử luôn được không? Cho luồng automation vào
    đây"*. Đơn đã giao chưa có tờ thì lập, nháp cũ thì chuyển sang hôm nay, không cửa sổ ngày, không thấy tiền hay lệch
    tiền vẫn xuất, thuế 10% theo ngày xuất kể cả đơn bán năm 2026 (kế toán trưởng trả lời, anh đồng ý cùng ngày). Một
    nguồn: `soat_tu_don.viec_may`.
  - Soát sót phải đi từ ĐƠN và từ TIỀN, không đi từ tờ hoá đơn, không có cửa sổ ngày trượt: `soat_tu_don.py`.
  - Thời điểm xuất: bánh xuất lúc giao, dù đã thu tiền hay chưa; dịch vụ thu tiền trước thì xuất lúc thu, trừ đặt
    cọc bảo đảm hợp đồng (Điều 9 Nghị định 254/2026). Tiền về mà chưa giao thì để khách trả trước.
  - Ca chốt: `thu_xuat_khong_chan_1391`, `thu_soat_tu_don_1391` (khung và bench).

- **QT-35. Số ở Kiểm bánh chỉ để tham chiếu, không chặn ghi sổ và xuất hoá đơn.**
  Anh Việt chốt 23/12/2026: *"cái số bên kiểm bánh là để tham chiếu thôi vì số lượng
  làm được cũng gia giảm mà, không để số đó chặn hệ thống như vậy, luồng xuất hoá đơn
  là luồng không được chặn"*. Thay luật 18/08/2026 (chặn bán lố ở cửa ghi sổ).

  - Kiểm bánh theo mùa và Kiểm bánh theo ngày không được nối vào bước lưu, ghi sổ hay
    phát hành của hoá đơn bán. Bán lố thì màn Kiểm bánh tô đỏ và nhắc.
  - Web vẫn ngừng nhận đơn MỚI của món đã hết; đó là nhận đơn, không phải hoá đơn.
  - Ca chốt: `thu_moi_nguon_xuat_988` (khung), `kiem_hddt_266` (bench).

- **QT-36. Cùng tính chất thì một mã, hãng không đẻ ra mã mới.** Anh Việt chốt
  23/12/2026, sau khi whipping cùng tính chất có tám mã theo tám hãng.

  - Một mã dùng cho mua, kho và công thức. Hãng, quy cách của nhà cung cấp ghi ở tên
    hàng nhà cung cấp trên dòng đơn mua và phiếu nhập (`ten_hang_ncc`, v991).
  - Mã riêng chỉ khi đổi sang mã kia phải sửa công thức, khác dị ứng, khác bảo quản,
    hoặc là loại hàng khác hẳn. Khác hãng, khác quy cách không phải lý do.
  - Trùng y hệt tên với mã đang dùng thì không lưu, ở mọi cửa tạo mã kể cả Desk
    (`ma_trung.kiem_mon`, v994). Mã cũ không bị đụng tới khi sửa ô khác.
  - Tiền tố mã lấy ở ô Mã master của nhóm hàng, số thứ tự lấy ở `danh_muc._ma_moi`.
  - Mã cũ nên ngừng: lập danh sách cho anh duyệt trước, máy không tự ngừng.
  - Ca chốt: `thu_ma_trung_992` (khung và bench).
  - Màn xin mua chỉ hiện mã chung (anh Việt 24/12/2026). Mã theo hãng còn tồn hay còn đơn
    chờ nhận thì khai ô Đã gom vào mã (`Item.vgb_ma_chung`), KHÔNG bỏ tích Cho phép mua vì
    ERPNext sẽ chặn cả phiếu nhập và hoá đơn. Nối hoá đơn với phiếu nhập coi cả nhóm là một.
  - Hãng được mua ở ô Thương hiệu, tiêu chuẩn ở ô Quy cách, hiện cho Thu mua và Kho. Mua hãng
    ngoài danh sách thì CHỈ NHẮC, vẫn cho đặt (anh Việt 24/12/2026). Nguồn: `hang_duoc_mua.py`,
    ca chốt `thu_hang_duoc_mua_1017` (khung và bench).
  - Hàng thông dụng thì không gắn hãng (anh Việt 28/12/2026): đường, gel rửa tay và các
    món tương tự mua hiệu nào cũng được, ô Thương hiệu để trống, máy không nhắc hãng.
  - Dưới tên món trên đơn mua ghi riêng từng dòng Nhãn hiệu, Xuất xứ, Quy cách; bao bì ghi Quy cách,
    Chất liệu, In ấn (anh Việt duyệt ảnh 29/12/2026). Tên trên hoá đơn chỉ giữ để khớp hoá đơn, in ra khi
    chưa rõ nhãn hiệu hoặc còn thiếu hạng, phần trăm. Xuất xứ không đoán. Nguồn: `dac_diem_hang.py`,
    ca chốt `thu_dac_diem_hang_1183` (khung và bench).
  - Ba ô ghi theo từng hàng ở Gom yêu cầu mua hoặc Đơn mua hàng, không ghi ở mã hàng, vì một mã mua nhiều hãng.
    Hàng chưa có hoá đơn thì ghi lúc đặt; hai nhãn hiệu trùng một tên hoá đơn thì mỗi nhãn hiệu một lựa chọn, một dòng
    đơn mua. Riêng bao bì ghi quy cách vào mã hàng, sửa được trong app (anh Việt chọn 29/12/2026). Thiết kế:
    [de-xuat-hang-moi-va-trung-ten-29-12-2026.md](de-xuat-hang-moi-va-trung-ten-29-12-2026.md), ca chốt
    `thu_hang_moi_trung_ten_1193` (khung và bench).

- **QT-37. Mỗi loại mã một quy tắc, máy cấp số.** Anh Việt chốt 23/12/2026, duyệt bảy
  loại ngày 24/12/2026.

  - Bảy loại: thiết bị; nội thất đặt làm; khuôn khay; dụng cụ; vật tư tiêu hao; bao bì;
    văn phòng phẩm. Khuôn tên từng loại ở `quy_tac_ma.KHUON_TEN`.
  - Hãng, model, số seri, số hợp đồng, cách đóng gói không vào tên. Hãng ở ô Thương hiệu
    (nhiều hãng cách nhau dấu ;), model và quy cách ở ô Quy cách, để Thu mua mua đúng.
  - Khuôn khay phải có kích thước trong tên. Bao bì theo mùa phải có năm. Linh kiện chỉ
    lắp một máy được ghi ký hiệu.
  - Số mã do máy cấp ở mọi cửa người tạo (`quy_tac_ma.cap_so`), không lấy chữ gõ tay.
  - Loại chỉ để đặt tên. Vào 153, 242 hay tài sản cố định do Kế toán quyết theo nhóm hàng.
  - Mã cũ không bị chặn khi sửa ô khác hay bật lại.
  - Ca chốt: `thu_quy_tac_ma_1004` (khung và bench).

- **QT-38. Đủ 48 giờ vẫn được tự nhận thêm ca, không bắt quản lý dời ca.** Anh Việt
  chốt 24/12/2026: *"đủ 48 giờ thì vẫn tự nhận thêm thì có sao đâu"*.
- **QT-39. Bao bì ghi sẵn phần, bộ, ai giữ, cách đóng thùng; Kho báo hàng có vấn đề cho mọi phiếu nhập.** Anh Việt
  duyệt 24/12/2026, v1013. Một hộp quà có nhiều phần, mỗi phần một bộ phận giữ, nên thông tin nằm trên mã
  hàng, không nằm trong đầu người mua. Lời dặn và vấn đề Kho báo nhớ theo nhà cung cấp và phần của bộ vì bao bì theo
  mùa mỗi năm một mã. "Đặt ít nhất" chỉ nhắc: không dùng `min_order_qty` của ERPNext vì ô đó chặn lưu đơn.
  Bộ phận giữ lấy từ Department. Một nguồn: `bao_bi.py`; ca chốt `thu_bao_bi_1013`.
- **QT-40. Không bắt nhân viên ghi chú theo cú pháp để máy đọc.** Anh Việt 24/12/2026 (chê cách ghi mã
  chuẩn chi vào ghi chú đơn). Dữ liệu máy cần thì nhập bằng nút, ô chọn ngay tại màn người đó đang làm,
  hoặc máy tự khớp. Đơn khách tới lấy: quầy bấm thu ngay trên vận đơn, cho cả đơn Pancake và đơn lên bằng Tạo đơn.
- **QT-41. Bao bì trong công thức thành phẩm trừ ở kho đang có hàng.** Anh Việt chốt 24/12/2026 (v1023),
  sửa 29/12/2026 (v1183). Bánh nhập kho không phải kho bếp (Kho Sales, kho điểm bán) thì xét từng dòng: kho bếp
  của lệnh đủ hàng thì trừ ở bếp, không đủ thì trừ ở kho nhận bánh (anh Việt 29/12: "nếu như bếp còn tồn đế và hộp thì
  trừ ở đó", "Còn không thì tự trừ ở sales"). Hộp vẫn nằm trong công thức, không tách ra phiếu xuất dùng.
  Bản đầu kéo mọi bao bì về kho nhận bánh: đúng với hộp, túi (Sales giữ), sai với đế bánh (bếp giữ).
  Dòng đã chọn lô, dòng ở kho thứ ba thì giữ; bánh nhập kho bếp giữ như cũ. Bao bì vẫn nằm trong công thức
  (QT-32). Một nguồn: `bao_bi_sx.chon_kho_bao_bi`; ca chốt `thu_bao_bi_sx_1015` (khung và bench).
- **QT-47. Đơn event thu tiền bằng mọi cách trả; việc giữa các bộ phận nằm trên đơn, Zalo chỉ báo.** Anh Việt
  chốt 24/12/2026, v1025: "Làm luôn cả tiền. không chỉ chuyển khoản qua QR"; "Gửi vào nhóm là chỉ để thông báo
  thôi". Tiền đơn đi qua đường có sẵn: Đề nghị thanh toán (phiếu thanh toán hợp đồng, QR), Ghi khách đã trả
  (phiếu nạp trả trước gắn đơn: tiền mặt, quẹt thẻ, ảnh chuyển khoản), Sao kê chưa có chứng từ. Tiền chỉ cộng
  vào đơn khi kế toán ghi sổ (`sao_ke_duyet.khi_ghi_so_phieu_nap`, một nguồn cho mọi phiếu nạp gắn phiếu thanh
  toán). Không thu vượt giá gói, không qua tài khoản cá nhân Giám đốc. Bánh công ty làm nhỏ từ bánh bán lẻ lên
  bằng "Làm từ món có sẵn" trên đơn event, không tạo mã mới. Ca chốt: `thu_don_event_1019` (khung, bench).

  - Áp cho tự nhận ca trống, nhận ca đồng nghiệp nhường và người phụ trách chọn người.
    Điều còn giữ: hôm đó người nhận chưa có ca và không nghỉ (`tu_lo_lich.ly_do_khong_nhan`).
  - Giờ chuẩn tuần chỉ giới hạn lúc máy đề xuất lịch, không giới hạn người.
  - Ca chốt: `thu_tu_lo_lich_953` (khung và bench).

- **QT-54. Mã hàng chỉ mở cho một cái; bán theo set thì khai combo.** Anh Việt 01/01/2027: "nghiêm cấm tạo những cái
  code như vậy. Nó phải là tạo từ code đơn vị đi lên", v1362. Chặn ở Đề xuất món mới, Danh mục sản phẩm, máy tính và
  nhập hàng loạt, một nguồn `ma_theo_set.xet`. Mã combo KMCB chỉ do `khuyen_mai.luu_combo` cấp khi combo đã khai đủ
  món. Không áp: Hộp bánh theo mùa (anh chọn 26/12/2026 giữ mã riêng), dịch vụ, khoá học, hàng mua vào, set trà theo
  số người. Mã theo set có từ trước vẫn sửa được.

- **QT-55. Chỉ thu ngân và quản lý tính tiền ở quầy; Ra ca thì màn Tính tiền đăng xuất.** Anh Việt 01/01/2027: "Màn này
  mà tính tiền được là chỉ để cho thu ngân với lại quản lý thôi nhé" và "bắt bạn đã check out thì nó cũng sẽ tự out luôn
  ở trên cái màn tính tiền... ca sau mà vào thì phải đăng nhập tiếp", v1372. Anh chọn siết theo tài khoản, không khoá máy,
  không mã riêng. Một nguồn `cua_tinh_tien.kiem`, chặn ở máy chủ. Xét theo phiên đăng nhập: phiên mở trước lượt Ra ca thì
  hết quyền, đăng nhập lại là dùng được. Điểm không có quầy (Sales Online) giữ cửa cũ; kế toán xem, đối soát và xử lý
  bill ngày trước.
- **QT-49. Máy đề xuất lịch, người phụ trách gửi.** Anh Việt chọn "Nút đề xuất + báo ngày bận" 30/12/2026, v1234, thay lịch
  tự lặp vì "mỗi tuần mỗi khác hết". Máy chỉ ghi Nháp, KHÔNG tự gửi, không đụng ca xếp tay và ca đã gửi.
  - Cửa hàng chốt cùng ngày: "Nhân viên đăng ký lịch trễ nhất tối thứ 6"; "Thu ngân off. MOD mở ca"; "làm tối rồi làm sáng
    được, xoay ca giữa các nhân viên, vẫn đảm bảo sức khoẻ, công việc".
  - Thực hiện: hạn báo ngày bận là hết Thứ Sáu tuần trước (`de_xuat_lich.han_ban`); bộ phận bật MOD mở ca thì chỗ thiếu dồn về
    ca mở đầu ngày; tối rồi sáng chỉ xếp khi không còn cách khác và kể tên; sáng tối chia đều.
  - Đăng ký ca chờ duyệt của bộ phận khác giữ hạn riêng ở Cài đặt chấm công.
  - Ca chốt: `thu_de_xuat_lich_1234` (khung và bench).

- **QT-43. Phiếu nhập ghi 0 đ là chưa có giá, không phải hoá đơn cao hơn.** Anh Việt đồng ý
  24/12/2026, v1025. Màn Rà hồ sơ và Lô chi so món đó với giá lần mua trước (ưu tiên cùng nhà cung cấp, trong
  365 ngày); chỉ Cần xem khi tăng từ 10% và chênh từ ngưỡng tiền, hoặc chưa từng mua. Dòng đánh dấu hàng tặng mà
  hoá đơn tính tiền vẫn là Cần xem. Một nguồn: `lo_chi.kiem_nhap`; ca chốt `thu_ra_app_976`.
- **QT-48. Đơn mua đã đủ hoá đơn ghi sổ thì chặn lập phiếu trả trước.** Anh Việt chọn "Chặn" 29/12/2026, v1186. Tính cả hoá
  đơn nối qua phiếu nhập kho, vì ERPNext báo 0% cho đường đó. Hoá đơn còn chờ ghi sổ hoặc mới có một phần thì chỉ nhắc, vẫn
  lập được. Một nguồn: `don_mua_hoa_don.doc`; ca chốt `thu_don_mua_hoa_don_1186` (khung và bench).
- **QT-46. Thu mua chủ động trữ hàng, bếp không phải đặt.** Anh Việt chốt 24/12/2026 (v1035).
  - Tồn tối thiểu của nguyên liệu ở Kho tổng tính ở MỘT nơi, `ton_toi_thieu.tinh`: lượng Kho tổng xuất một ngày x
    (số ngày nhà cung cấp giao + số ngày dự phòng). Không đọc định mức công thức. Hàng tươi
    không trữ quá nửa hạn sử dụng khai trên món, tính ở lúc hàng về. Mã theo hãng cộng về mã chung.
  - Dưới mức thì phiếu yêu cầu mua mang dấu Máy soạn vào thẳng Gom yêu cầu mua. Hệ thống KHÔNG tự lập đơn mua:
    chỉ Thu mua bấm Chốt đơn mới có đơn.
  - Trần tiền tồn Kho tổng đặt trong Cài đặt tự động hoá, không ghi số trong mã. Vượt trần thì hoãn món chưa gấp,
    món sẽ hết trước khi hàng về vẫn mua.
  - Kho tổng còn đủ thì lúc gửi yêu cầu mua, đề nghị xin chuyển kho thay cho mua.
  - Chỉ một màn cho yêu cầu mua: Gom yêu cầu mua. Tính năng thay việc cũ thì bỏ luôn đường cũ.
  - Ca chốt: `thu_ton_toi_thieu_1019` (khung và bench).

- **QT-45. Máy làm thay việc lặp ở luồng thanh toán, nhưng giám đốc vẫn là người bấm duyệt.** Anh Việt chọn
  24/12/2026 ("Ba việc, anh vẫn bấm duyệt"), v1035. (1) Hồ sơ giám đốc đã duyệt mà thiếu uỷ nhiệm chi: đính xong
  thì hệ thống thử tự ghi nhận, giữ nguyên mọi điều kiện của v727 (`tu_ghi_nhan_app.py`); chưa duyệt thì không bao
  giờ ghi sổ. (2) Mỗi ngày một tin gộp 17:00 thay cho mỗi hồ sơ một tin; riêng đổi tài khoản nhận sau duyệt vẫn báo
  ngay. (3) Dòng đơn mua 0 đ điền giá tạm theo lần mua trước (`gia_don_mua.py`); người lập để lại 0 thì giữ 0.
  Không tự duyệt hồ sơ, kể cả hồ sơ nhỏ. Ca chốt: `thu_may_lam_thay_1035` (khung và bench).

- **Phí giao thu của khách trên đơn Pancake đọc ở một hàm** `gia_pancake.phi_thu_khach` (v1010).
  Đơn đánh dấu miễn phí giao thì bằng 0 dù ô phí giao còn số. Ca chốt: `thu_the_pancake_1004`.
- **Khách còn nợ bao nhiêu trên đơn Pancake đọc ở một hàm** `gia_pancake.con_phai_thu` (anh Việt 24/12/2026,
  v1010). Ô `prepaid` đã gồm mọi ô tiền từng kênh, không cộng thêm. Khách cọc thì nhân viên giao hàng thu đúng
  phần còn lại, kể cả khi máy tự điền phương thức theo khoản cọc. Ca chốt: `thu_con_phai_thu_1004`.
- **Khách của Sales trả tiền ở quầy thì quầy ghi ở thẻ Thu tại quầy, cho mọi đơn Pancake** (anh Việt chọn
  24/12/2026, v1010). Tiền vào ca của quầy đã cầm, hoá đơn vẫn của Sales và mang đúng cách quầy thu. Mọi chỗ
  hỏi "quầy đã thu đơn này chưa" gọi `thu_ho_quay.da_thu_theo_don`; đơn
  tăng tiền sau khi thu thì khách còn nợ phần thêm (`con_sau_quay`), không coi là đã trả đủ. Ca chốt: `thu_ho_pancake_1004`.

- **QT-42. Thuế bán ra theo ngày bán, ký hiệu theo ngày lập hoá đơn; thuế lên 10% thì giữ nguyên giá bán.** Anh Việt
  chốt giữ giá 24/12/2026, v1024. Mẫu thuế món giữ 8%, không ai sửa tay lúc giao năm: máy đổi 8 thành 10 khi
  tính, theo ngày bán (phiếu đặt theo ngày giao). Trả hàng và điều chỉnh theo thuế tờ gốc; tờ đã ghi sổ đứng yên.
  Có văn bản gia hạn thì đổi ô Thuế 8% áp dụng đến hết ngày ở Cài đặt cuối ngày. Gói gửi m-invoice chỉ đổi mức ở
  `minvoice_an_toan.chuan_goi`, theo chứng từ. Một nguồn: `thue_ban_ra.py`; ca chốt `thu_thue_ky_hieu_1020` (hai tầng).

---

## Bỏ Pancake, đơn nằm ở sổ đơn ERP (anh Việt 22/12/2026, v965)
- Mọi lời gọi API đơn của Pancake đi qua MỘT cửa `cua_don.qua(requests)`. Không gọi thẳng `{PANCAKE}/shops/../orders`; ca chốt ở `thu_so_don_erp_965`.
- Công tắc `bo_pancake`, ngày `bo_pancake_tu`: đơn MỚI vào doctype `Vagabond So Don` (mã VGB...). Đơn cũ vẫn đọc từ Pancake khi `pancake_doc_cu` bật.
- Giá món do máy chủ đọc từ ERP, không tin giá màn gửi lên. Đơn sửa giữ giá lúc lên.
- Tiền chuyển khoản có mã đơn chỉ được CỘNG LÊN ĐƠN, không ghi sổ. Đường hoá đơn giữ như cũ: máy lập nháp, Kế toán ghi sổ.
- Đơn đang giao, đã giao, hay hoá đơn đã ghi sổ thì khoá sửa.

## Tên Madeleine cho ô Chat tư vấn khách (anh Việt chốt 28/12/2026, v1142)
- Ô, đầu màn, thông báo, cài đặt, sổ tay gọi là Madeleine; dòng nhỏ "Chat tư vấn khách" giữ dưới tên để người mới hiểu và tìm vẫn ra.
- Tên nội bộ: không đưa vào tin gửi khách hay trang khách. Link `/chat-tu-van-khach` và mã ô HTK giữ nguyên.
- Giá trị đã lưu trong dữ liệu (nguồn tiền, nguồn địa chỉ, mã nháp trên đơn, tiêu đề Error Log) giữ chữ cũ, đổi là mất khớp.

## Chat tư vấn khách xếp theo tin mới nhất (anh Việt 24/12/2026, v1003)
- Danh sách luôn xếp tin mới nhất trên cùng, không đưa loại chat nào (kể cả Khiếu nại) lên đầu. Thứ tự lấy từ `hop_thu_thuan.THU_TU_DS`; ca chốt `thu_thu_tu_chat_783` (khung và bench).

## Nhà cung cấp giao dư và hoá đơn mua (anh Việt chọn trên thẻ 25/12/2026, v1053)
- Giao dư trong mức dung sai của Ngưỡng kho: nhận luôn, ghi vết. Quá mức: KHÔNG chặn Kho. Phiếu nhập lấy đúng phần đặt, phần dư
  máy soạn đơn mua nháp cùng giá; chỉ Thu mua bấm thì phần dư mới vào kho. Đơn gốc giữ số đã đặt. Một nguồn: `nhan_du.py`.
- Phiếu nhập còn hàng chưa lên hoá đơn thì luôn hiện để nối, không giới hạn ngày. Một nguồn: `chon_phieu_nhap.phieu_con_hang`.
- Máy tự NỐI hoá đơn khi khớp đủ số lượng và tiền từng món mà không nhầm được chuyến. Máy KHÔNG tự ghi sổ; Kế toán ghi.
- Số máy đọc từ ảnh phiếu giao chỉ điền sẵn, không thay việc đếm.
- (anh Việt 01/01/2027, v1356) Tắt hẳn tin "phiếu nhập quá 3 ngày chưa có hoá đơn". Hoá đơn về thì máy gợi ý, khớp thì nối luôn, Kế toán
  ghi sổ. Phiếu nhập cách hoá đơn quá 30 ngày thì không tự nối (`chon_phieu_nhap.CACH_TOI_DA`).
- "Chưa có hoá đơn" đếm theo SỐ LƯỢNG còn lại (`chon_phieu_nhap.phieu_con_hang`, `phan_da_hoa_don`), không đếm theo `per_billed` vì ô đó tính theo
  tiền. Trước khi báo thiếu hoá đơn phải tìm cả tờ nháp và tờ đã ghi sổ mà mất nối.
- (anh Việt 01/01/2027: "ánh xạ mà lung tung có mà chết") Ánh xạ tên hàng chỉ lấy từ người đã chọn. Lượt tự nối
  chỉ lưu mã lấy từ ghi nhớ khi cả tờ khớp lượng và tiền với phiếu nhập của đúng mã đó; mã không qua kho thì để người chọn.
  Ghi nhớ chỉ học khi người vừa chọn hoặc đổi món, không học mã máy điền hay mã có sẵn trên tờ. Ghi nhớ đã xoá món thì
  để trống cho tới khi có người chọn lại, không lấy từ bảng học cũ (Anh Xa Mat Hang NCC).

## Chat tư vấn khách: thông báo, đầu màn, công ty của khách (anh Việt 25/12/2026, v1059)
- Khách nhắn thì báo người có vai Sales, không làm loãng loại khác: chờ quá 2 phút mới báo, gộp một thông báo, cách nhau 10 phút, từ 7 giờ tới 22 giờ, mỗi người tự tắt riêng được. Một nguồn `chuong_chat.py`.
- Hộp xin quyền thông báo, vị trí nhắc liên tục tới khi bật xong (mở app là nhắc, đang mở thì mỗi 15 phút, ngoài trang chủ thì đợi ngừng tay nửa phút), cả trên máy tính. Chỉ nhắc, không khoá app.
- (anh Việt 27/12/2026, v1101) Ai còn tắt mục đồng ý chấm công (vị trí và mạng, thiết bị, ảnh) mà Cài đặt cần thì hộp này nhắc cả mục đó, mỗi lần vào app, tới khi đồng ý đủ. Điện thoại rời app quá một phút rồi quay lại cũng là một lần vào app. Đồng ý do chính người đó bấm, hệ thống không bật thay. Màn Chấm công luôn có lối xem lại lựa chọn cho mọi người.
- (anh Việt 27/12/2026, v1101) Chưa đồng ý đủ các mục Cài đặt chấm công cần thì KHÔNG Vào ca, KHÔNG Ra ca được, thay cách cũ cho chấm rồi chờ quản lý duyệt. Chặn ở máy chủ. Người đã đồng ý mà mạng lạ hay máy không lấy được định vị thì vẫn chấm và chờ duyệt như QT-33.
- (anh Việt 27/12/2026, v1101) Hồ sơ của tài khoản có vai Giám đốc hoặc AP Giám đốc: không mục nào bắt buộc trừ ngày sinh (hồ sơ Nhân viên cần), không nhắc thiếu, không báo quá hạn.
- Cuộn hội thoại thì hàng kênh, giai đoạn, loại chat và ô trả lời đứng yên, không tin nào lòi ra hai mép. Nút Xếp loại luôn hiện dù trợ lý tắt.
- Hồ sơ khách lưu công ty hay xuất hoá đơn: đọc từ hoá đơn mọi kênh, Sales sửa thì theo Sales, bật Xuất hoá đơn VAT là tự điền. Một nguồn `cong_ty_khach.py`.

## Chat tư vấn khách: gộp các kênh của cùng khách (anh Việt 25/12/2026, v1060)
- Khách nhắn nhiều kênh, cùng một hồ sơ thì chung một dòng, một khung chat; tin nào cũng thấy kênh của nó; trả lời đi ra kênh khách vừa nhắn, Sales đổi được. Một nguồn `gop_kenh.py`.
- Khách nhắn số trùng hồ sơ thì máy chỉ gợi ý, Sales bấm Gộp một lần (số đó có thể là của người nhận bánh). Lên đơn đúng số người đặt thì máy tự gộp. Gộp nhầm thì tách ra được, tách rồi máy không tự gộp lại.

## Chat tư vấn khách: thao tác nhanh, gọn (anh Việt duyệt cả chín việc 25/12/2026, v1060)
- Đầu khung chat có nút Khách chờ tiếp theo, sang khách chờ lâu nhất trả lời được trong hệ thống. Một nguồn `khach_cho.py`.
- Khách chưa được trả lời mà còn giờ nhắn luôn nằm trong danh sách, dù đang lọc Hôm nay. Thứ tự vẫn là tin mới nhất trên cùng.
- Nút trên ô nhập tin chỉ một hàng; Gọi khách, Mời đánh giá ở nút ba chấm, khách vừa khen thì nút mời tự hiện. Kênh chưa gửi được thì nút gửi mờ. Máy tính gõ / ra câu mẫu, không có nút Lên đơn vì thẻ Tạo đơn nằm ngay bên phải.
- Mỗi dòng khách chỉ có trạng thái và một nhãn cần làm nhất, khiếu nại đứng đầu; số tin mới là chấm số. Giai đoạn chỉ sửa ở đầu khung chat.

## Chat tư vấn khách: đọc xong là rời Chưa trả lời (anh Việt chọn 27/12/2026 21:31, v1116)
- Một người mở đọc là khách rời Chưa trả lời ở mọi máy, khách nhắn tiếp thì hiện lại. Muốn quay lại sau thì bấm Đánh dấu chưa đọc ở Việc khác.
- Khách đã đọc mà chưa ai trả lời nằm ở lọc Đã đọc, chưa trả lời. Tin máy tự gửi không tính là đã trả lời.
- Máy tự mở khách đầu danh sách, tự tải lại khung chat thì không tính là đọc.
- Danh sách, số trang chủ, chuông Chat khách, nút Khách chờ tiếp theo, Cần làm hôm nay dùng chung `hop_thu_thuan.DK_CHUA_DOC`. Ca chốt `thu_doc_la_roi_1116`, bench `thu_gop_kenh_1060`.

## Madeleine: không để mất, không để sót tin khách (anh Việt giao 01/01/2027, v1372)
- Tin do trang tự bật (thẻ xin địa chỉ, câu chào) không phải tiệm trả lời. Một nguồn `hop_thu_thuan.la_tu_bat`.
- Kênh đẩy tin bằng webhook thì phải có thêm đường đọc lại để ghi bù: `doi_chieu_tin.py` (Facebook, Instagram, Zalo OA), `pancake_tin.quet` (TikTok, Zalo cá nhân). Thêm kênh mới thì thêm vào đó.
- Mỗi tin ghi bằng một giao dịch riêng (`hop_thu_khach.nhan_tin`): một tin lỗi không kéo mất tin khác.
- Đọc xong vẫn rời Chưa trả lời (27/12), nhưng 30 phút chưa ai đáp thì tự quay lại, tối đa hai lần một lượt nhắn: `khach_bo_quen.py`. Chuông Chat khách nhắc lại 30 phút một lần, Zalo riêng thì không.

## Cổng nhà cung cấp (anh Việt chốt 23/12 và 25/12/2026, v1061)
- Bắt buộc đăng nhập bằng email và mã 6 số mới xem được số. Có link thì vẫn phải đăng nhập.
- Mỗi phiên chỉ xem đúng một nhà cung cấp và một công ty. Một email khai ở hai mã số thuế khác nhau thì khoá cả hai tới khi Kế toán duyệt.
  Một nguồn kiểm quyền: `cong_ncc._cong`, `cong_ncc.cac_cong_cua`; ca chốt `thu_cong_ncc_1060` (khung và bench).
- Tên miền supplier chỉ gọi được hàm của cổng; trang khách, app, ERP, hr không gọi được hàm của cổng và không dẫn sang nhau.
- Nhà cung cấp trả lời đơn không tự đổi đơn mua. Thu mua đồng ý thì đơn mới hẹn lại ngày.
- Nhà cung cấp xem chủ yếu trên laptop: màn của cổng chụp soát ở 1366 trước, rồi 390.

## Chat tư vấn khách: Zalo cá nhân của tiệm (anh Việt chọn 26/12/2026, v1066)
- Giữ Pancake làm cầu nối nhận Zalo cá nhân. Chỉ nối số Zalo của tiệm, không nối Zalo riêng của Sales (ngoại lệ 28/12/2026 ở mục dưới); khách nhắn Zalo riêng của Sales thì mời nhắn qua số tiệm.
- Nhóm chat của số Zalo tiệm cũng vào app (anh Việt chốt 26/12/2026 23:35, v1082, thay luật bỏ nhóm của v1066). Tin mang tên người nhắn; máy không tự gửi vào nhóm; nhóm không nối hồ sơ khách. Một nguồn: `pancake_tin_thuan.la_nhom`.
- Bỏ nhân viên đang làm nhắn riêng; người hay nhóm Sales bấm Không phải khách thì thôi nhận. Khuôn lạ không rõ người hay nhóm thì bỏ (`bo_hoi_thoai`).

## Zalo riêng của một nhân viên: chỉ chủ số Zalo xem được (anh Việt chốt 28/12/2026, v1152)
- Ngoại lệ của luật 26/12 "chỉ nối số Zalo của tiệm": nối số Zalo riêng đang chăm khách quen, nội dung chat chỉ chủ số Zalo xem được trên đúng tài khoản
  của mình. Sales khác, quản lý, quản trị không xem được ở app, Desk, API, báo cáo; quản trị đăng nhập hộ cũng không.
- Một nguồn khoá: `vagabond/chat_rieng.py`. Cửa mới nào nhận mã hội thoại hay mã tin phải gọi `hop_thu_khach._kiem(ht)` hoặc `chat_rieng.kiem_tin(tin)`; truy vấn
  mới đọc hội thoại, tin nhắn cho nhiều người xem phải bỏ kênh `zalo_rieng`. Nội dung lưu dạng mã hoá, chỉ mở bằng `chat_rieng.mo_dong`, `mo_chu`.
- Trợ lý, gợi ý, học câu mẫu, tin tự động, cơ hội không chạm vào chat riêng. Nhóm chat của số này cũng vào app, và chuông có, chỉ rung máy của chủ, không xét ca (anh Việt chốt thêm cùng ngày).
- Đơn và hồ sơ khách dùng chung, nội dung chat thì không. Đổi chủ thì chat cũ vẫn thuộc chủ cũ.
- Ca chốt: `thu_chat_rieng_1144` (khung và bench).

## Phiếu máy xin chuyển nguyên liệu chỉ có món Kho tổng đang có (anh Việt chọn trên thẻ 26/12/2026, v1069)
- Phiếu theo kế hoạch sản xuất (lịch 00:15 và nút Xin chuyển nguyên liệu) chỉ xin phần Kho tổng 307 đang có. Kho còn hàng dưới mã
  theo hãng thì phiếu ghi mã đó, với điều kiện mã đã khai thay thế cho mã chung. Một nguồn: `kho_san_xuat.chia_theo_kho_tong`.
- Phần Kho tổng hết: 06:00 thành yêu cầu mua của bộ phận "Hệ thống, kế hoạch sản xuất" trong Gom yêu cầu mua, trừ hàng đang chờ về.
  Hệ thống không tự lập đơn mua. Món này coi là gấp nên không bị trần tiền tồn kho hoãn lại.
- Phiếu bếp gửi từ hộp báo thiếu khi Hoàn tất lệnh giữ như cũ, xin đủ phần thiếu. Ca chốt: `thu_chuyen_con_hang_1063` (khung, bench).

## Nhóm Zalo nội bộ chỉ nhận tin phải làm ngay (anh Việt chọn trên thẻ 26/12/2026, v1071)
- Rút hoặc gom 6 loại tin máy khỏi nhóm; tin rút khỏi nhóm phải còn ở chuông trong app. Danh sách ở [tin-zalo-noi-bo.md](tin-zalo-noi-bo.md).
- Đơn web mới vẫn báo từng đơn. Ca chốt: `thu_bot_tin_nhom_1071` (khung và bench).
- Nhật ký cuối ngày 22:00 (kho, kế toán, bếp, thu mua) không gửi nhóm Zalo nữa, chỉ đọc ở chuông app (anh Việt 01/01/2027, v1382: "Em hãy tắt hết mấy cái tin này đi chứ nó nhiều tin rối quá"). Một nguồn `tin_gop.NHAT_KY`; ca chốt `thu_tat_nhat_ky_1381`.

## Món hết trên Grab, ShopeeFood (anh Việt chọn trên thẻ 26/12/2026, v1074)
- Kiểm bánh nhắc Sales trong ca tắt món còn 1 hoặc hết, mở lại khi có bánh, theo từng sàn, từng cửa hàng; đồng thời xin hai sàn cấp
  quyền để hệ thống tự tắt. Hai kênh này là hai kênh bán mạnh nhất nên làm phần sàn thì làm cho cả hai.
- Số chỉ để nhắc, không chặn bán hàng, ghi sổ hay hoá đơn (QT-35). Một nguồn: `nhac_mon_san.py`; ca chốt `thu_nhac_mon_san_1074`.

## Thông báo nhân viên vào ca, ra ca (anh Việt yêu cầu 26/12/2026, v1079)
- Mỗi lượt Vào ca, Ra ca báo lên điện thoại giám đốc và quản lý của nhân viên đó, có tên nhân viên, bộ phận, ca, điểm chấm công.
- Quản lý chỉ nhận người trong phạm vi mình xem được ở Bảng chấm công. Một nguồn: `bao_cham_cong.nguoi_quan_ly`; ca chốt `thu_bao_cham_cong_1079`.
- (anh Việt 30/12/2026, v1258) Người làm Ca phát sinh là chính (quản lý bộ phận, văn phòng, kho) phải được báo tháng này còn phải làm bao nhiêu tiếng: trên màn Chấm công, sau mỗi lần chấm, và trên điện thoại sau Ra ca. Chỉ chính người đó và giám đốc nhận số này, không gửi nhóm. Báo từ tháng 1/2027. Chỉ nhắc, không chặn. Một nguồn: `gio_thang.py`, số lấy từ `cham_cong.tong_hop`; ca chốt `thu_gio_thang_1252` (khung và bench).
- (anh Việt 01/01/2027, v1352) Xuất Excel ở Bảng chấm công ra theo từng ngày, mỗi nhân viên một dòng, mỗi ngày một cột như mẫu Phòng Nhân sự, tải được khi chưa khoá kỳ. Một khuôn với trang chấm công của tệp tính lương: `tep_luong_mau._cham`.
- (anh Việt 30/12/2026, v1258) Chuẩn tháng của Ca phát sinh theo số ngày nghỉ mỗi tuần của TỪNG người, áp từ tháng 1/2027: nghỉ hai ngày thì đếm Thứ Hai tới Thứ Sáu, nghỉ một ngày thì trừ các Chủ Nhật, khớp cột Công chuẩn của bảng lương Adecco. Tháng 12/2026 về trước giữ (số ngày của tháng trừ 4). Một nguồn: `nghi_tuan_ns.py`; Kế toán, giám đốc khai ở Bảng chấm công, chip Tháng; tháng đã khoá kỳ thì chặn đổi.
- Tên nhân viên đứng đầu tin, một mình ở tiêu đề để điện thoại không cắt (anh Việt 27/12/2026, v1088).

## Tên người đặt ở thẻ Tạo đơn tự điền (anh Việt 26/12/2026 23:30, v1082)
- "Luôn luôn bắt đầu là Anh rồi đến tên khách". Cách làm: nam là Anh, nữ là Chị; chưa rõ thì điền tên và hiện hai nút Anh, Chị, không đoán.
- Hồ sơ khách và link form vẫn dùng tên thật, không kèm Anh, Chị. Một nguồn: `ten_goi.py`; ca chốt `thu_ten_nguoi_dat_1082`.

## Gửi menu bánh đang có trong Chat tư vấn khách (anh Việt yêu cầu 26/12/2026 23:42, v1082)
- Khách hỏi bánh thì gửi được cả menu bánh đang có trong một lần, lấy từ Kiểm bánh, không bắt gửi từng món.
- Một nguồn với trang Bánh có sẵn hôm nay: `kiem_banh.co_the_ban_hom_nay`. Không ghi số còn lại cho khách. Ca chốt `thu_gui_menu_1082`.

## Tốc độ màn Chat tư vấn khách (anh Việt yêu cầu 27/12/2026 00:20, v1082)
- "Tăng tốc tối đa cho màn này, khách hàng là trên hết". Gửi một tin chỉ được gọi kênh MỘT lượt; việc phụ (đọc mã Trang, đọc tên) phải giữ sẵn hoặc chạy nền.
- Mã Trang giữ sẵn 6 giờ dạng mã hoá (`hop_thu_khach._token_trang`). Chỉ gửi lại khi Meta từ chối vì mã cũ; mất mạng giữa chừng thì không gửi lại, tránh khách nhận hai tin.
- Tin mới hiện theo nhịp 3 giây (`hop_thu_khach.nhip`, chỉ đọc bộ nhớ đệm); mọi nơi đổi hội thoại gọi một hàm `bao_man`. Ca chốt `thu_toc_do_chat_1082`.

## Đơn lên từ Chat tư vấn khách: Tạm, Xác nhận, link thanh toán (anh Việt yêu cầu 26 và 27/12/2026, v1082)
- Trạng thái Tạm: giữ bánh trên Kiểm bánh (cột Chờ chốt), chưa báo khách, chưa gửi QR. Bấm Xác nhận đơn thì bánh sang Đã đặt và khách mới nhận tin xác nhận kèm link thanh toán.
- Mọi đơn lên từ chat tự trừ trên Kiểm bánh, Sales không trừ tay.
- Sales gửi (lại) được tin xác nhận bằng nút Gửi xác nhận; chữ lấy từ mẫu tin Xác nhận đơn ở Cài đặt trợ lý, một nguồn `tin_tu_dong.chu_xac_nhan`.
- Đơn của khách ở đầu tab Thông tin, có ảnh món và ngày nhận, xổ ra tại chỗ.
- Link gửi khách phải ngắn, địa chỉ là chữ có nghĩa: `/thanh-toan-don/<mã đơn>-<8 ký tự>`, `/dat-banh/<8 ký tự>`. Một nguồn `link_ngan.py`; link dạng cũ vẫn mở được.
- Trang thanh toán dùng logo thật của tiệm, tên "Thông tin thanh toán đơn hàng đặt trước" (đổi 27/12/2026), gọi "Quý khách" khi không có tên, không mời nhắn Zalo. Chỉ hứa điền sẵn với app ngân hàng thật sự nhận số tiền từ link.
- Tiền về thì khách nhận tin Đã nhận tiền (khi quản lý bật tin đó), mỗi đơn một lần cho mỗi số tiền. Ca chốt `thu_hanh_trinh_chat_1082`.
- Lưu kết nối kênh chỉ gửi ô vừa đổi: màn mở từ lâu không được ghi đè công tắc người khác vừa bật.

## Một link cho cả đơn, thẻ OnePay cho đơn VGB (anh Việt yêu cầu 26 và 27/12/2026, v1085)
- "Anh chỉ muốn dùng 1 link cho tất cả mọi việc, rồi nó cứ chuyển khi đã thao tác thành công": `/don-hang/<mã đơn>-<8 ký tự>` là trang thanh toán, trả xong thành trang trạng thái, có xe thì có nút theo dõi tài xế. Tin báo đã đặt xe dùng tên miền delivery, mở ra cùng trang đó. Một nguồn `trang_don.py`, chữ và bước ở `trang_don_thuan.py`.
- Link chỉ thanh toán được trong 24 giờ kể từ lần gửi gần nhất (`han_tra`), trang đếm ngược. Hết hạn thì ẩn cách trả, đơn không tự huỷ, tiền về trễ vẫn khớp. Đơn đã đi giao, đã sẵn sàng thì không tính hạn.
- Thẻ qua link cho đơn trong sổ đơn ERP (`the_so_don.py`): OnePay báo thành công thì ghi vào ô OnePay của đơn, mỗi giao dịch một lần, không lập phiếu thu, không bút toán. Hoá đơn nháp mang phương thức OnePay, kế toán chốt như mọi đơn. Trả dư hay đơn đã huỷ thì kế toán nhận tin hoàn.
- Trang của khách không lộ địa chỉ nhà, chỉ ghi phường và tỉnh. Chữ theo mục B1b của `docs/quy-tac-chu-erp.md`.
- Khách bấm Trả lời một tin cũ thì khung chat hiện tin gốc như Pancake (anh Việt 27/12/2026). Một nguồn `trich_tin.py`: Pancake gửi kèm nội dung tin gốc; Meta, Zalo OA, WhatsApp chỉ gửi mã nên tra dòng tin đã lưu.
- Khung chat ở giữa to như Pancake và nền giấy vàng (anh Việt 27/12/2026: "nhìn để phân biệt cho rõ, nhìn vào đỡ mỏi mắt"). Máy tính: ba cột khoảng 24, 49, 27 phần trăm, dùng hết bề ngang màn hình, bong bóng ôm vừa chữ.
- Tin nhân viên gửi đi nền xanh Robin nhạt, chữ đen (anh Việt 02/01/2027 chọn giữa ba màu: "nền đen chữ trắng, anh thấy cái đấy khó nhìn quá"). Tin khách nền trắng. Khối chữ dài để đọc thì không dùng nền tối.
- Sales gửi ảnh, video, tài liệu (báo giá) ngay ở ô soạn tin (anh Việt 27/12/2026). Ảnh tự nén, tự đổi tên; tệp gửi khách chỉ giữ 30 ngày rồi xoá khỏi hệ thống, khách vẫn xem được trên chat của khách (`tep_khach.py`, mỗi đêm 03:25). Một tệp một khoá gửi, chưa rõ khách nhận chưa thì không tự gửi lại.
- Ảnh trong khung chat bấm vào là phóng to (anh Việt 27/12/2026), dùng chung `rndXemAnh`; màn khác cần xem ảnh to thì gọi hàm này, không vẽ khung mới.
- Ca chốt `thu_mot_link_1085`, `thu_the_so_don_1085`, `thu_trich_tin_1085`, `thu_tep_khach_1087`.

## Phiếu kiểm kê hàng ngày vào sổ ngay, không chờ kế toán duyệt (anh Việt chốt 26/12/2026, v1085)
- Phiếu Đếm hôm nay (máy chia sẵn 10 món mỗi sáng cho kho nguyên liệu Pastry, Baker, Lab và Kho tổng 307): bấm Chốt phiếu là vào sổ kho và sổ cái luôn.
  Đây là chính sách tự động anh đã duyệt theo cổng kế toán H10.5. Một nguồn: `kiem_ke.tu_ghi_so_duoc`, đường ghi sổ `kiem_ke._ghi_so`.
- Kho tổng 307 chỉ bộ phận Kho, người được gắn giữ kho đó, hoặc quản lý kho đếm được (`kiem_ke.duoc_dem_kho`).
- Chỉ phiếu mang dấu `vgb_may_chia` do máy chủ đặt khi bấm Đếm hôm nay. Gõ ghi chú giống, đổi kho, đổi ngày thì qua duyệt như phiếu lập tay.
- Giá vốn theo sổ kho tại lúc chốt. Hàng thiếu ghi Nợ 1381, hàng thừa ghi Có 3381, không bù trừ (anh Việt chọn 29/12/2026, v1198, `hach_toan_kiem_ke`). Chưa có một trong hai tài khoản thì phiếu chờ. Phiếu đã ghi trước đó giữ nguyên. Máy không bịa lý do lệch, để trống.
- Số gõ gấp 10 lần hoặc dưới 1/10 tồn sổ thì hỏi lại người đếm một lần, không chặn, không cho thấy tồn sổ.
- Đang đếm phiếu này thì không ai thấy tồn sổ, kể cả người có vai quản lý kho (v1185, 29/12/2026: thủ kho có vai Stock Manager nên thấy sẵn số máy). Chốt xong mới hiện.
  Phiếu huỷ còn mở lại được nên cũng che. Chốt mà lệch thì chuông app giám đốc nêu món lệch, bất kể ai ghi sổ (`kiem_ke.bao_lech_khi_chot`). "Đã ghi sổ" chỉ `_ghi_so` đặt được, lưu thẳng thì chặn.
- Chọn món ở kho bếp: món có tồn sổ cao hơn cả lượng nhận 30 ngày qua lên trước, món đắt trước (anh Việt chọn "Đếm trước món sổ vô lý" 31/12/2026, v1284).
  Đã đếm trong 30 ngày thì không đẩy lên nữa. Vẫn 10 món. Kho tổng giữ dự trữ nên không áp. Một nguồn `kiem_ke.ton_vo_ly`, ca chốt `thu_kiem_ke_xoay_646`.
- Không ghi được (chưa có giá vốn, sổ kho khoá) thì giữ số đếm, để Chờ duyệt kèm lý do cho kế toán.
- Nhắc lại 01/01/2027, v1368, nguyên văn: "Anh đã đồng ý cứ kiểm kê thì nhập luôn mà. Đâu cần duyệt". Áp cho mọi số đếm nhân viên lưu hằng ngày, gồm đếm bánh mùa:
  lưu là có hiệu lực ngay, không thiết kế bước chờ người khác nhận. Lệch hẳn (từ 10 cái và gấp 10 lần) thì hỏi lại chính người đếm một câu, không chặn, không nói số hệ thống.
  Một nguồn `mua_vu_dem.luu`, mốc `mua_vu_dem_thuan.lech_han`; ca chốt `thu_mua_vu_dem_1229` (khung), `thu_truong_phong_sales_1229` (bench).
- Cửa hàng D1, NVHTN tự đếm (anh Việt chọn trên thẻ 02/01/2027, v1421): "Lệch dưới 2 triệu thì vào sổ luôn". Thiếu Nợ 1381, thừa Có 3381. Từ 2 triệu thì chờ kế toán.
  Chính sách tự động theo cổng H10.5. Một nguồn `kiem_ke.may_vao_so_duoc`, mức `kiem_ke.MUC_TU_VAO_SO`, số tiền đọc từ chính sổ kho vừa ghi (`tong_lech`), vượt mức thì lùi cả phiếu điều chỉnh.
  Cách hiểu của người làm, sửa được: lệch là thiếu cộng thừa, không bù trừ; chỉ khi người giữ kho đó (hoặc người ghi sổ được) chốt đúng ngày kiểm; món chưa có giá vốn thì phiếu chờ kế toán. Ca chốt `thu_kiem_ke_cua_hang_1421` (khung và bench).
- Phiếu kiểm kê lập tay khác (cả kho, cuối tháng, tồn đầu kỳ) vẫn do người có quyền ghi sổ. Ca chốt: `thu_dem_ngay_vao_so_1085` (khung và bench).
- Chưa đếm xong thì không Ra ca (anh Việt 28/12/2026: "đưa luôn vào việc phải làm nếu không làm thì không được check out", v1146). Áp cho bộ phận có phiếu:
  Bếp Pastry, Bếp Baker, Sonneto Lab, Kho; một người đếm là cả bộ phận xong. Xong nghĩa là đã nhập đủ món và chốt phiếu, không có lối Không làm được.
  Không giữ người lại khi tắt Đếm hôm nay, ca của hôm qua, kho không có món đến hạn, tài khoản không có quyền đếm, hay máy đọc lỗi.
  Một nguồn: `kiem_ke.viec_dem_cua_toi`; chặn ở `cong_viec.kiem_ra_ca`; công tắc riêng `chan_dem`. Ca chốt: `thu_dem_chan_ra_ca_1146`.

## Việc trên hệ thống trước khi Ra ca (anh Việt chốt 28/12/2026, v1163)
- Nguyên văn: "Phải làm được việc trên hệ thống nữa. Và hệ thống phải là người giám sát nhân viên." Anh chọn "Cả 8 việc: khoá 3, nhắc 5".
- Khoá Ra ca: chốt két, nhận hàng chuyển tới, kết thúc đơn đang giao. Chỉ nhắc: đếm phiếu nhập, soạn hàng, phiếu xuất nháp, khách chờ quá 2 giờ, đặt mua và đơn mua quá hẹn.
- Máy tự biết xong từ phiếu. Không có nút tự bấm Đã xong ở bất cứ đường nào.
- "Phần việc bắt buộc khi ra ca em nhớ cho công tắc để tắt nhé phòng mấy bạn khiếu nại": mọi việc giữ Ra ca phải có công tắc tắt riêng trong Cài đặt nhân sự, kèm ca kiểm tắt là hết giữ.
- Kẹt thật thì báo lý do rồi vẫn Ra ca, điểm 0 tới khi quản lý chấp nhận. Máy đọc lỗi thì không giữ người lại.
- Chỉ tính phiếu phát sinh từ lúc bật, không bắt gánh tồn cũ. Chốt két và khách chưa ai nhận là việc của người về sau cùng.
- Đếm bánh cuối ngày giữ Ra ca (anh Việt 01/01/2027, v1334): "Mấy cái việc mà đếm số này thì em phải cho vào việc cứng, nếu mà không làm thì sẽ không check out được." Giữ người về sau cùng có quyền đếm ở từng quầy và ở tủ Sales, tới khi mọi món trên tấm Đếm bánh có số. Đếm một lần trong ngày là đủ, món đếm từ sáng không phải đếm lại (anh Việt chọn 01/01/2027). Vẫn có công tắc tắt, vẫn có lối Không làm được. Một nguồn `kiem_cuoi_ngay.con_phai_dem`. Ca chốt `thu_dem_banh_ra_ca_1334` (khung và bench).
- Việc nào cũng có nút Khoá Ra ca (anh Việt 01/01/2027, v1351): "Em làm luôn cái nút khóa ra ca cho tất cả các việc sau này thêm vào đi. Có nút đó vào trong tất cả các việc để chủ động thêm bớt. Em khỏi cần phải deploy." Mọi việc ở Giao việc tự động, tự thêm lẫn trên hệ thống, có đủ Khoá Ra ca, Chỉ nhắc, Tắt; không còn công tắc chung. Thêm việc hệ thống mới thì phải có đủ ba nút và chạy được lối Không làm được. Nút đọc lúc Ra ca (`cong_viec.ma_khoa`), không đọc ô chép lúc giao. Ca chốt `thu_nut_khoa_1340` (khung và bench).
- Gửi giấy bếp là việc trên hệ thống từ v1351, mặc định Tắt vì còn chờ đọc ảnh nhóm Zalo ghi nhận đúng.
- Bỏ việc Bếp ghi sản lượng (anh Việt 28/12/2026 18:09): tháng đầu nhập từ ảnh tờ giấy bếp, hết tháng hỏi lại.
- Một nguồn: `viec_he_thong.py`; chặn ở `cong_viec.kiem_ra_ca`. Ca chốt: `thu_viec_he_thong_1163` (khung và bench).

## Số ở mọi ô điền có dấu ngăn cách (anh Việt chốt 23/12/2026, nhắc lại 27/12/2026, v1087)
- Số thì luôn có dấu ngăn cách ở mọi ô điền, không chỉ ở chữ bên cạnh: 26.500, 1.234,5. Dấu chấm ngăn hàng nghìn, dấu phẩy là số lẻ, máy tự chấm khi gõ.
- Làm ở lõi app, không sửa từng màn. Số điện thoại, mã xác nhận, số tài khoản, mã số thuế, số căn cước, năm thì để nguyên dãy số.

## Tem hộp bánh in lúc nhận bánh (anh Việt chọn 27/12/2026, v1091)
- Nơi nào nhận bánh nơi đó in tem (Sales, D1, NVHTN), ngay trên màn Nhận bánh. Bếp không in tem hộp.
- Không bắt cài QZ Tray: máy chưa có thì in từ hộp thoại trình duyệt, màn nhắc tên máy và khổ giấy (28/12/2026, v1136).
- Tem ghi "Nên dùng trước", không ghi "Hạn dùng". Có mã vạch của món.
- Chữ bảo quản: "BẢO QUẢN TỦ MÁT 2 - 4°C" (không ghi 0°C vì đó là đóng băng), "BẢO QUẢN TỦ ĐÔNG", "BẢO QUẢN NHIỆT ĐỘ PHÒNG", kèm hình. Một nguồn: `an_toan_mon.BAO_QUAN`; ca chốt `thu_tem_nhan_banh_1091`.
- Ngày đóng gói do người nhận chọn, không lấy giờ hoàn tất lệnh sản xuất vì bếp hoàn tất gom. Món chưa có hạn dùng thì chừa chỗ viết tay, máy không đoán.

## Giấy cân của bếp in thành bộ theo bánh (anh Việt chốt 27/12/2026, v1095)
- Mỗi bánh một bộ, mọi size chung một bộ; nhiều bán thành phẩm chung một tờ. Mỗi bếp một xấp; phần Bếp Baker làm cho bánh của Bếp Pastry nằm ở xấp Bếp Baker, ghi cho bánh nào.
- Bán thành phẩm từ 2 bánh trong lần in cùng dùng thì nằm ở bộ Dùng chung, cân một lần, xếp trên cùng. Một nguồn: `giay_bep_bo.soan_bo`, lượng cần khớp Sổ kho máy soạn.
- Tờ ráp bánh chỉ in công thức cho 1 cái như Phiếu cân mẻ thành phẩm, không in cột nhân sẵn theo số bánh (anh Việt 27/12/2026, v1118).
- Tờ in theo bánh và phiếu cân mẻ thành phẩm có ảnh món ở góc để bếp nhận ra bánh, khỏi tìm ảnh nơi khác (anh Việt 27/12/2026, v1118).
- Giấy in cho bếp: ô điền số nào cũng in sẵn đơn vị; số cái ghi vào ô từng size, không dùng một ô ghi gộp số cái với size. Ca chốt `thu_giay_bo_1095`.

## Web nhận bánh ổ đặt trước xa ngày (anh Việt chọn 27/12/2026)

- Web nhận bánh ổ đặt trước tới 31/01/2027. Ngày mai, ngày kia, ngày thứ ba giữ luật cũ (phiếu ngày mai, BTP sẵn).
- Từ ngày thứ tư, mỗi cỡ của mỗi bánh nhận tối đa 5 bánh một ngày, chỉ đếm đơn khách đặt trên web. Ngày cuối và số bánh sửa ở màn Kiểm bánh, không cần cập nhật phần mềm.
- Một nguồn cho thẻ web, cửa nhận đơn, cửa giữ hàng và màn Kiểm bánh: `dat_xa_web`. Đọc cài đặt hỏng thì web trở lại ba ngày. Ca chốt: `thu_dat_xa_web_1096` (khung và bench).
- Tháng chưa duyệt menu: bánh mà mọi cỡ đều hết BTP sẵn thì không nhận ngày xa (cách máy hiểu là bếp đã thôi làm). Hộp bánh và bánh theo mùa vẫn theo lịch riêng của Bánh mùa.
- Menu đặt trước theo tháng (anh Việt đồng ý 27/12/2026): máy soạn từ bánh bán đều 60 ngày kèm số gợi ý, quản lý duyệt trong nút Đổi ở Kiểm bánh, không thêm màn. Tháng đã duyệt thì web nhận đúng theo menu, mỗi cỡ một số, không xét BTP hôm nay. Chưa duyệt thì không đổi gì. Từ 31/12/2026 anh Việt chốt mỗi lần chỉ mở nửa tháng (1 tới 15, 16 tới cuối tháng), nửa sau dùng lại menu nửa đầu để duyệt tiếp; trước kỳ mới 7 ngày máy nhắc riêng người giữ mảng `bh_menu_web`. Một nguồn: `menu_dat_truoc` và `dat_xa_web.tran_theo_thang`. Ca chốt: `thu_menu_dat_truoc_1100`.

## Một màn Đơn hàng, gộp Vận đơn (anh Việt chọn phương án A ngày 27/12/2026 08:33, v1097)
- "Quản lý 2 tab riêng... nhìn qua nhìn lại dễ bị quáng gà lắm". Vận đơn gộp vào Quản lý đơn hàng đặt trước, đổi tên thành Đơn hàng. Không làm lại danh sách vận đơn thứ hai cho Sales, quản lý, Kế toán.
- Mỗi đơn một dòng, đúng một nhóm việc (một nguồn `so_don_thuan.nhom_viec`), trên dòng chỉ có một nút là việc kế tiếp (`sddViec`).
- Đơn mã VGB sửa ngay trên màn. Đơn Pancake cũ phân công, gọi xe, thu tiền ở đây, nội dung vẫn sửa trên Pancake.
- Nhân viên giao hàng giữ màn Vận đơn, chỉ thấy đơn của mình.
- Gộp chuyến, Xếp tuyến, In phiếu, Đối soát COD nằm trong nút Giao nhiều đơn. Ca chốt `thu_mot_man_don_hang_1090`.
- Ô tìm ra cả đơn ngoài ngày và bộ lọc đang xem, ghi rõ là ngoài phần đang lọc. Bảng phân công ghi rõ đang phân công đơn nào. Chọn nhiều đơn có Chọn tất cả, Bỏ chọn tất cả. Mã đơn nằm trong ô nổi bật ở đầu thẻ và đầu bảng xem đơn (anh Việt 27/12/2026 12:08). Địa chỉ và ghi chú của khách không cắt đứt giữa chữ.
- Chống nhầm đơn: anh Việt chọn làm cả 8 việc (27/12/2026 12:09), chi tiết ở [chong-nham-don-hang](chong-nham-don-hang-27-12-2026.md). Chỉ nhắc, không chặn. Mọi đường phân công (một đơn, gộp chuyến, xếp tuyến, gọi xe, tự nhận) đi qua một phép so `van_don._so_thay` sau khi khoá dòng. Ca chốt `thu_chong_nham_1090` (khung và bench).

## Phiếu điều chuyển kho không qua Sales (anh Việt chọn "Bỏ hẳn khỏi Sales" ngày 27/12/2026 16:09, v1102)
- Hàng đi thẳng từ kho giao sang kho nhận. Phiếu điều chuyển không sinh vận đơn, không có nút lập vận đơn, không làm kho đi đường.
- Vận đơn kho cũ giữ nguyên trong hệ, chỉ ẩn khỏi màn của Sales qua một hàm `van_don.loc_don_khach`. Người giao vẫn thấy tờ đã phân công cho mình.
- Chỉ Kho D1 và Kho NVHTN phải bấm Đã nhận và được nhắc (`nhan_dieu_chuyen.KHO_PHAI_NHAN`). Kho khác không phải bấm, vẫn khai được khi đếm thấy lệch.
- Ca chốt `thu_dieu_chuyen_1102` (bench), `thu_so_don_745`, `thu_nhac_viec_802` (khung).

## Khách tự dùng điểm trên link của đơn chat (anh Việt 27/12/2026 21:39, v1120)
- Nguyên văn: "Làm sao cho khách dùng điểm được khi chat để lên đơn, mà nhân viên không cần phải thao tác. Chắc là nên làm ở trong cái link thanh toán."
- Luật điểm giữ như trang đặt bánh (v652). Mã xác thực chỉ gửi về số người đặt đọc từ đơn ở máy chủ, chưa xác thực thì không trả số dư.
- Điểm nằm ở ô riêng của đơn (`giam_diem`, `diem_tru`), mọi lần đổi đi qua `cua_don.sua` dưới khoá đơn, cùng giao dịch với sổ điểm. Nơi đọc đơn thấy phần điểm trong `total_discount` (`so_don_erp_thuan.hien`), không nơi nào tự cộng.
- Đơn huỷ, bớt món, trả theo số cũ, quá ngày nhận 3 ngày chưa trả: hệ thống tự trả điểm. Hoá đơn đã ghi sổ thì không đổi tổng đơn nữa.
- Điểm trả lại vì Sales sửa đơn bớt tiền thì nhớ ở `diem_cho_lai`; Sales sửa tăng lại thì giữ lại đúng phần đó (02/01/2027, v1404). Một nơi tính: `diem_don.con_sau_sua`, cho cả xem trước và lúc lưu.
- Ca chốt `thu_diem_don_1117` (khung và bench).
- Mọi chỗ khách trừ điểm phải nhận được mã xác nhận qua cả Zalo và WhatsApp, khách tự chọn (27/12/2026 21:59).
- Khách xác nhận số ở đúng trang đăng nhập The Vagabond Club, thẻ điểm dùng đúng kiểu thẻ Thành viên của trang đặt bánh; không vẽ thêm bước nhận mã riêng cho từng trang. Chữ cho khách ghi "giảm giá", không ghi "giảm tiền" hay "giảm số tiền" (27/12/2026 22:11).

## Link đơn là trang thanh toán chung (anh Việt 27/12/2026 23:08, v1120)
- Nguyên văn: "Khách chuyển khoản thì chuyển, còn thanh toán bằng thẻ thì thanh toán bằng thẻ. Rồi tùy theo kênh mà bên đơn của khách sẽ được chọn phương thức thanh toán tương ứng."
- Mọi đơn VGB trả trước có đủ hai cách trên cùng link, Sales chọn cách nào cũng vậy. Số thẻ chỉ điền ở trang của OnePay.
- Cách trả của đơn theo tiền thật đã về (`trang_don_thuan.cach_da_tra`). Trả cả hai kênh thì hoá đơn nháp có hai dòng; trả hai lần thì kế toán nhận tin hoàn (`cua_don._bao_tra_hai_lan`).
- Số tiền là thứ to nhất trên trang; đồng hồ đếm ngược chỉ nằm trong một khung nhỏ.
- Ca chốt `thu_mot_link_1085`, `thu_the_so_don_1085` (khung và bench).

## Link OnePay chỉ nhận thẻ (anh Việt 30/12/2026, v1260)
- Trang OnePay để trống loại thẻ thì hiện cả mã VietQR riêng của OnePay. Khách chuyển khoản vào đó: tiệm mất phí, tiền về chậm, SePay không thấy.
- Mọi link app tạo đều gửi cổng đúng một loại thẻ: quốc tế hoặc ATM nội địa, khách chọn trước khi sang OnePay. Một nguồn `onepay.card_list_cua`, `onepay.tham_so_tra` không bao giờ để trống. Chuyển khoản chỉ dùng mã QR SePay của đơn.
- Link tạo tay trên trang quản lý OnePay nằm ngoài app, app không khoá được.
- Ca chốt `thu_link_chi_the_1258`.

## Đơn sỉ web có vận đơn như đơn lẻ (anh Việt 27/12/2026 15:48, v1102)
- Đơn sỉ đã chốt ngày giao và đủ điều kiện tiền tự có đúng một vận đơn, phân công ở màn Đơn hàng. Quán điền địa chỉ giao lúc đặt, đơn sau tự điền.
- Đơn sỉ chờ khách đồng ý ngày mới, hoặc bị rút phiếu thu, thì vận đơn tạm dừng, đủ điều kiện lại thì tự mở để phân công lại. Có hoá đơn mà vận đơn bị huỷ thì đơn vẫn Cần phân công.
- Vận đơn đơn sỉ không thu tiền hộ: tiền theo công nợ. Ca chốt `thu_si_van_don_1102` (khung và bench).

## Đánh giá Google trong phân hệ Khách hàng (anh Việt chọn trên thẻ 27/12/2026, v1127)
- Đánh giá của khách trên Google về app và trả lời tại app. Chỗ chính là ô riêng Đánh giá Google trong phân hệ Khách hàng; bên Chat chỉ có nút mở sang.
- Hệ thống soạn sẵn, người bấm gửi từng câu, app ghi tên người gửi. Từ v1171 có công tắc tự trả lời, giám đốc bật là lời đồng ý Google đòi; anh Việt chọn 28/12/2026: 4, 5 sao tự gửi, 1 tới 3 sao người gửi.
- Khách chấm 1 tới 3 sao: câu trả lời mời khách nhắn Zalo của tiệm (anh Việt chọn trên thẻ 29/12/2026, v1217), không hứa quà trong câu công khai, không tặng quà để đổi lấy sửa hay gỡ đánh giá. Khách nhắn tới mới xử lý và cấp mã đền bù.
- Đánh giá đã trả lời thẳng trên Google thì app không đè khi người bấm chưa xem câu đó. Ca chốt `thu_danh_gia_google_1124` (khung và bench).

## Đơn Sales hôm trước đã đủ điều kiện thì máy tự ghi sổ (anh Việt chọn "Máy tự làm" 28/12/2026 08:11, v1132)
- Đơn còn nháp của ngày trước mà nay đủ điều kiện (tiền về sau nửa đêm): máy chuyển sang hôm nay, ghi sổ, xuất hoá đơn ngày đó. Báo số đơn cho Kế toán để biết, không phải bấm. Đây là chính sách tự động cho đường ghi sổ này (H10.5).
- Một nguồn với nút của kế toán: `ban_hang._keo_va_xep`. Theo công tắc tự ghi sổ cuối ngày. Tối đa 14 ngày tính theo ngày bán gốc.
- Không tự chuyển đơn qua năm: từ 01/01/2027 thuế 10%, đơn bán năm 2026 để kế toán quyết.
- Từ v1229 (anh Việt đồng ý 30/12/2026): bill quầy ngày cũ đã đủ điều kiện cũng tự ghi sổ như trên. Bill chuyển khoản phải thấy đủ tiền trên sao kê, bill cà thẻ phải có mã. Tiền mặt của quầy trên phiếu nộp quỹ vẫn tính theo ngày bán. Ca chốt `thu_bill_quay_cu_1229`.
- Tin 23:55 chỉ nêu lỗi ghi sổ trong 24 giờ qua; thứ Hai kèm số đơn nháp đã quá 14 ngày để không đơn nào rơi khỏi mọi tin (v1229).
- Ca chốt `thu_don_hom_truoc_1132` (khung và bench).

## Kết quả rà hiện trong từng hồ sơ thanh toán; đồ ăn, dịch vụ không cần phiếu nhập (anh Việt 28/12/2026, v1134)
- Giám đốc mở từng hồ sơ đang chờ mình duyệt thì thấy kết quả rà (Nên duyệt, Cần xem, Chưa nên duyệt) và lý do, cùng một phép rà với màn Rà hồ sơ chờ duyệt (`ra_app.mot`, `ra_app.ds`). Chỉ nhắc, không chặn nút Giám đốc duyệt.
- Đồ ăn, sửa chữa, in ấn, dịch vụ mua về dùng ngay, ghi thẳng chi phí thì không có phiếu nhập kho. Không màn nào nhắc thiếu phiếu nhập cho các hoá đơn này. Chỉ hàng còn treo ở tài khoản chờ phiếu nhập mới được nhắc (`lo_chi._nhap_cua`).

## Máy tự ghi sản xuất bánh mỗi đêm (anh Việt 28/12/2026, v1135)
- Anh chọn "Từ nay máy tự ghi, không ai bấm": đêm nào máy cũng ghi sổ kho theo số bán và Kiểm bánh, bếp chỉ báo khi lệch. Đây là chính sách tự động đã duyệt cho đường ghi sổ này (H10.5).
- Chỉ xét hoá đơn từ ngày ở ô "Máy tự ghi sản xuất từ ngày"; trống là tắt. Ngày bật do Giám đốc quyết, không đặt sẵn lúc cài.
- Chỉ bánh thành phẩm có công thức mặc định đã duyệt. Bánh còn ở kho khác thì thiếu phiếu chuyển, không làm thêm. Không ghi lùi ngày, không ghi âm kho.
- Ghi theo công thức không đo được hao hụt, chỉ kiểm kê mới đo. Phiếu máy ghi không được tính là số bếp cân.
- Một nguồn: `may_ghi_sx.py`. Ca chốt `thu_may_ghi_sx_1134` (khung và bench).
- Kho bếp thiếu nguyên liệu thì lượt đêm tự chuyển về trước khi ghi (v1170). Nguyên văn anh Việt 28/12/2026 23:13: "Khi chuyển từ kho tổng thì có những cái như kiểu là rượu là một chai 750ml thì phải chuyển cả chai, đừng làm cho kho tổng bị lẻ."
- LUẬT Kho tổng 307: hàng rời kho đi nguyên chai, bao, hộp theo quy cách khai trên món (`tu_chuyen_nvl.quy_cach`). Sổ đang có phần lẻ đủ dùng thì chuyển hết phần lẻ đó. Kg, Lít không phải quy cách. Món chưa khai quy cách thì máy không tự chuyển. Lab và bếp kia chuyển đúng số thiếu.
- Đang có phiếu xin chờ giao mã nào thì máy chỉ chuyển đúng mã đó, không thay bằng mã hãng khác: phần đối trừ phiếu xin chỉ nhận đúng mã, chuyển mã khác là Kho tổng giao hai lần.
- Bếp đếm kho trước hay sau khi làm bánh (`may_ghi_sx._lam_mot_banh`): bán trước lần đếm thì bánh chắc chắn làm trước; bán sau lần đếm thì xem số đếm hụt so với sổ có khớp nguyên liệu bánh dùng không (`truoc_dem`), xét tới lần đếm của ngày liền trước. Làm trước thì cả chuỗi phiếu ghi ngay trước lần đếm, số đếm giữ nguyên. Làm sau thì trừ sau lần đếm. Hụt nửa chừng là chưa rõ: để chờ, nêu lý do cho kế toán. Trước lần đếm sổ không đủ thì cũng để chờ, không trừ vào hàng về sau.
- Bánh làm cho hoá đơn nào chỉ trừ cho hoá đơn đó trong lượt đêm (`tran_hoa_don`): hoá đơn cũ chưa làm được vẫn chờ, không lấy bánh của hoá đơn mới.
- Chỉ lượt đêm được tự chuyển và ghi lùi. Bếp bấm Hoàn tất mà thiếu thì vẫn gửi phiếu xin như v655. Ca chốt `thu_tu_chuyen_nvl_1170` (khung và bench).

## Trang hộp Tết và màu tiêu đề món (anh Việt 28/12/2026, v1136)
- Tiêu đề món và tiêu đề mục trên nền đen của trang khách dùng xanh Robin, không dùng màu cam vì khó đọc. Màu cam còn ở nền nút, trạng thái và lời nhắc.
- Hộp Tết Eau de Mùi miễn phí giao nội thành từ 5 hộp, nội thành là trong bán kính 7 km. Bánh thường giữ mức 1.000.000 đ.
- Đơn có cả hai: đủ một trong hai mức là miễn phí, tiền hộp không cộng vào mức của bánh thường. Đơn đã đặt giữ phí cũ. Một nguồn: `mien_phi_km.xet_hop`, trang khách `xetMienPhi`. Ca chốt `thu_hop_tet_vi_phi_1135` (khung và bench).
- Vị trong hộp hiện bằng thẻ có hình theo khung catalogue, chữ sửa ở Biên tập web. Mô tả giữ dấu xuống dòng như đã gõ.

## Đơn khách tự lấy qua bước phân công (anh Việt 28/12/2026 09:04, v1137)
- Nguyên văn: "Hệ thống không tự xếp đơn vào mục "Khách tự lấy" nữa. Tất cả các đơn này chuyển về mục "Cần phân công" để gắn thẻ vận chuyển. Thẻ "Khách tự lấy" sẽ được gắn sau, ở bước phân công".
- Đơn ở ô Khách tự lấy là đơn đã gắn điểm lấy (`so_don_thuan.nhom_viec`). Khách hẹn gì đọc ở `Van Don.cach_nhan`, không suy từ người chở (`so_don_thuan.hen_tu_lay`).
- Khách đổi qua lại thì máy hỗ trợ tối đa: đổi sang tự lấy bỏ phí giao và nhắc số phải trả lại; đổi sang giao thì tra phí, mời gửi mã QR phần thiếu. Luôn có lối chỉ phân công, không chặn.
- Tiền trả lại chỉ ra khi Kế toán duyệt phiếu Chuyển lại tiền dư; bước đổi đơn không ghi sổ. Ca chốt `thu_khach_tu_lay_1134` (khung và bench).

## Đơn mang và tìm được bằng mã riêng của nguồn (anh Việt 28/12/2026 09:31, v1137)
- Nguyên văn: "Cả đơn o2o hay đơn gì nó cũng có mã đơn riêng của nó thì phải ghi vào trong đơn khi đổ về màn quản lý hết chứ để có thể tra cứu, tìm kiếm", "khách nói chuyện bằng mã đơn web chứ đâu có biết cái mã đơn VGB nội bộ".
- Nguồn đơn mới phải ghi mã của mình vào `r["ma_goc"]` ở `so_don`; chip dựng ở một nơi `so_don_thuan.ma_nguon`. Tìm ngoài khoảng ngày đi qua `tim_ma_don.tim`, nguồn mới thì thêm một phép đọc ở đó.
- Trên thẻ đơn, bánh đứng trước phụ thu, dĩa, nĩa, cả chữ lẫn ảnh (`so_don_thuan.banh_truoc`, 28/12/2026 09:36).

## Mỗi đơn một số tài khoản riêng (anh Việt 27/12/2026 23:30 và 23:36, v1150)
- Nguyên văn: "Cái này là bởi vì khách được phép sửa thông tin chuyển khoản", "hồi trước dùng Pancake thì đã có mã QR ảo nên khách không sửa được. Nên là chuyển về một cái là khớp luôn". Anh chọn "Cho tạo 50 số".
- Số khai ở màn Tài khoản nhận tiền, không ghi vào repo. Cấp xoay vòng ở một nơi `tk_rieng.cap`; số đơn đang cầm nằm ở ô `stk_rieng` của sổ đơn.
- Tiền vào số riêng mà nội dung hết mã thì nối vào đơn từng cầm số đó còn thiếu đúng số tiền ấy (`noi_tien_don.quet_so_rieng`). Nội dung mang mã chứng từ khác thì mã đó được ưu tiên.
- Không có đường ghi sổ mới: hoá đơn vẫn qua cửa chốt đang chạy. Hết số thì dùng tài khoản chung, không chặn đơn.

## Tin giao hàng tự gửi cho khách, không chờ người bấm (anh Việt 28/12/2026, v1139)
- Nguyên văn: "tin gửi link giao hàng cho khách đã bật rồi nhưng mà không tự gửi, các tin khác cũng vậy".
- Đơn lên từ Chat tư vấn khách: đã phân công nhân viên giao hàng hoặc đã chọn hãng xe thì khách tự nhận tin kèm link, sớm nhất một tiếng trước khung giờ. Khách tự lấy đã có điểm nhận thì nhận tin Bánh sẵn sàng từ đầu khung giờ.
- Giờ hẹn riêng (anh Việt chọn trên thẻ 01/01/2027 12:11, v1353): đơn nhân viên của tiệm giao mà ghi chú có giờ hẹn nằm trong khung thì tin đang giao gửi trước giờ hẹn một tiếng, không gửi từ đầu khung. Đơn đi xe hãng, đơn không ghi giờ giữ như cũ. Nhân viên bấm Bắt đầu giao thì gửi ngay. Một nguồn: `tin_tu_dong_thuan.gio_hen`. Ca chốt `thu_tin_giao_tu_gui_1136`.
- Mỗi đơn mỗi loại tin một lần, dùng chung khoá với các nút. Đơn Tạm, đơn đã huỷ, xe chở bánh ra quầy thì không gửi.
- Ca chốt `thu_tin_giao_tu_gui_1136` (khung và bench).
- Đơn web chỉ có số điện thoại nên gửi tin Zalo theo mẫu, chỉ cho số người đặt; đơn Pancake thì không (anh Việt chọn trên thẻ 28/12/2026 11:35, v1141). Ca chốt `thu_tin_giao_web_1141`.

## Quà tặng kèm đơn đặt là chương trình Khuyến mãi, máy tự thêm thành món 0 đ (anh Việt 28/12/2026 17:02 tới 17:30, v1161)
- Nguyên văn: "máy sẽ tự đếm rồi tự cộng, chứ nghĩ sao làm tay thế này", "Nó phải thành một món chứ. Nó cũng có giá mua vào và được hạch toán như hàng tặng mà", "Sao cái này mà cũng cần phải deploy hả em? Rồi sau này muốn làm như vậy thì lại phải chờ em à?", "thực ra nó chỉ đơn giản là quà tặng... Phải làm những cái gì mang tính phổ quát chứ".
- Một chỗ khai: màn Khuyến mãi trong app, Tặng món hoặc Mua X tặng Y, nút Máy tự thêm vào đơn đặt. Không khai ở mùa, không khai trên Desk, không viết riêng cho một món.
- Đơn web và đơn Sales qua chung một cửa `cua_don`, quà vào đơn ngay lúc lưu. Sales không thêm món, không giảm tay. Lỡ thêm ở đơn mới thì máy đổi món đó sang 0 đ, không vừa tính tiền vừa tặng (anh Việt 28/12/2026 17:56: "Vẫn hiện giá tiền"). Quà không bao giờ chặn đơn. Riêng món Sales tự thêm đã đổi sang quà mà lượt cuối vừa hết lúc bấm Tạo đơn: máy trả món về dòng tính tiền và dừng đúng một lần cho Sales chọn, vì tiền khách trả khác đi. Đơn đã ghi sổ hoá đơn thì phần quà không đổi nữa.
- Tặng món: mỗi đơn một phần. Mua X tặng Y: theo bộ. Đơn đã có quà thì giữ dù chương trình hết hạn; huỷ hoặc bỏ món phải mua thì trả lượt.
- Giới hạn theo số món quà (anh Việt 29/12/2026: "gia hạn quà thành 150 hộp đầu tiên không cần tính ngày", "tính theo hộp", chọn mỗi hộp một khăn; v1179): ô Tổng số món quà, đơn cuối nhận phần còn lại, quà đơn đang giữ không bị lấy lại. Quầy, đơn web, đơn Sales, đơn Pancake cũ và câu trên web cùng đọc một phép `khuyen_mai.qua_con`. Ca chốt `thu_so_qua_1179` (khung và bench).
- Ghi sổ hoá đơn: trừ kho món quà, giá mua vào giá vốn 632 cùng món bán. Anh Việt chọn trên thẻ 30/12/2026, theo câu trả lời của kế toán trưởng, thay cách ghi chi phí biếu tặng 64181 của v1161: quà này chỉ có khi khách mua. Đơn Hàng tặng không kèm mua vẫn ghi 64181. Tờ đã ghi sổ giữ nguyên (v1262).
- Ca chốt `thu_qua_tang_1161` (khung và bench).

## Đơn Hàng tặng tự trừ kho từ 01/01/2027 (anh Việt 30/12/2026 "Làm đi", v1265)
- Kế toán trưởng trả lời 30/12/2026: từ 01/01/2027 bật xuất kho tự động cho hàng tặng. Đơn ghi trước ngày đó không trừ bù.
- Ghi sổ thì trừ kho điểm bán, giá vốn vào 64181 theo sổ kho. Thiếu hàng, thiếu lô, chưa khai kho đều KHÔNG chặn ghi sổ (luật 23/12/2026): đơn mang dấu Chưa trừ kho, trừ bù đi chung đường với hoá đơn bán (`tru_kho_bu`), khác mỗi tài khoản.
- Phép đếm tồn, chia lô dùng chung `hach_toan_kho.xet_ton`. Ca chốt `thu_kho_tang_243` (khung), `thu_hang_tang_kho_243` (bench).

## Đơn mua: mỗi kho nhận một đơn (anh Việt 28/12/2026, v1144)
- Nguyên văn: "cần ghi chú được kho nhận ở trên PO". Thu mua cần đơn tách theo chi nhánh để nhà cung cấp giao đúng địa chỉ.
- Gom yêu cầu mua chốt một nhà cung cấp mà hàng về nhiều kho thì lập mỗi kho một đơn (`gom_mua.chot`). Đơn có sẵn nhiều kho thì bản in ghi kho dưới từng món (`in_don_mua.vgb_kho_giao`). Ca chốt `thu_gom_theo_kho_1142` (khung và bench).
- Phiếu nhập trên Desk không tự điền ô Nhập vào kho khi các dòng khác kho: ERPNext chép ô đó xuống mọi dòng (`purchase_receipt.js`, v1147, ca `thu_pnk_kho_1147`).

## Hai phiếu xin cùng một món về cùng kho (anh Việt 28/12/2026, v1157)
- Cùng món, đơn vị, kho, giá, hãng thì đơn mua một dòng, để nhập kho và nối hoá đơn dễ hơn (14:20). Phần của từng phiếu xin ghi ở ô ẩn `vgb_gop_phieu` trên dòng đơn; chỉ `gop_dong_mua.py` đọc và ghi ô này. Hàng về một phần thì chia cho phiếu cần trước.
- Món xin hai lần: máy nhắc, Thu mua bấm Lấy phiếu mới nhất hoặc Cần cả hai; không chặn, không tự bớt số (anh chọn trên thẻ 14:15). Lúc xin cũng nhắc nếu kho đó đã có phiếu chưa mua. Phiếu hệ thống tự soạn không tính là xin trùng.

## Đơn vị mua: máy tự chọn và nhắc (anh Việt 28/12/2026, v1143)
- Nguyên văn: "làm sao để không gõ nhầm 3ML, máy phải nhắc hay tự map chứ".
- Phiếu xin mua lấy đơn vị theo `don_vi_mua.chon_don_vi`: đơn vị mua đã khai, Kg cho hàng cân, đơn vị hay mua nhất trong một năm, quy cách duy nhất. Xin dưới một phần mười của một đơn vị mua thì nhắc, KHÔNG chặn, không tự đổi số đã gõ. Thu mua bấm tính lại ở Gom rồi chốt thì đơn vị trên phiếu xin được sửa theo (3 ML thành 3 Chai), có ghi vết; không sửa thì ERPNext giữ đơn mua ở dạng nháp vì vượt số xin. Ca chốt `thu_don_vi_mua_1143` (khung và bench).

## Đơn mua: mỗi kho nhận một đơn (anh Việt 28/12/2026, v1142)
- Nguyên văn: "cần ghi chú được kho nhận ở trên PO". Thu mua cần đơn tách theo chi nhánh để nhà cung cấp giao đúng địa chỉ.
- Gom yêu cầu mua chốt một nhà cung cấp mà hàng về nhiều kho thì lập mỗi kho một đơn (`gom_mua.chot`). Đơn có sẵn nhiều kho thì bản in ghi kho dưới từng món (`in_don_mua.vgb_kho_giao`). Ca chốt `thu_gom_theo_kho_1142` (khung và bench).

## Mua trên Shopee: hệ thống soạn sẵn, người bấm mua (anh Việt chọn 28/12/2026, v1145)
- Hệ thống không tự đặt hàng, không đăng nhập, không trả tiền trên sàn. Nó nhớ link và phân loại theo cặp món và nhà cung cấp (`Vagabond Link Mua`), chia theo kho nhận, soạn địa chỉ và thông tin hoá đơn ngay trong chi tiết Đơn mua hàng (`dat_san.khoi`).
- Không lưu link vào bảng Item Supplier: Gom yêu cầu mua đọc bảng đó trước, thêm dòng là đổi nhà mặc định của món.

## Người nhận bánh không thấy giá; xác nhận trước khi giao (anh Việt 28/12/2026, v1149)
- Nguyên văn: "nhớ là không có giá tiền em nhé vì người nhận nhiều khi là người được tặng". Link, tin, trang gửi người nhận không có giá, tổng tiền, mã QR hay nút thanh toán. Dùng trang theo dõi giao hàng (`theo_doi_giao_thuan.link`), không dùng trang đơn hàng.
- Máy nhắn người đặt; người nhận là người khác thì chỉ dặn người đặt chuyển link, không nhắn thẳng. Zalo chỉ gửi tới `Van Don.sdt_dat` (số người đặt chép từ đơn gốc); ô `sdt` có khi là số người nhận nên không dùng để tự nhắn. Đơn chỉ có số người nhận thì nhắc Sales xin số người đặt, không gọi xác nhận trước với người nhận.
- "Zalo mà không gửi được thì gửi Whatsapp" (anh Việt 28/12/2026 23:07). Nhắc lại 31/12/2026 07:30: "gửi Zalo không được thì gửi qua WhatsApp. Nhiều khách không dùng Zalo lắm". Zalo từ chối riêng số đó thì gửi WhatsApp ngay; chưa rõ đã gửi chưa thì không gửi thêm. Riêng tin hỏi trước khi giao: cả tài khoản Zalo trục trặc (hết tiền, hết hạn mức, mẫu hỏng) thì thử lại Zalo gần 10 phút, tính từ lượt hỏng đầu tiên, rồi gửi WhatsApp (`hoi_truoc_giao_thuan.het_cho_zalo`). Áp cho cả tin đang giao kèm link theo dõi của đơn web (anh Việt 30/12/2026, mẫu `vgb_dang_giao`, `tin_giao_web.gui`).
- Đơn Sales lên từ khung chat: link giao hàng gửi trong chat trước cho khỏi tốn phí; chat chắc chắn không gửi được (hết hạn nhắn, kênh từ chối, nhóm chat, không còn khung chat) mới gửi Zalo tới số người đặt (anh Việt 30/12/2026 chọn "Thêm Zalo dự phòng", `tin_giao_web.gui_don_chat`). Không gửi cả hai. Tắt tin ở Cài đặt trợ lý thì Zalo cũng không gửi. Đơn Pancake không từ khung chat vẫn không gửi. Nút của tin mở trang theo dõi không có giá.
- Trang khách xác nhận giao (anh Việt 31/12/2026 08:27): bánh chỉ ghi tên và mã, "đâu cần phải để cả mô tả làm gì cho nó dài"; ngày giao, giờ giao "phải làm thành chip, nhìn cho nó rõ". Giờ khách thấy chỉ lấy từ khung giờ của đơn (`theo_doi_giao_thuan.lich`); đơn không có khung ghi "Trong ngày". Sales đổi giờ ở đơn, máy tự hỏi lại khách.
- Khách bấm nhận đúng giờ thì đơn hiện chip "Khách đồng ý giao", không ghi kênh, ngay trên danh sách món, Sales và nhân viên giao hàng đều thấy để khỏi gọi (anh Việt 28/12/2026 23:12, 23:58).
- Câu trả lời gắn với đúng ngày, khung giờ, địa chỉ (`hoi_truoc_giao_thuan.dau`); đơn đổi thì hỏi lại. Yêu cầu đổi giữ tới khi Sales bấm Đã sắp xếp. Chỉ nhắc, không chặn phân công hay giao hàng.
- Giờ hỏi (anh Việt 30/12/2026, v1244): "đơn hàng đang được giao thì phải gửi trong ngày giao thôi", không hỏi từ hôm trước vì khách có khi tới ngày đó mới biết mình bận. 14:33 cùng ngày: "nhắn trước cái khung giờ đấy khoảng 1 tiếng", "Rải ra chứ không phải nhắn hết lúc 8 giờ sáng". Máy hỏi trước khung 90 phút, vì đúng một tiếng thì đơn đã phân công tới lượt tin đang giao và không được hỏi. Khung 8h hỏi 6h45, khung 7h nhân viên gọi, không có khung thì hỏi 8h. Số nằm ở đầu `hoi_truoc_giao_thuan`.
- Đơn đã tới lượt tin đang giao thì máy thôi hỏi, khách không nhận hai tin một lúc. Hỏi thẳng phép `tin_tu_dong_thuan.tin_giao_can_gui`, không tự tính lại mốc giờ.
- Trạng thái cho mọi màn tính ở một nơi `hoi_truoc_giao_thuan.kem_xn`. Ca chốt `thu_hoi_truoc_giao_1142` (khung và bench).

## Đợt dự chi công nợ có kết quả rà cho người duyệt (anh Việt 28/12/2026, v1155)
- Anh hỏi: "Phần dự chi công nợ này thì máy có đề xuất được gì cho giám đốc để duyệt không?". Thẻ kết quả rà nằm ngay trên màn đợt đang chờ Kế toán soát hoặc giám đốc duyệt (`ra_du_chi.dot`), cùng luật với màn Rà hồ sơ chờ duyệt. Chỉ nhắc, không chặn, không tự duyệt.
- Trả nốt nửa còn lại của khoản đã cọc là đúng, chỉ nhắc nối phiếu. Trả trước cộng đợt này vượt số còn nợ mới là Cần xem.
- Tài khoản ngân hàng chưa chốt số dư đầu thì màn cộng các tài khoản đọc được và ghi tên tài khoản còn thiếu, không hiện 0 đ.

## Huỷ đơn từ Chat tư vấn khách (anh Việt 28/12/2026, v1156)
- Nguyên văn: "hiện đang chưa có luồng để hủy đơn, chưa có nút huỷ đơn luôn. Tính luồng này sao cho máy can thiệp được nhiều nhất".
- Một bảng Huỷ đơn (`hdyMo`, tệp 63) cho Chat và màn Đơn hàng, một đường ghi (`huy_don.huy` gọi `don_erp.doi_trang_thai`). Mã QR, đơn chat, Vận đơn, bảng Đơn đã huỷ đổi trong cùng giao dịch huỷ (`huy_don.sau_huy`), không chờ nhịp đồng bộ.
- Máy đọc tin khách để gợi ý, chọn sẵn lý do, điền sẵn tài khoản hoàn; không tự huỷ đơn, không tự gửi tin khi Sales chưa bấm.
- Huỷ không ghi sổ. Tiền trả lại vẫn qua hồ sơ hoàn, quản lý xác nhận, Kế toán chuyển. Tin gửi khách không hứa số hoàn.
- `Vagabond Don Huy.da_nhan` chỉ là số trên sao kê vì phiếu thu lấy theo nó; phần trả thẻ, tiền mặt ở `tra_khac`. Hai phần hoàn hai đường, theo dõi riêng (`don_huy.tinh_hoan`): còn phần nào chưa hoàn thì đơn chưa rời danh sách. Ca chốt `thu_huy_don_1149` (khung và bench).

## Ô Cần phân công gồm cả đơn chưa trả tiền (anh Việt chuyển lời Sales 28/12/2026 16:36, v1159)
- Nguyên văn: "mục cần phân công e xin bao gồm các đơn chờ trả tiền luôn ạ để không bị miss đơn, cần phân công sẽ bao gồm tất cả đơn trong ngày luôn".
- Trả tiền và phân công là hai việc riêng: đơn thiếu cả hai thì đếm và lọc ở cả hai ô; đã phân công mà tiền chưa về thì vẫn ở Chờ trả tiền. Một nguồn: `so_don_thuan.cac_o`, màn chỉ đọc `r.o`.
- Đơn chưa phân công, còn 60 phút tới giờ thì máy báo điện thoại Sales trong ca, mỗi đơn một lần (`nhac_phan_cong`). Không vào nhóm Zalo, không tự phân công. Ca chốt `thu_can_phan_cong_1159` (khung và bench).

## Gợi ý người giao, nhắc gửi lại mã QR (anh Việt 28/12/2026 16:59, v1162)
- Nguyên văn: "Gợi ý sẵn người giao hoặc hãng xe cho từng đơn, mình chỉ bấm xác nhận", "Gần giờ giao mà khách chưa trả thì nhắc Sales gửi lại mã QR", "Ok. Làm luôn các ý này".
- Gợi ý tính một nơi `goi_y_giao.py`, tối đa hai tên kèm lý do, đứng đầu bảng phân công. Không tự phân công: thử lại trên đơn cũ thì gợi ý đầu chỉ trùng người Sales chọn khoảng 4 trên 10 đơn.
- Nhắc trả tiền dùng chung cách báo với nhắc phân công (`nhac_phan_cong.VIEC`), dấu riêng `nhac_tra`. Nhắc Sales, không tự nhắn khách.
- Anh Việt chọn 28/12/2026 17:30 "Cho ghi khi đang giao": đơn đang giao vẫn ghi tay "đã trả" và lấy mã QR được. Nội dung đơn vẫn khoá; đã giao, đã huỷ, đã ghi sổ hoá đơn thì khoá cả hai. Một nguồn: `don_erp_thuan.ly_do_khoa_tra`.

## Tên, giá của hàng khác không chạy sang món đang mua (Thu mua báo, anh Việt giao "Sửa triệt để" 28/12/2026, v1164)
- Tên hàng nhà cung cấp là món nào: ánh xạ hoá đơn điện tử và hoá đơn mua đã ghi sổ, bên nào mới hơn thì theo (`ten_hang_ncc.mon_theo_chung_tu`). Hệ thống vẫn không tự sửa ánh xạ.
- Tên ghi hạng khác hạng của món (F50 và MOK4, số 8 và số 13, khác phần trăm) thì máy không tự điền tên, không lấy giá, không ghi vào Bảng giá nhập (`ten_hang_ncc.khac_hang`). Chỉ nhắc, người mua vẫn chọn được.
- Đơn mua đã xác nhận mà chưa có phiếu nhập, hoá đơn, phiếu trả trước thì Thu mua sửa được giá, tên hàng (`sua_don_mua`). Ca chốt `thu_sai_hang_1164` (khung và bench).

## Nút Bỏ lọc ở mọi màn (anh Việt 28/12/2026)
- Nguyên văn: "một nút dấu X tắt tất cả toàn bộ các bộ lọc đang có, em làm cho mọi màn, mọi ô tìm kiếm luôn".
- Nút ghi chữ "Bỏ lọc", dấu X nằm kế bên phải chữ (anh Việt 28/12/2026 18:57).
- Đang lọc thì đầu hàng chip có nút Bỏ lọc, bấm một lần tắt hết bộ lọc và chữ trong ô tìm. Ô tìm nào có chữ thì có dấu X ở cuối ô để chỉ xoá chữ.
- Bộ lọc bắt buộc phải chọn một (điểm bán, bảng giá) và khoảng ngày chọn sẵn đang xem (30 ngày, 60 ngày) thì giữ nguyên. Khoảng ngày tự điền thì về Tất cả, hàng ngày không có Tất cả thì về khoảng mặc định của màn.
- Ca chốt `thu_bo_loc_1163`.

## Bộ lọc kiểu Pancake cho mọi màn (anh Việt chọn "Cả hai đợt" 28/12/2026 21:25)
- Nguyên văn 21:28: "Tưởng phải dùng được bộ lọc cho mọi màn". Lưu bộ lọc, dấu X từng chip nằm ở khuôn chung `locGon` nên mọi màn đều có.
- Bộ lọc đã lưu: của riêng từng người, hoặc dùng chung do quản lý lưu. Chỉ nhớ cách lọc, không mở thêm quyền xem.
- Chọn nhiều, loại trừ phải có ở MỌI màn, mọi bộ lọc từ ba lựa chọn (anh Việt 28/12/2026 21:28: "Tưởng phải dùng được bộ lọc cho mọi màn"). Màn khai `nhieu: 1` (dsCongCu) hoặc `tap` (locGon), so bằng `locKhop`; máy chủ dùng `bo_loc_thuan`. Bộ lọc nào không cho thì ghi lý do trong ca `thu_loc_nhieu_1168.py`, ca này quét mọi màn.
- Chat tư vấn khách vẫn mặc định tin mới nhất trên cùng (chốt 24/12); Đợi lâu nhất là lựa chọn thêm.
- Khách cũ là khách đã mua TRƯỚC ngày lên đơn, theo số điện thoại; không có số thì ghi Chưa rõ.
- Ca chốt `thu_loc_nhieu_1168` (khung và bench).

## Yêu cầu điều chuyển kho (anh Việt 28/12/2026, v1176)
- Nguyên văn: "sửa phần này thật triệt để và máy có thể tham gia vào ở khâu nào". Kho xuất ghi sổ một lần lúc chuyển, không làm kho đi đường. Bên nhận chỉ đếm; chỉ Kho D1 và Kho NVHTN phải bấm nhận.
- Còn thiếu bao nhiêu tính ở một nơi: `phieu_xin.dong_con`, theo đơn vị kho. Không nơi nào khác tự lấy số xin trừ số đã giao.
- Kho quên chọn phiếu thì máy tự nối phiếu đang chờ trong 14 ngày. Chỉ nhắc, không chặn người đang giao.
- Chuyển sang xin kho khác thì bớt ở phiếu gốc và lập phiếu mới trong một giao dịch, không nhu cầu nào nằm ở hai phiếu.
- Món máy tính cho bếp nằm sẵn ở màn Lập phiếu điều chuyển (v1186). Em đề nghị "đưa sẵn món máy tính vào ngay màn Kho đang lập phiếu, Kho chỉ sửa số rồi bấm", anh Việt 29/12/2026: "Đồng ý". Lý do: ba ngày đầu Kho không mở phiếu máy nào mà tự lập phiếu chuyển. Số điền từ Kho tổng tròn chai, tròn bao; số điền sẵn tính ở một nơi `xuat_kho.dong_soan`. Ghi sổ vẫn do Kho bấm. Phần giao dở của phiếu máy hôm trước thôi chờ, phiếu mới tính lại từ tồn thật; phiếu người lập không đụng. Ca chốt `thu_mon_may_tinh_1184` (khung và bench).
- Mốc kiểm kê (`moc_dem.py`): chứng từ vào sổ sau lần đếm mà hàng đã đi hoặc đã về trước lần đếm thì không đổi tồn thêm. Xét riêng từng kho.
- **Đơn hàng tặng: máy kiểm chứng cứ, người vẫn duyệt.** Anh Việt chọn "Sửa trọn cụm" 29/12/2026 (v1183). Đơn tặng ghi đủ
  giá bảng giá, không giảm, trả lại điểm và mã đã dùng. Màn duyệt chia Đủ chứng cứ (mọi mục đạt) và Cần xem; mục chưa đọc
  được không bao giờ là đạt. Các mức 2 đơn người nhận, 15 đơn người xin trong 90 ngày, 2.000.000 đ một đơn là mức tạm để chia
  mục, không chặn. Máy KHÔNG tự duyệt. Chứng cứ xấu đi sau khi duyệt thì đơn về Chờ duyệt. Một nguồn: `chung_cu_tang.py`.

## Lô chi MB: tải nhầm tệp thì máy phải cảnh báo; lô chi từ hai tài khoản (anh Việt 29/12/2026, v1180)
- Nguyên văn: "Nếu kế toán tải nhầm máy phải cảnh báo". Kiểm TỪNG tệp của lượt tải theo mã hồ sơ, nói đúng tệp nào nhầm, của lô nào. Có bảng đúng trong lượt thì giữ bảng đúng, không để bảng đọc sau đè bảng đọc trước. Lô chuyển nhiều đợt: bảng và zip UNC tải lần lượt đều giữ đủ, mỗi số tham chiếu MB một bảng (kế toán báo 29/12).
- Lô đã chuyển hai đợt từ hai tài khoản thì giữ nguyên lô (anh chọn "Sửa máy, giữ nguyên lô" 29/12). Đổi tài khoản chi của hồ sơ trong lô chỉ khi sao kê cho thấy tiền ra đúng từ tài khoản đó.

## Lô chi MB: máy tự xếp tệp, zip UNC là đủ (anh Việt 29/12/2026, v1181)
- Anh chọn "Làm trọn, chia hai đợt". Đợt 1: thả tệp một chỗ, máy xếp về đúng lô; zip UNC là đủ; nhắc khi thiếu UNC. Đợt 2: máy điền tài khoản chi theo sao kê, tách lô theo tài khoản. Kế toán vẫn bấm Ghi nhận.
- Xếp tệp theo số tham chiếu MB trên sao kê, không theo mã hồ sơ: UNC cũ của lô đã huỷ không được vào lô mới. Số chưa lên sao kê thì không đoán.
- Tổng tiền chỉ để kiểm: một dòng sao kê chỉ được tách khi các lệnh cùng số tham chiếu cộng đúng số tiền của nó.

## Lô chi MB: tài khoản chi theo sao kê, tách lô theo tài khoản (anh Việt 29/12/2026, v1181)
- Đợt 2 của "Làm trọn, chia hai đợt". Tiền đã ra thì sao kê là căn cứ của tài khoản chi: máy điền theo sao kê, nhưng kế toán phải thấy rõ hồ sơ nào, từ tài khoản nào và bấm Ghi nhận thì mới đổi và ghi sổ.
- Một lô chỉ chi từ một tài khoản: chọn lẫn thì máy tách ngay lúc lập, không để dòng lệch bị chặn rồi bắt kế toán bỏ ra lập lại.

## Báo tiền chuyển khoản cho quầy (anh Việt 29/12/2026, v1197)
- Nguyên văn: "cả sale và cả quầy chứ nhỉ. Còn tiền mà về shinhan như kiểu tiền cà thẻ thì đâu cần báo đúng không, chỉ là báo những cái có giao dịch do các bạn làm thôi, số dư các bạn cũng không được xem".
- Chỉ báo tiền vào có mã bill quầy hoặc vào tài khoản riêng của một điểm bán. Tiền thẻ kết toán, khách sỉ trả nợ, tiền vào thẳng tài khoản công ty không báo. Không bao giờ ghi số dư.
- Mỗi giao dịch báo một lần. Sao kê đã kéo về trước webhook thì webhook tới vẫn báo, nếu giao dịch chưa quá 30 phút; nạp bù sao kê cũ không báo.
- Báo người khai ở Cài đặt điểm bán đang trong ca, một nơi `bao_tien_quay.py`. Chỉ báo, không chốt bill, không ghi sổ. Ca chốt `thu_bao_tien_quay_1190` (khung và bench).

## Một lần chuyển ghi hai mã bill thì máy không tự chốt (29/12/2026, v1197)
- Nối tiếp luật v678 "hệ thống sẽ tự chốt luôn": chỉ tự chốt khi biết chắc tiền của bill nào. Khách ghi hai mã (hai bill, hay một bill và một đơn đặt trước) trong một lần chuyển thì để thu ngân đối chiếu rồi chốt, không tự chia tiền.
- Anh Việt 29/12/2026: màn QR gặp nhiều mã thì "yêu cầu đối soát thủ công". Mọi chỗ báo đã nhận đủ (hai màn QR, danh sách hoá đơn, Đối soát chuyển khoản, Chốt ca, khối tiền thừa) chỉ tính lần chuyển ghi một mã, đọc qua `chiem_sao_ke.phan_ro`.
- Bill quầy mang mã bill cả ở ô số đơn, nên đường dò theo số đơn cũng phải bỏ khoản ghi hai mã (`chiem_sao_ke.tien_so_don`). Thu ngân gắn tay số ngân hàng vào bill là đã đối soát, thôi nhắc.
- v1229: máy tự chuyển bill quầy ngày cũ cũng theo luật này (`chiem_sao_ke.co_dong_chua_ro`): bill dính khoản ghi hai mã thì đứng yên, tin tối nói rõ; gắn tay số ngân hàng rồi thì máy làm tiếp.
- Không chặn thu ngân chốt tay, không đổi bước ghi sổ. Ca chốt `thu_hai_ma_bill_1190` (bench) và ca v1197 trong `thu_shinhan_o2o_678`, `thu_bao_tien_quay_1190`.

## Màn Đơn hàng: đơn mới không sót, không dễ nhầm (anh Việt giao 29/12/2026, v1186)
- Nguyên văn: "sửa triệt để làm sao cho giao diện của phần này thật tối ưu, không dễ nhầm lẫn". Sales xin: sắp xếp đơn mới đặt lên trước hoặc theo ngày giao, giờ khách đặt và nhãn Mới trên từng đơn, dán nhiều mã một lần.
- Nút tên là "Khách mới đặt", không gọi "Mới đặt trước": dễ hiểu nhầm là đơn đặt trước hay đơn giao trong ngày (anh Việt hỏi lại 29/12/2026).
- Tab "Phát sinh trong ngày" (anh Việt 29/12/2026): "những đơn nào mà ngày đặt và ngày nhận giống nhau... kiểu những đơn gấp". Một nguồn `so_don_thuan.trong_ngay`.
- Nhãn trên đơn chưa Sales nào mở tên là "Chưa xem", không gọi "Mới": Mới bên Pancake là trạng thái khác, ở app là đơn Tạm (anh Việt hỏi 29/12/2026). Không ghi câu bảo Sales đi kiểm bánh.
- Khách mới đặt phải gồm mọi ngày nhận: phần lớn đơn vừa đặt là giao ngày khác, lọc Hôm nay thì vẫn sót.
- Cảnh báo giao hàng chỉ cho đơn CÓ KHẢ NĂNG QUÊN GIAO (anh Việt 29/12/2026: "không giao thì mới cảnh báo chứ vì có khả năng là quên giao"): sắp hết khung giờ mà chưa ai nhận giao. Đơn chỉ chưa bấm Đã giao thì để ở bộ lọc, không báo đỏ. Một nguồn `chong_nham.quen_giao`.
- Cách làm và các lựa chọn: [don-hang-don-moi-29-12-2026.md](don-hang-don-moi-29-12-2026.md).

## Báo tiền chuyển khoản không qua Lark (anh Việt 29/12/2026, v1184)
- Nguyên văn: "Hiện tại không sử dụng lark để báo tiền chuyển khoản sepay nữa". Phần Sales anh chọn "Làm đi": khách trả đủ tiền đơn đặt trước thì điện thoại Sales trong ca báo, bấm mở đúng đơn.
- Móc một nơi `cua_don.xong_tien`, báo ở `bao_du_tien.py`, mỗi đơn mỗi mức tiền một lần. Ngoài 7h tới 22h chỉ báo người còn trong ca. Không vào nhóm Zalo, không ghi tên khách. Ca chốt `thu_bao_du_tien_1184` (khung và bench).

## Đặt in: file, báo giá, duyệt giá trong app (anh Việt 29/12/2026, v1200)
- Trình tự anh tả: designer thiết kế, anh duyệt file, designer gửi nhà in, nhà in báo giá. Giá cao thì Thu mua có nút duyệt để đổi nhà in. Yêu cầu của anh: "Em làm sao cho luồng này gọn nhất nhé."
- Làm nối tiếp trên brief Bao bì, In ấn, không có màn riêng. Bước in là ô riêng `in_tt`, trạng thái brief giữ Đã duyệt. Mô đun `dat_in.py`.
- Gửi nhà in bằng link dán vào Zalo (anh Việt 29/12/2026: "share ra một cái link rồi gửi vào Zalo... có brief, có chất liệu, có quy cách để cho họ báo giá"). Trang `trang_nha_in.py` không cần đăng nhập nên chỉ có các ô ở `cong_khai`; không bao giờ hiện giá cũ, báo giá nhà khác, đơn khách. Đối chiếu công nợ vẫn bắt buộc đăng nhập.
- Duyệt giá: Thu mua hoặc giám đốc. Phần này không ghi sổ, không chi tiền; đơn mua, hoá đơn, thanh toán đi đường cũ.
- Soát giá (anh Việt 31/12/2026, v1304): hệ thống nêu "những điểm bất thường" để Thu mua "đi thương lượng lại giá", vì Thu mua không nhớ được lịch sử mua hàng. Mô đun `soat_gia_in.py`, chỉ nhắc, không chặn duyệt. Mốc thương lượng là giá có thật với số lượng không nhiều hơn lần này quá 20%.
- Đổi file, kích thước giữa chừng (v1304): không tạo lại brief. Link nhà in giữ nguyên mã; giá gửi từ trang mở trước khi đổi thì máy chủ từ chối.
- Duyệt giá xong lên đơn mua ngay (anh Việt 31/12/2026: "chắc làm luôn màn lên đơn mua nếu được duyệt giá ở màn duyệt hả? Làm sao cho thao tác nhanh nhất nhỉ", v1304): bản soạn dựng từ báo giá đã duyệt (`dat_in.soan_don`), mở trên màn Soạn đơn từ báo giá có sẵn. Thu mua vẫn là người xác nhận, hệ thống không tự xác nhận đơn.
- Hàng in để TẶNG thì ghi thẳng chi phí, không nhập kho (anh Việt 31/12/2026: "nhập chi phí"), tài khoản 6418 (kế toán trưởng 31/12/2026). Mô đun `in_tang.py`: một mã mua chung không quản kho, đơn xác nhận xong là không còn gì phải nhận, Kế toán vẫn là người ghi sổ hoá đơn. Bánh tặng giữ 64181. Chia hai loại (anh Việt chọn 31/12/2026 12:34): tờ rơi, decal, thiệp đi kèm hộp bánh thì như trên và KHÔNG xuất hoá đơn lúc tặng; lịch, túi, ly tặng riêng thì XUẤT hoá đơn như bánh tặng, nhập kho và ghi 64181 (kế toán trưởng 31/12/2026: "Nếu xuất tặng thì nhập kho 64181 như bánh tặng"), nên brief chọn Tiệm dùng và lúc tặng lập đơn Hàng tặng. Chỉ áp cho hàng để tặng: tem nhãn trên bao bì và hàng in cho đơn khách giữ cách cũ.

## Phiếu trả trước và hồ sơ thanh toán là một màn (anh Việt 29/12/2026, v1187)
- Kế toán báo lần thứ hai việc phiếu trả trước khác các khoản thanh toán khác; anh giao "làm triệt để". Không vẽ lại cho giống: hai loại dùng CHUNG một màn, một bộ nút. Thêm việc gì cho hồ sơ thì phiếu trả trước phải có theo.
- Uỷ nhiệm chi đính được ở mọi bước, kể cả trước khi giám đốc duyệt; đính sớm không làm phiếu ghi sổ.
- Đổi tài khoản nhận sau khi giám đốc đã duyệt thì phải ký lại.
- v1198, anh Việt chọn 29/12/2026: giám đốc duyệt, đủ uỷ nhiệm chi và sao kê thì máy tự ghi sổ phiếu trả trước, rồi báo nhà cung cấp. Cùng điều kiện với hồ sơ (v727): một dòng sao kê mang mã phiếu, đúng số tiền, đúng tài khoản, còn nguyên; người bấm có vai kế toán. Thiếu điều nào thì kế toán bấm. Dòng gộp cả lô vẫn do kế toán ghi nhận ở lô. Không nối được sao kê thì lùi cả bút toán.
- v1211, anh Việt 29/12/2026 "Sửa đi", "Bàn với codex còn lỗi gì không gom lại sửa luôn": tệp trên phiếu chi chỉ mang tên uỷ nhiệm chi khi thật nằm ở nơi ghi nhận uỷ nhiệm chi (`ten_ho_so.la_unc`), không gọi theo chứng từ mẹ. Phiếu trả trước ghi sổ theo ngày tiền ra trên sao kê, cùng luật v858 của hồ sơ. Giám đốc duyệt xong thì phiếu ở lại Việc cần làm của kế toán tới khi ghi sổ. Phiếu đã ghi sổ trước đó giữ nguyên.

## Xuất huỷ: phiếu nào cũng ghi sổ ngay (anh Việt 29/12/2026, v1186)
- Anh chọn "Phiếu nào cũng ghi ngay": lập xong là trừ kho, giống phiếu điều chuyển, không qua quản lý kho. Đây là chính sách tự động đã duyệt cho đường ghi sổ này (H10.5): Nợ 6328, Có tài khoản kho.
- Đổi lại giám đốc nhận bảng hàng huỷ mỗi tuần, nằm trong Bản tin tiền tuần sáng thứ Hai, không thêm tin riêng. Số lấy từ `tai_chinh.dong_huy`, cùng nguồn với tỉ lệ bánh huỷ của tháng.
- Phiếu nháp lập trước đó vẫn ghi qua `ghi_so_xuat_huy`: món đã kiểm kê sau lúc lập thì không trừ lần nữa.

## Zalo của giám đốc: hệ thống đọc và soạn sẵn, giám đốc duyệt mới gửi (anh Việt chọn 29/12/2026, v1192)
- Đọc qua Pancake mỗi phút để máy tính không phải mở. KHÔNG đưa vào Madeleine: hai nơi không được khai cùng một số.
- Không có đường tự gửi. Muốn tự trả lời loại tin nào thì phải hỏi giám đốc trước, kèm loại tin và câu mẫu.
- Chỉ chủ số Zalo đọc được. Nội dung mã hoá, xử lý xong hay tắt đọc thì xoá. Chuông, nhật ký lỗi không mang nội dung tin.
- Tiền, lương, giá, nhân sự: AI chỉ soạn câu ghi nhận hoặc hỏi thêm, không tự hứa, không tự duyệt.

## Tiếng chuông trong app khi khách nhắn (anh Việt yêu cầu 29/12/2026, v1201)

- Anh Việt: "Chắc phải làm thêm cả tiếng chuông báo cho tin nhắn đến của khách hàng". Khách nhắn vào Madeleine thì máy đang mở app kêu, mặc định bật cho người mở được Madeleine, nghe từ cú chạm đầu tiên trong app, mỗi máy tự đổi tiếng hoặc tắt.
- Chỉ tin của khách mới kêu, tin tiệm gửi và tin cũ kênh gửi bù quá 10 phút thì không. Kêu tối đa một lần mỗi 10 giây. Zalo riêng chỉ kêu ở máy của chủ số.
- Thông báo điện thoại (gộp, quá 2 phút chưa trả lời) giữ nguyên. Ca chốt `thu_chuong_tin_1201`, bench `thu_chat_rieng_1144`.

## Duyệt đơn nhân sự trong 24 giờ (anh Việt 29/12/2026, v1199)
- Mọi loại đơn nhân sự (bổ sung công, xác nhận lượt chấm, xin nghỉ, thiết bị mới...) phải báo cho trưởng bộ phận và được duyệt hoặc từ chối trong 24 giờ kể từ lúc lập đơn. Nhắc liên tục tới khi xử lý xong, không để tồn tới cuối tháng. Một nguồn `nhac_duyet_ns.py`.
- Tiêu đề, tên dòng trên màn không bao giờ là mã nội bộ không dấu.
- Ghim app ra màn hình chính không phải là đổi thiết bị. Không tự duyệt thiết bị chỉ vì giống loại máy.
## Địa chỉ trang khách gọn, không còn /banh, /banh# (anh Việt 24/11 và nhắc lại 29/12/2026, v1196)
- Nguyên văn: "Routing mấy này xấu thế nhỉ sao lại banh# mà bỏ luôn mấy cái /banh /banh# hết đi. Routing phải đẹp đẽ gọn gàng".
- Trang đặt bánh ở thẳng thevagabondpatisserie.com, mỗi màn một địa chỉ chữ có nghĩa (/in-store, /dat-truoc, /in-season). Link cũ do `ten_mien.chuyen_ten_mien` chuyển 301; chữ người gõ do `link_gon.py` đổi.
- /banh/<tên bánh>, /banh-si, /banh-co-san-hom-nay giữ nguyên vì là chữ có nghĩa. Ca chốt `thu_link_gon_1196` quét mọi trang khách.

## Tin nhắn Sonneto về Madeleine (anh Việt yêu cầu 29/12/2026, v1212)

- Anh Việt: "Em làm cho sonneto (fb và ig) cũng đổ tin nhắn về madeleine nhé". Sonneto là hai kênh riêng có nhãn riêng, công tắc Nhận, Trả lời riêng, mặc định tắt. Một nguồn `kenh_sonneto.py`.
- Trả lời khách Sonneto luôn đi từ Trang Sonneto, không bao giờ mượn mã của Trang The Vagabond, và ngược lại.
- Trợ lý, câu mẫu tự học, tin tự động, lời nhắc cơ hội đều viết cho The Vagabond nên không chạy ở hai kênh này. Ca chốt `thu_sonneto_chat_1212`, có cả ca bench.

## Thẻ đơn ở màn Đơn hàng: không lặp tên bánh, lời chúc là nhãn riêng (anh Việt 30/12/2026, v1216)
- Nguyên văn: "Sao mặt hàng bị lặp lại? Lời chúc thì em tách chip ra chứ nhìn cho khoa học." Về tên bánh: "cũng cho thành chip hay làm sao nhìn cho dễ".
- Số lượng ghi chữ "2 cái", không ghi "x2" ("Cái x2 x1 khó hiểu"). Đồ kèm mỗi món một dòng ("Đồ kèm cũng chia dòng ra chứ đừng gộp").
- Một thông tin hiện một lần trên thẻ. Tên bánh, cỡ, số lượng lấy từ dòng món; ghi chú chỉ góp phần dòng món không có.
- Tách ghi chú chỉ ở một phép `ghi_chu_don.tach`, KHÔNG MẤT CHỮ: phần không nhận ra nằm nguyên ở nhãn Ghi chú. Chỉ để xem, không ghi lại vào đơn.
- Cách làm và câu hỏi cho người rà: [the-don-gon-30-12-2026.md](the-don-gon-30-12-2026.md).

## Bán hàng tách thành hai ô: Đơn hàng và Sales, Thu ngân POS (anh Việt 29/12/2026, v1218)
- Không còn ô Bán hàng trên trang chủ. Ô mới của Sales hay của quầy xếp vào đúng phân hệ theo người bấm hằng ngày; hai bên cùng dùng thì ô nằm ở cả hai, vẫn một màn.
- Bảng chia: [tach-sales-thu-ngan-30-12-2026.md](tach-sales-thu-ngan-30-12-2026.md). Ca chốt `thu_tach_thu_ngan_1217`.

## Bánh có sẵn từ Kiểm bánh trong Đơn hàng và Madeleine (anh Việt 30/12/2026, v1227)
- Nguyên văn: "ví dụ khách hỏi em ơi hôm nay bánh nào có sẵn thì phải tra cứu bảng này để gợi ý cho sales gửi nhanh bằng nút gửi món". Anh chọn "Tra bánh ngay trong hai màn": Kiểm bánh vẫn là nơi nhập số, đếm bánh; thu ngân giữ như cũ.
- Máy chỉ chọn sẵn, Sales bấm mới gửi. Không nói số còn cho khách. Câu trợ lý nói một bánh đang có luôn chờ Sales duyệt.
- Một phép số còn: `kiem_banh.con_tung_dong`, dùng cho trang đặt bánh, bảng tra và gợi ý. Cách làm: [banh-co-san-30-12-2026.md](banh-co-san-30-12-2026.md).

## Cờ cắm bánh (anh Việt 30/12/2026, v1228)
- Bánh 16, 18, 20 cm dùng cờ dài 19 cm, bánh 12 cm dùng cờ dài 12 cm. Sales vẫn chọn được cỡ khác. Một nguồn: `coTheoBanh` trong `63-don-dat-truoc.js`.
- Lá cờ in ra là một dải cong liền, một màu, hai đầu khoét đuôi én, không bóng, không nét gấp. Nhân viên cắt rồi tự bẻ.

## Sao kê chưa có chứng từ: máy ghi một lượt, xem lại rồi mới cho chạy hằng ngày (anh Việt 30/12/2026, v1230)
- Nguyên văn: "Lên kế hoạch cho máy chạy hết mấy cái này đi". Anh chọn "Một lượt này, rồi xem lại": KHÔNG có lịch tự ghi sổ hằng ngày cho tới khi anh xem kết quả và chọn lại.
- Một lượt là người có quyền ghi sổ bấm nút Duyệt sẵn có trên màn. Máy chỉ soạn khi khớp chắc; không chắc thì nói lý do, để người xem. Một nguồn `may_soan_sao_ke.py`.
- Lô chi và hồ sơ APP đi đúng cửa cũ: phải có giám đốc duyệt và uỷ nhiệm chi. Khách trả theo số hoá đơn chỉ lập phiếu thu nháp.
- Thẻ Visa MB ngoài Meta theo tài khoản các lần trước, kể cả lần quẹt thẻ tín dụng. Đơn vị mới: phần mềm 6417, còn lại 3311 chờ hoá đơn; lãi tiền gửi 515.
- Tin 08:00 không bắt làm khoản chưa tới lúc: Meta trong tháng, đơn đặt trước trong 14 ngày.

## Tiền ra chưa có chứng từ: máy nhận hết phần nhận được (anh Việt 01/01/2027, v1348)
- Nguyên văn: "rà kỹ xem có tự làm được hay không vậy. Xử lý hết đi". Máy soạn, kế toán bấm Duyệt mới ghi sổ. Việc cho máy tự ghi sổ hằng ngày: anh quyết 02/01/2027, xem mục "Máy tự ghi sổ mỗi sáng khoản giám đốc đã duyệt chi".
- Phí ngân hàng và phí thẻ Visa MB ghi Nợ 331 chính ngân hàng, vì ngân hàng xuất hoá đơn riêng và hoá đơn đó đã vào 6427. Thay phần phí của cách ghi 19/11/2026 (Nợ 6427), cách cũ tính chi phí hai lần. Một nguồn `may_soan_sao_ke.ncc_phi`.
- Bút toán Meta của tháng đã hết do lịch 07:20 soạn NHÁP. Kế toán đã sửa hay đã bỏ nháp thì máy để yên.

## Máy tự ghi sổ mỗi sáng khoản giám đốc đã duyệt chi (anh Việt chọn 02/01/2027, v1398)
- Thẻ hỏi "Cho Financier Kiểm Kế tự ghi sổ hằng ngày khoản nào?", anh chọn "Chỉ khoản anh đã duyệt chi". Đây là chính sách tự động đã duyệt cho đường ghi sổ này (cổng kế toán H10.5).
- Gồm hồ sơ thanh toán, phiếu trả trước nhà cung cấp, và phần của từng hồ sơ trên dòng MB trừ gộp cả lô chi. Thay luật 10/12/2026 "dòng gộp cả lô kế toán bấm" cho lượt buổi sáng; lúc giám đốc duyệt vẫn không tự ghi dòng gộp.
- Phí ngân hàng, thẻ Visa, hoá đơn mua, tiền khách trả: Kế toán vẫn bấm Duyệt. Thêm loại khác phải hỏi anh.
- Không có bút toán mới: đi đúng thân hai nút kế toán đang bấm. Chặt hơn người: phải có chữ ký giám đốc trên chính hồ sơ, tiền ra từ 01/01/2027, hồ sơ chưa từng bị huỷ bút toán, tài khoản chi đúng như khai. Một nguồn `may_ghi_khoan_duyet.py`, lịch 07:50.

## Vận hành là chức danh, không phải bộ phận (anh Việt 30/12/2026, v1231)
- *"cái bộ phận Vận hành thực ra không có nhé nó là chức danh"*. Người quản lý cửa hàng thuộc bộ phận Quản lý cửa hàng; người đứng quầy vẫn thuộc bộ phận mình đứng ca.
- Đặt tên bộ phận mới trên site thì thêm tên đó vào `chuong.BO_PHAN_TIN` và `zalo_rieng.BO_PHAN_NHAN` trước, không thì người của bộ phận không thấy tin nào.

## Máy tự ghi chuyển nguyên liệu cho quầy D1 (anh Việt chọn 30/12/2026, v1230)
- Anh Việt chọn "Máy tự ghi cho quầy D1" trên thẻ hỏi "Cho máy tự ghi chuyển nguyên liệu cho quầy D1 như đang làm cho bếp?". Đây là chính sách tự động đã duyệt cho đường ghi sổ này (cổng kế toán H10.5).
- Lượt 23:35, sau khi các bếp lấy xong: phần nguyên liệu theo công thức mà hoá đơn từ ngày bật còn chờ trừ thì chuyển về kho quầy, thứ tự Kho tổng (nguyên chai, nguyên hộp), Lab, bếp. Món nào có thì chuyển món đó. Một nguồn `tu_chuyen_nvl.chuyen_ve_quay`.
- Quầy đã kiểm kê sau lúc bán: không chuyển, không trừ, số đếm đã gồm. Kho xuất đã kiểm kê sau lúc bán: phiếu ghi trước lần đếm để số đếm giữ nguyên.
- Chỉ kho quầy District 1 (`tu_chuyen_nvl.DIEM_DUOC_CHUYEN`). Thêm điểm bán khác phải hỏi anh Việt.
- Chỉ bill từ ngày ở ô "Trừ nguyên liệu theo công thức từ ngày": bill trước ngày đó không có phần nguyên liệu nên không sinh phiếu. Dừng riêng phần quầy: tích ô "Dừng tự chuyển nguyên liệu về quầy", bếp vẫn chạy. Xoá ngày máy ghi sản xuất là dừng cả hai.
- Kho xuất đếm KHỚP sổ sau lúc bán: hàng đã dùng không phải lấy từ sổ kho đó, máy không chuyển từ kho đó mà tìm kho khác, hết kho thì chờ và nêu lý do.
- Hai luật kiểm kê trên áp như nhau cho phần chuyển cho bếp: một phép `tu_chuyen_nvl.chia_theo_dem`, đọc lần đếm qua `_dem_kho_xuat`.
- Hoá đơn không bao giờ bị chặn. Bánh thành phẩm không đi đường này.

## Không chắc bánh làm trước hay sau lúc đếm kho: máy tự suy (anh Việt chọn 29/12/2026, PR 1167)
- Anh Việt chọn "Cho lên, máy tự suy": máy so số đếm hụt với định mức để suy phần bánh làm trước lần đếm. Chỗ nào nhiều cách giải thích gần ngang nhau thì chờ, không đoán. Một nguồn `may_ghi_sx.truoc_dem`.

## Phiếu hoàn tiền: hệ thống tự nối chat và soát, thiếu thì nhắc (anh Việt 30/12/2026, v1239)
- Nguyên văn: "Máy can thiệp luôn để soát được không? Bắt nối bằng chứng với chat trong Madeleine chưa?" Anh chọn "Máy tự nối, thiếu thì nhắc".
- Không chặn Sales gửi, không chặn Kế toán chi, không tự chi. Chỉ hai mức Nên chi, Cần xem.
- Tiền khách đã trả của phiếu hoàn chỉ tính ở một hàm `hoan_tien.nguon_tien` (sao kê, OnePay, quẹt thẻ, tiền mặt).
- Chat Zalo riêng của nhân viên không được đọc, không chép vào phiếu. Ca chốt `thu_soat_hoan_tien_1239` (khung và bench).

## Thẻ xem trước khi dán link: "Dare to Know" chỉ cho link nội bộ (anh Việt 30/12/2026, v1251)
- Link gửi người ngoài (Cổng nhà cung cấp, báo giá in, Phòng Nhân sự, theo dõi giao hàng, đơn hàng của khách) có ảnh, tiêu đề, mô tả riêng đúng việc của link đó, cùng bộ hình với banner email.
- Chữ trên hình anh Việt chọn 30/12: "Cổng hợp tác nhà cung cấp", "Bức tranh nhân sự", "Quản lý đơn đặt hàng". Tên màn và tên trang bên trong giữ nguyên.
- Câu chữ trên thẻ là chung, không ghi tên công ty, tên khách, số tiền: ứng dụng nhắn tin lưu lại thẻ.
- 31/12/2026 (v1288), nguyên văn: "A nhé... em làm hết hình cho các link khác khi gửi phiếu nhập kho, phiếu kiểm kê,... còn các thể loại routing gì nữa em bàn với codex phân loại, vẽ thumbnail cho chúng nó hết nhé, gửi đi cho đẹp". Link app nội bộ thôi dùng nền xanh robin: hai màu xanh sáng #4fdbf2 và chàm #273995, khối chữ đậm kèm một chữ nghiêng, mỗi loại việc một hình ở `hinh_link_app.HINH`. Thêm màn mới thì xếp vào một hình có sẵn, chưa xếp là ca kiểm đỏ.
- 31/12/2026 11:51, nguyên văn: "đừng cắt tròn hết graphic như vậy mà dùng nguyên graphic của bên GM trong design system". Hình có hoạ tiết vũ trụ thì để nguyên hoạ tiết, không cắt vào khung, không đè lên chữ, chỉ lấy hoạ tiết có trong design system. Áp cho cả link app và link gửi khách.
- Đặt bàn, Club, Bánh sỉ, Bảng giá sỉ, Ứng tuyển, Trả thẻ, Xuất hoá đơn, Chính sách, biên nhận đặt bánh cũng có thẻ riêng (`xem_truoc_link.DUONG_KHACH`).
- Một nguồn `xem_truoc_link.LOAI`. Ca chốt `thu_xem_truoc_link_1226`: thêm mẫu trang gửi ngoài mà quên thẻ là đỏ.
- 01/01/2027 (v1338), nguyên văn: "Vẫn có những link mà cái thumbnail nó còn bị cũ nè em. Rà soát đổi lại hết đi. Hoặc là mấy cái link nào mà nhỏ nhặt quá thì dùng cái thumbnail dare to know mới." Zalo lưu thẻ theo địa chỉ link, nên bỏ một hình thì phải thay luôn ruột tệp ở địa chỉ hình cũ, không chỉ đổi thẻ trên trang.

## Số bánh lấy từ giấy bếp chụp, bếp thôi gõ (anh Việt 30/12/2026, v1257)
- Bếp không gõ số ở Kiểm bánh nữa. Máy đọc ảnh: Sổ lệnh sản xuất cho ô Bếp làm (anh chọn "Bếp chụp thêm Sổ lệnh"), ô Ra được của phiếu cân mẻ cho phần cộng vào BTP sẵn.
- Không điền Bếp làm từ số yêu cầu sản xuất hay số bán: web nhận đơn và phần ghi sản xuất ban đêm đọc ô đó.
- Ảnh lấy thẳng từ hai nhóm Zalo bếp (anh chọn 30/12/2026: "Bếp gửi như đang gửi", "chỉ hai nhóm này. Sales xem số rồi bấm Ghi"). Vì vậy Sales ghi được BTP sẵn, nhưng chỉ cho phiếu hệ thống lấy từ nhóm; phiếu chụp tay vẫn do Bếp ghi. Nút chụp giữ để dự phòng. Chỉ lấy ảnh, chỉ lưu tờ là giấy bếp, 14 ngày; phần đọc nhóm ở `giay_bep_zalo.py`.
- Máy chỉ đề nghị, người bấm Ghi. Một phiếu cân mẻ chỉ cộng một lần. Một nguồn `giay_bep_so_banh.py`; ca chốt `thu_giay_bep_so_banh_1249` (khung và bench).

## Khách sỉ trả công nợ thì đơn sỉ là đơn công nợ (anh Việt 30/12/2026, v1253)
- Nguyên văn: khách "thuộc hệ công nợ" thì đơn không để "chờ chuyển khoản"; "sản phẩm cũng phải liệt kê ra"; màn đơn sỉ "làm gọn lại cho nó đồng bộ với lại màn đơn hàng hiện có".
- Bật Trả cuối kỳ thì mọi đơn đang chờ của khách đổi theo, không chỉ đơn sau. Một hàm `banh_si.sang_cong_no`. Đơn đã có phiếu thu, kể cả nháp, giữ Trả trước để tiền cấn đúng hoá đơn của đơn.
- Đổi cách trả không ghi sổ. Bút toán chỉ có khi người bán bấm Giao hàng và xuất hoá đơn, như trước.
- Thẻ đơn sỉ liệt kê đủ món, không gộp "và N bánh nữa". Chi tiết đơn sỉ vẽ ở một chỗ `bsiThanCt`, màn nào mở đơn sỉ cũng gọi hàm này.
- 17:37 cùng ngày anh chọn "Gom vào Đơn hàng": Sales, quản lý, kế toán làm đơn sỉ ở một màn Đơn hàng, ô Đơn sỉ web mở màn này lọc sẵn nguồn Sỉ. Bếp, Kho không có màn Đơn hàng thì vẫn xem màn sỉ riêng.

## Đơn event gom vào màn Đơn hàng (anh Việt 30/12/2026, v1254)
- Nguyên văn 17:37: "Còn đơn tiệc, event,... gom luôn được không?". Đơn event đã lên hiện ở màn Đơn hàng với chip Event; báo giá, hợp đồng chưa thành đơn và việc của các bộ phận vẫn ở màn Đơn event.
- Đơn event là nguồn của ngày, giờ, nơi giao, món. Vận đơn (`event_van_don.py`, ô `don_event`, mỗi đơn một tờ) chỉ chép theo, không thu hộ, không ghi sổ.

## Đơn sỉ xuất hoá đơn cả khi kho thiếu tồn (anh Việt chọn 30/12/2026 18:14, v1255)
- Câu hỏi "Cho đơn sỉ xuất hoá đơn luôn cả khi kho thiếu tồn, như bán lẻ?", anh chọn "Cho, làm như bán lẻ": bấm giao là ra hoá đơn, kho trừ phần đang có, phần thiếu trừ bù khi có hàng. Đây là chính sách tự động cho đường ghi sổ này (H10.5).
- Kho đủ hàng: vẫn phiếu giao rồi hoá đơn như cũ. Kho thiếu hay lô không đủ: hoá đơn lập thẳng từ phiếu đặt, đi chung đường bán lẻ (`hach_toan_kho`, `tru_kho_bu`), Nợ 632 bằng giá vốn sổ kho. Không có đường trừ kho riêng cho đơn sỉ.
- Kho người bán chọn ghi ở ô `vgb_kho_xuat` của hoá đơn. Mọi nơi hỏi "hoá đơn này trừ kho nào" gọi `hach_toan_kho._kho_diem_ban`.
- Chưa bật Bán trừ kho từ ngày thì giữ chặn thiếu tồn như cũ, vì hoá đơn đó sẽ không có dấu giá vốn.

## Đơn sỉ: mỗi món trừ kho của nó, tên trên hoá đơn tách khỏi tên quán (31/12/2026, v1287, chờ anh Việt duyệt)
- Giao đơn sỉ không chọn kho thì mỗi món trừ ở kho ghi trên phiếu đặt (kho khai của món). Chọn hẳn một kho thì mọi món lấy ở đó, chỉ cho lần đó. Chưa món nào khai kho thì mới hỏi.
- Kho của từng món nằm ở dòng hoá đơn, đọc qua một hàm `hach_toan_kho.kho_cua_dong`. Hoá đơn bán lẻ vẫn luôn trừ kho điểm bán. Hoá đơn sỉ cũ mọi dòng cùng một kho nên giữ nguyên cách trừ, không sửa dữ liệu.
- Nguyên liệu theo công thức của món pha tại chỗ vẫn trừ ở kho đầu hoá đơn (`vgb_kho_xuat`).
- Người mua trên hoá đơn sỉ lấy theo thứ tự: công ty Mặc định trong sổ công ty của khách (chung với Madeleine), công ty duy nhất trong sổ khi hồ sơ chưa có mã số thuế, hồ sơ khách, rồi Bán cho người tiêu dùng. Không đổi tên quán để ra đúng hoá đơn.

## Khách sỉ tách hẳn khỏi ưu đãi khách lẻ, mã khách sỉ là KS (anh Việt chọn 31/12/2026, v1287)
- Anh hỏi: "Hay đặt là KS (Khách sỉ) cho giống KL? Mà KS có được dùng những ưu đãi của KL không". Anh chọn "Không, tách hẳn khách sỉ" và "Đổi cả 5 quán đang có".
- Khách sỉ là khách thuộc NHÓM khách sỉ, một nguồn `gia_si_don.khach_si`. Khách lẻ, công ty có giá hợp đồng vài món vẫn là khách lẻ, giữ điểm và hạng.
- Không tích điểm, không xét hạng, không giảm theo hạng, không dùng điểm, không nhận Ví quà, quà chào mừng, quà theo đơn, hộ chiếu, tin điểm. Hạng máy từng xếp thì lượt xét đêm gỡ.
- Điểm đã cộng giữ nguyên trong sổ, chờ anh Việt quyết. Khuyến mãi chung cho mọi khách, mã đền bù, chương trình cài đích danh nhóm sỉ vẫn áp.
- Mã khách sỉ mới là KS và sáu số. Đổi mã SI đang có là việc làm tay trên site sau khi lên bản, số tiền trên chứng từ không đổi.

## Giá hợp đồng sỉ chờ duyệt: hệ thống soát giá vốn rồi đề xuất, Kế toán vẫn là người duyệt (anh Việt yêu cầu 30/12/2026, v1259)
- Kế toán duyệt là giá áp luôn, giám đốc không xác nhận thêm (giữ luật 17/12/2026, v890). Đề xuất không tự duyệt, không chặn nút nào.
- So giá vốn nguyên liệu với giá sỉ đã bỏ thuế. Công thức thiếu giá thì ghi Chưa đủ số, không ra số non. Một nguồn `gia_si.danh_gia`, giá vốn lấy từ `gia_von_tam.von_va_gia_le`.
- Mức giá vốn tối đa: anh Việt chọn 40% giá trước thuế (30/12/2026). Đổi ở Cài đặt (`gia_si_von_toi_da`). Để trống thì chỉ nêu số, không bao giờ ghi Nên duyệt.
- Giá vốn chỉ Kế toán và giám đốc thấy. Câu trả lại gửi Sales và tin nhóm không nêu giá vốn, tỉ lệ. Ca chốt `thu_de_xuat_gia_si_1257` (khung và bench).

## Đơn sỉ dưới 3 triệu thu phí giao (anh Việt 30/12/2026, v1261)
- Nguyên văn: "phải thu thêm tiền ship cho đơn hàng sỉ mà tổng giá trị dưới 3 triệu. Còn trên 3 triệu thì sẽ miễn phí ship". Anh chọn cách thu "Theo quãng đường, như web bán lẻ".
- Cách hiểu khi làm: đúng 3.000.000 đ là miễn phí; so trên tiền hàng đã gồm VAT; áp cho mọi khách sỉ, đơn đặt mới; đơn đã đặt giữ nguyên; không xét bán kính 7 km của khách lẻ.
- Quyết ở một hàm `si_phi_giao.quyet`, mức ở ô Cài đặt Đơn sỉ miễn phí giao từ. Phí là một dòng DVBH00001 trên phiếu đặt.
- Chỉ thu số quán đã thấy lúc gửi. Hãng không báo được phí thì vẫn nhận đơn, Sales điền sau.

## Đặt hàng nhiều hơn số cần: chỉ nhắc, có lý do, áp cho mọi món (anh Việt chọn 30/12/2026, v1263)
- Anh Việt nêu việc các bộ phận đổ cho nhau chuyện in dư hộp, và chọn: "Làm luôn, vượt thì chỉ nhắc". Không chặn, không chờ duyệt. Người đặt chọn lý do, đơn giữ lý do và tên người đặt.
- Anh Việt 30/12/2026, khi thấy bản đầu chỉ tính hộp, cup: "Nghe nó chuyên biệt quá vậy, không mang tính phổ quát cho toàn tất cả các món." Phép tính, câu nhắc dùng cho việc mua hàng phải chạy cho mọi món, không làm riêng cho một loại hàng.
- Hàng dùng quanh năm (`nen_dat_deu.py`): theo lượng kho xuất thật, cùng phép với tồn tối thiểu mỗi sáng (`ton_toi_thieu.gop_so`). Nguyên liệu đo 28 ngày; món khác và món xuất thưa đo 90 ngày. Xuất dưới 4 ngày thì ghi chưa tính được, không đoán. Chỉ hỏi lý do khi đặt quá mức đủ dùng, không hỏi vì làm tròn gói.
- Hộp, cup, túi bánh mùa: nên đặt = số bánh còn phải bán tới hết mùa, trừ hộp đang có ở mọi kho, trừ hộp đang chờ về kịp mùa. Một nguồn `nen_dat.tinh`, mọi chỗ đặt cùng gọi, không nơi nào tự tính.
- Bánh của mùa vừa hết bán tiếp sang mùa sau (v1279): chưa nhập dự bán thì chỉ tính đơn khách đã đặt, không lấy nhịp bán dịp cao điểm nhân tới hết mùa sau. Bao bì của mùa vừa hết thì nên đặt 0, không đo như hàng quanh năm.
- Hộp không bị trừ kho khi bán bánh, nên tồn trên sổ của quầy không phải số thật: dùng số đếm gần nhất, chưa đếm thì lấy số đã nhận trừ bánh đã giao.
- Có người xin mua thì hệ thống tự mở phiếu đếm đúng mã đó ở kho đang giữ. Phiếu này không khoá nhập xuất và không tự ghi sổ.
- Phép tính hỏng thì đơn mua vẫn đi tiếp. Ca chốt `thu_nen_dat`, có cả ca bench.

## Hoá đơn bán từ 01/01/2027: 5112, 5113 và phải thu theo kênh (anh Việt chọn 30/12/2026 "Cố cả hai trước 1/1", v1266)
- Kế toán trưởng trả lời 30/12/2026: bánh tự làm 5112, tiệc và dịch vụ 5113; hoá đơn ghi thẳng 1311 tới 1317 theo kênh. Phần xếp đồ uống, combo vào 5112, phí giao và workshop vào 5113, nến và thiệp vào 5111 là suy luận của người làm, đổi được ở Món hoặc Nhóm hàng.
- Tài khoản kênh đọc từ Hình thức thanh toán, cùng nguồn với phiếu thu và cấn phí đối tác. Dòng Nợ không kèm khách, dư nợ khách về 0.
- Không bao giờ chặn ghi sổ: thiếu tài khoản thì ghi 131, 5111 như cũ. Tờ đã ghi, và trả hàng của tờ 2026, giữ tài khoản cũ.
- Một nguồn `hach_toan_ban`. Ca chốt `thu_hach_toan_ban_1266` (khung và bench).

## Đối chiếu sổ phụ ngân hàng (anh Việt chốt 30/12/2026 22:46, v1270)
- Mỗi tháng kế toán thả sổ phụ vào màn Nhập sao kê đang có, không làm màn mới, không mua Misa. Máy so số dư đầu, cuối kỳ và từng giao dịch với SePay và sổ cái.
- Máy không tự ghi bút toán, không sửa sổ đã ghi. Chênh lệch cũ (có sẵn từ trước kỳ) do kế toán trưởng quyết cách ghi, máy chỉ soạn bảng.
- Ghép một-một: một dòng sổ phụ ứng với đúng một dòng trong sổ. Không coi "cùng ngày cùng tiền" là đã có cho cả nhóm. Một nguồn `so_phu.ghep` cho cả đối chiếu và bù dòng.
- Chốt số dư chỉ khi tệp tự chứng minh được (số dư nối liền, đã qua ngày cuối kỳ, app không còn khoản sổ phụ không có). Chốt là thêm mốc của màn Tiền hiện có, không đụng sổ cái.
- Số dư sổ cái và nút chốt chỉ Kế toán, Giám đốc thấy. Tài khoản ngân hàng báo số dư (Shinhan): so mỗi sáng, lệch mới báo.

## Điểm sáng trong tuần (anh Việt duyệt bản vẽ 30/12/2026, v1275)
- Hệ thống tự làm mỗi thứ Sáu trong màn Hôm nay của giám đốc, không thêm màn. Tuần là thứ Sáu tới hết thứ Năm, bảy ngày trọn.
- Vẽ cùng nét bút với tranh Vào ca, Ra ca. Ba bìa phố, vũ trụ, đoàn tàu xoay mỗi tuần; cao thấp, to nhỏ đúng theo doanh thu từng ngày.
- 08:00 thứ Sáu gửi tóm tắt vào nhóm Zalo Ban giám đốc (anh yêu cầu 30/12/2026), mỗi tuần một tin, loại Bản tin tuần, tháng.
- Giảm thì ghi giảm. Đơn rất lớn làm lệch phép so thì nói rõ. Không đếm chat riêng của nhân viên.

## Món phải ghi giấy trên Bảng thông báo của bếp (anh Việt 31/12/2026, v1276)
- Anh dặn: bảng của Bếp Pastry và Bếp Baker liệt kê luôn món nào hôm nay phải ghi giấy, món nào không cần, dài thì Xem thêm; không chờ kế toán in giấy; ghi vào phiếu, sổ tay hay giấy nào cũng được, miễn có ghi.
- Anh chọn "Mỗi món ghi một lần một tuần": hệ thống chia đều từ thứ Hai tới thứ Bảy, tối đa 15 món một bếp một ngày.
- Phần suy luận của người làm, đổi được: cần từ 30% một mẻ hoặc chưa có công thức mới phải ghi; phiếu gửi từ 17 giờ là việc ngày mai; bánh thành phẩm chỉ ghi số làm được, số hỏng.
- Không đoán: tên viết tay hợp hai món thì để quản lý bếp đánh dấu tay. Thiếu giấy không chặn Ra ca.
- Một nguồn `giay_nop.lap_mon`, bung công thức chung với màn In giấy cho bếp (`giay_bep.bung_mon`). Ca chốt `thu_bang_tin_1262` (khung và bench).

## Phiếu làm món: mỗi lượt gọi chỉ in món của lượt đó (anh Việt 31/12/2026, v1278)
- Món nước đã ra phiếu thì không tự in lại: khách vào sau quét QR gọi thêm, quầy thêm món, in hoá đơn tính tiền, in ở máy khác đều chỉ in phần chưa in. Tờ của lượt sau ghi GỌI THÊM.
- In lại cả bill chỉ khi người bấm nút và đồng ý, tờ giấy ghi IN LẠI. Không chặn in.
- Màn bill quầy hiện chip "Đã in phiếu làm món x1, x2" ngay dưới tên món nước, x là số ly đã ra phiếu (anh Việt 31/12/2026 08:27).
- Nhớ theo từng dòng của bill, không theo tên món. Một nguồn `phieu_mon`. Ca chốt `thu_phieu_mon_1272` (khung và bench).

## Phiếu phạt nhân sự chỉ ghi lỗi (anh Việt chọn 30/12/2026, v1273)
- Anh chọn "Chỉ ghi lỗi, không tính tiền": phiếu lưu lỗi, nhân viên xem được, dùng khi đánh giá hoặc xét thưởng Tết. Không trừ tiền, không trừ phép, không vào công hay tệp tính lương. Điều 127 Bộ luật Lao động 2019 cấm phạt tiền, cắt lương thay kỷ luật.
- Quên Ra ca đi theo luật riêng của chấm công, trừ phép được (anh nhắc lại 23:15 cùng ngày). Không gợi ý phiếu phạt cho lỗi này để khỏi phạt hai lần.
- Danh sách lỗi và mức gợi ý sửa ở Cài đặt nhân sự, nhóm Phiếu phạt, không chờ bản mới (anh Việt 31/12/2026: "phải có nút để cài đặt"). Đi muộn chỉ gợi ý khi trên 5 phút, mặc định đổi được (v1332).
- Phiếu thưởng dùng đúng form Thưởng nhân viên đang có, không dựng form thứ hai. Chỗ xem và quyền: mục "Thông tin lương, thưởng" ngày 02/01/2027. Một nguồn `phieu_phat_ns.py`; ca chốt `thu_phieu_phat_1273` (khung và bench).

## Bill ngày cũ ghi sổ bù không hiện ở Hôm nay; một mã QR nhận tiền hai khách (anh Việt 31/12/2026, v1281)
- Anh Việt: "bỏ ra khỏi cái màn hôm nay để cho các bạn bán hàng cho an tâm." Danh sách hoá đơn và bảng Chốt ca của quầy đếm theo ngày bán gốc (`ban_hang._bill_cua_ngay`, cùng luật `ngay_ban`). Ngày hoá đơn, sổ cái, báo cáo doanh thu giữ nguyên. Điểm không có quầy vẫn theo ngày hoá đơn.
- Người gắn tay thì máy theo: khoản chuyển khoản đã gắn số ngân hàng vào bill nào thì bill khác không tính khoản đó, dù nội dung mang mã của bill khác.
- Bill đang giữ dư một khoản thì nhả cho bill đã được gắn đúng khoản đó, chỉ khi bill cũ vẫn đủ tiền, chưa có phiếu hoàn tiền, không chứng từ nào khác giữ. Chỉ đổi ô đối soát, không đụng bút toán.
- Nhận đủ tiền thì cất mã QR; mã đã có tiền mà số phải thu đổi thì nhắc mở hoá đơn mới. Chỉ nhắc, không chặn.
- Ca chốt `thu_bill_cu_hom_nay_1271` (khung và bench).

## Tách riêng từng ly cùng món (anh Việt duyệt 31/12/2026, v1289)
- Hai ly cùng món mà dặn khác nhau thì là hai dòng. Nút "Tách riêng 1 ly" nằm ngay dòng món ở màn Tính tiền và Sửa hoá đơn, không có màn riêng.
- Chọn lại một món chỉ cộng vào dòng chưa dặn gì; dòng đã có đá, đường, ghi chú thì ly mới là dòng riêng.
- Ly tách giữ đúng giá đã lưu trên máy chủ, tổng bill không đổi, ly đã ra phiếu làm món không in lại.
- Tách ly không đổi tiền giảm: mức giảm riêng của một món tính trên tổng các dòng cùng món, áp một lần (`khuyen_mai._tinh_mot`).
- Quà trong ví là dòng riêng có dấu `qua` ở giỏ quầy; bỏ mã chỉ rút phần quà còn trên dòng đó, không đụng món khách mua cùng mã.
- Món trong combo chưa tách được. Ca chốt `thu_phieu_mon_1272` (khung và bench), `hanh_vi/tach_ly.js`.

## Bỏ màn Xuất bán sỉ (anh Việt 31/12/2026, v1290)
- Nguyên văn: "Bỏ luôn". Từ ngày có màn chưa lập phiếu giao nào. Giao hàng cho khách sỉ chỉ làm ở Đơn sỉ web, phiếu giao do máy lập và hoá đơn nối từ phiếu giao đó.
- Đường dẫn cũ `/xuat-ban-si` và link phiếu giao trong tin nhắn mở Đơn sỉ web. Không dựng lại cửa lập phiếu giao rời.

## Máy soạn mã và dòng thiết bị khi mua (anh Việt chọn 31/12/2026 "Máy soạn cả mã và thiết bị", v1294)
- Anh Việt 23/12/2026: mã TB riêng không khớp mã hàng và đơn mua, "lúc mà muốn mua lại đúng cái món đó, cái tủ lạnh đó thì làm sao?" Mã TB vẫn là số tem từng chiếc; mỗi chiếc nay nối mã hàng, đơn mua, phiếu nhập, nhà cung cấp.
- Báo giá có món chưa có mã: `soan_ma.py` soạn nháp cho bảy loại của QT-37, Thu mua đồng ý mới mở qua `danh_muc.mo_ma`. Đây là hàm soạn mã duy nhất, chỗ khác cần thì gọi lại. Nguyên liệu không soạn. Từ 30 triệu là tài sản cố định, Kế toán mở mã.
- Phiếu nhập ghi sổ, huỷ, trả hàng: `thiet_bi_mua.dong_bo` đưa sổ thiết bị theo chứng từ, chạy nền, không chặn nhận hàng, không ghi sổ kho hay sổ cái. Chỉ thiết bị từ 500.000 đ một chiếc. Huỷ, trả thì ngưng, không xoá.
- Chỉ đọc phiếu mới, không tự lập dòng cho phiếu nhập cũ.
- Ca chốt `thu_may_soan_1287` (khung và bench).

## Hàng tặng chọn ngay lúc lên đơn (anh Việt 31/12/2026, v1297)
- Anh Việt: "chưa có nút để đánh dấu là Hàng tặng ở màn lên đơn". Tạo đơn có cách trả Hàng tặng, dùng chung danh sách loại, lý do với Doanh số (`hang_tang_don.ds_ly_do`).
- Đơn giữ nguyên giá, không giảm giá, khách còn phải trả 0 đ ở mọi nơi (`so_don_erp_thuan.tinh_tien`): Vận đơn, tin, trang của đơn. Trang của đơn tặng không hiện giá vì link có thể tới người được tặng.
- Hoá đơn nháp tự vào luồng Hàng tặng, nguyên giá, Chờ duyệt. Máy không duyệt thay, không đè cách trả người đã chọn. Khách lỡ trả tiền hay đơn đổi sang cách trả khác thì thu như đơn bán.
- Ca chốt `thu_hang_tang_tao_don_1296` (khung), v1297 trong `thu_so_don_erp_965` (bench).

## Phiếu hoàn tiền khách đi chung Lô chi MB (anh Việt 31/12/2026, v1303)
- Kế toán hỏi hoàn tiền có chuyển qua lô không, anh Việt: "Lô cũng được". Phiếu Chờ chi, tiền chưa ra thì chọn được vào lô.
- Không có đường ghi sổ mới: Kế toán bấm Ghi nhận các dòng đã khớp thì từng phiếu đi đúng hai bước đang có trên phiếu hoàn (Khớp lệnh chi, Hoàn thành), bắt buộc có uỷ nhiệm chi. Giám đốc duyệt lô không ghi sổ phiếu hoàn.
- Nội dung chuyển khoản giữ cú pháp THE VAGABOND HOAN TIEN kèm mã hoá đơn, thêm mã phiếu HT ở cuối, vì một hoá đơn có thể có hai phiếu hoàn. Dòng tiền mang mã phiếu khác không tính cho phiếu này.
- Đã chuyển lẻ thì lô chặn. Từ chối phiếu đang ở trong lô: chỉ nhắc.
- Một nguồn `lo_chi_hoan_tien.py`; ca chốt `thu_lo_chi_hoan_tien_1303` (khung và bench).

## Chip Vagabond, chip Sonneto trong Madeleine (anh Việt chọn 31/12/2026, v1306)
- Anh Việt: "Làm chip Sonneto, chip Vagabond để phân loại chat nhé... làm dọc cái cạnh trái của ô chat". Xem hai bản vẽ, chọn "A: nhãn dọc từng khách".
- Mỗi khách một nhãn dọc cạnh trái; hai chip lọc đứng đầu hàng lọc, lọc qua bộ lọc Kênh sẵn có. Sonneto là hai kênh trong `kenh_sonneto.KENH`, còn lại là Vagabond.
- Số trên chip là số dòng khách, máy chủ đếm bằng đúng phép lọc (`dem_hieu`), màn không tự cộng trừ. Ca chốt `thu_chip_hieu_1289`, có ca bench.

## Đề xuất món mới: nhiều size, chọn thay vì gõ (anh Việt 31/12/2026, v1307)
- Anh Việt: "làm sao để máy có thể gợi ý được phần này nữa, gợi ý từ những mã tương tự, rồi để cho người ta hạn chế tối đa chuyện nhầm lẫn, không cho viết tự do, làm thành các field rõ ràng."
- Một đề xuất nhiều size, mỗi size một giá và một mã. Size chỉ chọn trong khuôn `size_mon.py`; chữ gắn vào tên mã do máy viết ("size 12cm", web đọc được). Ô quy cách ghi gộp nhiều size thì không mở được mã ở mọi đường của `danh_muc.mo_ma`.
- Nhóm, size, giá, thành phần gợi ý từ món đang bán. Size chưa món nào có thì nói chưa có gợi ý, không bịa số. Giá lệch nhiều chỉ nhắc, không chặn.
- Duyệt là tất cả hoặc không: hỏng một size thì không mã nào được tạo. Ca chốt `thu_mon_nhieu_size_1293` (khung và bench).

## Kho ghi sổ phiếu nhập thì báo ngay người đặt hàng (anh Việt duyệt 31/12/2026, v1308)
- Báo riêng người lập đơn mua, ngay lúc phiếu nhập vào sổ: số nhận, phần còn thiếu theo đơn, số ảnh phiếu giao. Link mở thẳng đơn đó.
- Chỉ thông báo điện thoại và chuông trong app. Không thêm tin máy vào nhóm Zalo. Nhật ký 22:00 của Kho giữ nguyên.
- Không báo: phiếu trả hàng, phiếu không có đơn mua, phần giao dư Thu mua vừa tự duyệt, người đặt tự ghi sổ. Tin hỏng không bao giờ được chặn phiếu nhập.
- Ca chốt `thu_bao_nguoi_dat_1298` (khung và bench).

## Hôm nay của giám đốc: chỉ việc tới lượt giám đốc, việc nào cũng có đề xuất (anh Việt 31/12/2026, v1310)
- Anh Việt: "Quyết gì mà lắm thế dài quá. Kế toán duyệt mà cũng báo anh làm gì"; "Màn này bắt đầu lắm việc rồi mà không có đề xuất hành động".
- Khối Anh cần quyết chỉ có việc chính giám đốc phải bấm. Bước của Kế toán, Thu mua, quản lý bộ phận chỉ đếm một dòng chữ nhỏ. Nơi sinh việc ghi ô `ben_cho`; không ghi thì coi là việc của người xem, không giấu.
- Mỗi việc, mỗi con số vàng, đỏ của bộ phận kèm câu Nên làm. Thêm loại việc hay chỉ số mới thì phải thêm câu (`NEN_LAM`, `DE_XUAT_BP`), ca kiểm chặn nếu thiếu.
- v1381: khoản khai chi phí xe có cảnh báo (khai hai lần, đổ quá bình) là bước của Kế toán, không vào khối này. Một loại việc gồm nhiều việc khác nhau thì câu theo ô `muc` (`NEN_LAM_MUC`).
- Hồ sơ hệ thống rà đạt gom một dòng để duyệt một lần; hồ sơ có điểm phải xem thì đứng riêng kèm lý do. Hệ thống không tự duyệt.
- Ca chốt `thu_viec_giam_doc_1306` (khung), `thu_hom_nay_gd_822` (bench).
- Không để tin Zalo chờ giám đốc duyệt trên màn này. Nguyên văn 31/12/2026 17:10: "tắt cái tính năng này ở màn giám đốc luôn đi, anh không vào duyệt đâu, cho em tự quyết". Màn chỉ còn dòng Zalo của giám đốc ở cuối, dẫn vào Cài đặt; điện thoại không rung gọi vào duyệt. Máy chủ vẫn đọc tin, tự trả lời chat nhân viên đã chọn (`zalo_gd.quet`); chữ chạm tiền, lương, nhân sự, duyệt vẫn không tự gửi. Giờ làm từ 7 giờ tới 19 giờ ("từ 7AM đến 7PM"); chat chưa chọn thì không đưa AI đọc; `zalo_gd_hen.tong_hop` cho số liệu bản tổng hợp mỗi giờ. Câu máy viết đủ chữ "không", không viết "k".
- Câu nhắn nhân viên thay giám đốc phải chỉ đích xác việc cần làm ("phiếu đang chờ chị duyệt", không viết "có phiếu đang chờ chị"), anh Việt 31/12/2026 21:30. Ngày 01/01/2027 anh chọn "Ít tin, máy vẫn trả lời khi hỏi", rồi 10:19 dặn thêm "Cứ cho link khi cần thiết chứ": mỗi tin một hai câu, việc cần mở đúng phiếu hay màn thì kèm một link ở cuối, không bắt buộc. Giọng theo lời anh 09:56: "gãy gọn, có quyết định, có action, không có vòng vo tam quốc, cũng không la làng dãy nảy lên mất bình tĩnh"; tối đa 5 tin chủ động một ngày; hướng dẫn, nhắc việc lên chuông app và Bảng thông báo. Máy chủ giữ khuôn ở `zalo_gd_thuan.loi_ngan`, link dựng theo `MAN_PHIEU`; số tin một ngày do người soạn giữ, máy chủ chưa chặn.
- Quét Zalo của giám đốc theo tin CHƯA TRẢ LỜI, không theo tin mới. Nguyên văn 01/01/2027 12:49: "Quét những tin nào mà chưa rep ấy em. Sửa đi. Những tên ai có chữ VGB thì phải quét hết". Chat có chữ VGB trong tên tự vào danh sách ĐỌC (`zalo_gd.duoc_doc`), chat mới cũng vậy; quyền máy TỰ TRẢ LỜI vẫn chỉ các chat giám đốc đã chọn (`zalo_gd.nhan_vien`), nhóm có người ngoài chỉ đọc. `zalo_gd_hen.tong_hop` trả `chua_tra_loi`: từng chat, người gửi, giờ, nguyên văn, có ảnh hay không, kể cả tin máy cho là để biết; bỏ tin bot và câu chỉ dạ vâng; còn báo tới khi giám đốc nhắn vào chat. Chat không có chữ VGB mà chưa chọn thì vẫn chỉ đếm số.
- v1406 Gọi người soạn (Claude) ngay khi có tin nhân viên máy chưa trả lời được, anh Việt chọn 02/01/2027 trên thẻ "Làm luôn, có tin là gọi em". Lời gọi chỉ một câu cố định, KHÔNG kèm nội dung tin, tên, số điện thoại. Mỗi tin gọi một lần, gom 2 phút, cách nhau ít nhất 5 phút, từ 7 giờ tới 19 giờ, một ngày tối đa 40 lần. Mã kết nối do chính giám đốc tạo trên claude.ai và tự dán ở Cài đặt; chưa có mã thì không gọi. Gọi hỏng không được làm hỏng lượt đọc tin. Ca chốt `thu_zalo_gd_goi_1405` (khung và bench).

## Chống nhầm đơn đợt 2: hẹn giao lại, kiểm lại tiền, nhắc trước khi tạo (anh Việt 31/12/2026, v1312)
- Anh Việt: "cả quầy, cả sales, còn những chỗ nào dễ nhầm nữa em làm luôn". Mọi chỗ mới chỉ nhắc, không chặn.
- Hẹn giao lại đổi ngày, khung giờ ở ĐƠN rồi vận đơn theo (nhịp đồng bộ đọc từ đơn); giữ nguyên tiền và hoá đơn. Chỉ Sales bấm, vận đơn phải đang Không giao được. Khách được hỏi lại trước giờ giao mới.
- Nhân viên giao hàng không tự sửa số phải thu, chỉ nhờ Sales kiểm. Số đổi hay Sales báo đúng thì người giao được báo lại.
- Bảng "Đọc lại trước khi tạo đơn" có thêm năm câu, một nguồn `hop_thu_thuan._nhac_nham`. Ca chốt `thu_chong_nham_1309` (khung), `thu_giao_lai_1309` (bench).

## Đổi cách trả của đơn đã lên (cùng lời anh Việt 31/12/2026, v1313)
- Đơn trong sổ đơn ERP lên từ thẻ Tạo đơn: Sales đổi cách trả ở màn Đơn hàng, không huỷ đơn. Chỉ khi khách chưa trả đồng nào, chưa giao, hoá đơn chưa ghi sổ; khách đang ở cổng thẻ thì chờ tối đa 15 phút.
- Chỉ đổi cách Sales chọn. Tổng tiền, số phải thu, link giữ nguyên; tiền về theo cách nào cũng vào đơn. Hàng tặng đổi ở Doanh số. Một nguồn `don_erp_thuan.khoa_doi_cach`; ca chốt `thu_doi_cach_tra_1310` (khung và bench).

## Mẫu giấy tờ A4 và chữ ký (anh Việt chốt 31/12/2026, v1329)
- Toàn bộ giấy A4 theo một mẫu "khối chữ lớn": tên giấy thật to, một màu nhấn, bảng thẳng cột. Bản gửi điện tử có khối xanh; bản để in nền trắng, chỉ một vạch đen ("cái dải xanh này in ra thì chắc đen thui").
- Chữ trong bảng từ 10,5 pt, nhỏ nhất 9 pt ("chữ bé thế nhỉ"). Luôn có dòng thuế. Ô ký của nhà cung cấp, của khách để trống.
- App tự đặt chữ ký đúng người vào ô ký. Chỉ hiện khi chính người đó đã bấm lập hoặc duyệt trên app; không ai ký thay; phiếu nháp, trả lại, huỷ không mang chữ ký. Ảnh chữ ký lưu riêng tư.
- Mỗi người tự làm chữ ký: ký trên màn hình hoặc chụp để hệ thống bỏ nền. Người lập, duyệt chi và phụ trách bộ phận, điểm trong Cài đặt nhân sự chưa có thì được nhắc ở Việc cần làm.
- "Toàn bộ" là mọi giấy A4 của tiệm, gồm báo giá, hợp đồng, phiếu giao hàng, kế hoạch sản xuất. Giấy bếp chỉ đổi đầu giấy và kiểu chữ, giữ nguyên ô ghi. Hợp đồng để trống ô ký. Hoá đơn in nhiệt, tem, cờ cắm bánh làm riêng.
- Một nguồn: `mau_giay` (khuôn), `chu_ky_nguoi` (chữ ký). Giấy A4 mới phải dựng từ khuôn này. Ca chốt `thu_mau_giay_1315` (khung và bench).

## AI gợi ý cho Sales trong Madeleine phải có skill và trí nhớ (anh Việt 01/01/2027, v1335)
- Anh Việt: "phải làm skill em ạ, rồi nạp vào cho model AI ở trong chat để có thể gợi ý được tốt hơn, chứ hiện tại hình như là đang gợi ý không có skill, không có memory". Về Sales: "đây là AI đang hỗ trợ các bạn".
- Skill là tệp `vagabond/skill_tra_loi_khach.md`, rút từ cách Sales nhắn khách. Sửa cách AI trả lời thì sửa tệp này, không rải thêm câu dặn ở nơi khác. Dùng chung cho câu soạn sẵn và Gợi ý cho Sales; cùng công tắc Skill và trí nhớ (`tl_tu_lieu_moi`).
- Câu gợi ý: một tới hai câu, hỏi một ý, trả lời thẳng. Không biết thì nói Sales cần tra gì, không viết câu hẹn suông cho khách. Câu đã bị cắt hoặc còn điều cần tra không bao giờ tự gửi.
- Khung gợi ý không bày câu của tin đã trả lời. Tin đã gửi ghi tên Sales trước, AI chỉ là gợi ý.
- Ca chốt `thu_skill_tra_loi_1334`.
- 02/01/2027, v1385. Anh Việt: "Có cách nào theo marketing psychology để nói chuyện với khách khiến khách thấy thích và dễ mua hơn không? Thì liệt kê vào skill", và tập trung vào chăm sóc khách hàng ngành xa xỉ. Mục D của skill: mười cách nói, nguồn và cách đã loại ở `docs/nghiep-vu/cach-noi-voi-khach-xa-xi.md`. Câu giục khách, khoe điều không có số liệu, so với tiệm khác không bao giờ tự gửi. Ca chốt `thu_skill_xa_xi_1384`.
- 02/01/2027 00:38, anh Việt sửa bốn câu mẫu, áp cho mọi câu nói với khách:
  - "nói chuyện mà phủ định là dốt, phải để cửa cho khách tự lựa chọn". Thay "không hợp cho bé" bằng "em sợ là không hợp với bé".
  - Khách chê đắt: nói nguyên liệu thật, "bên em cũng rất cố gắng để cân bằng giá bán rồi ạ", không vội đẩy size nhỏ.
  - Khách hỏi người nhà: "Nếu anh chồng thích vị gì chị cứ báo em ạ", quan tâm tới người khách vừa nhắc.
  - Chưa có món: "mùa này bên em chưa có dâu để làm bánh ạ", nói "chưa" kèm lý do thật.
  - Rượu, dị ứng, hết bánh vẫn nói rõ sự thật, chỉ nói nhẹ đi.
  - 00:40, hãng chocolate: "Dùng callebaut đấy em, em có thể tự link với dữ liệu mua hàng". Máy nối công thức đang dùng với đơn mua 180 ngày (`nguyen_lieu_mon.py`), chỉ nói hãng có trong đúng bánh đó. Nước là nước của hãng, không phải nơi trồng trái cây.

## Khách xin đổi giờ giao chỉ hiện trên màn (anh Việt 01/01/2027, v1342)
- Ô đơn ở màn Đơn hàng, Vận đơn, Xếp tuyến nhấp nháy viền đỏ và nhãn nói đúng thứ khách xin đổi (giờ giao, địa chỉ), tới khi Sales bấm Đã báo lại khách. Tên nút phải nói được việc người bấm vừa làm. Không nhắn nhóm, không nhắn riêng từng người, không dựng chỗ chặn.
- Khách đổi gấp quá, bếp không kịp thì giao trễ hơn một chút và xin lỗi khách. Ca chốt: `thu_hoi_truoc_giao_1142` (v1342).

## Món thử của R&D: bếp chỉ ghi giấy rồi chụp (anh Việt 01/01/2027, v1343)
- Anh Việt: "bếp không cần phải đụng quá nhiều vào máy, chỉ cần ghi giấy rồi chụp thôi", xuất kho "cũng là ghi giấy hết". Máy lấy ảnh ở nhóm Zalo bếp, lưu từng lần thử, soạn phiếu xuất NHÁP mục đích Mẫu thử. Ghi sổ vẫn là thao tác của quản lý kho.
- Anh chọn "Làm đủ, chia hai bước": đọc giấy, lưu lần thử, soạn phiếu trước; giấy thật đọc đúng rồi mới bật gợi ý lần thử sau.
- Máy chỉ lấy số ở cột Cân thật, không lấy số in lần trước. Số chưa chắc, mã chưa rõ thì không vào phiếu tới khi có người xác nhận. Giấy chưa rõ món hay lần nào thì để Tờ chờ xem lại, không đoán.
- Cùng một tờ gửi lại chỉ sửa lần đó. Kho đã sửa số trên phiếu nháp hoặc đã bỏ phiếu thì máy không làm ngược lại.
- Một nguồn: `thu_mon.py`, phép thuần `thu_mon_thuan.py`. Ca chốt `thu_mon_thu_1334` (khung và bench).
- Giấy bếp ghi tay có chữ chìm khổ lớn dưới nền để phân loại (anh Việt 01/01/2027: "to thật to, ẩn ở dưới nền opacity thấp"). Một nguồn `chu_nen.py`: mẫu giấy mới phải khai chữ ở `NHAN`.

## Sổ xe giao hàng nằm trong Thiết bị và bảo trì (anh Việt 01/01/2027, v1344)
- Anh Việt: "đưa vào lịch sử sửa của cái xe đấy", "máy tự đề xuất luôn là thấy sao đổ xăng nhiều thế", "nhớ có biển số, cà vẹt xe, hình chụp, chỗ lưu". Anh chọn thêm nhóm Xe giao hàng ngày 01/01/2027, không làm màn mới.
- Nhân viên ứng tiền thì khai ở Chi phí xăng xe - sửa xe; tiệm trả thẳng thì Kho ghi Bảo dưỡng. Hai nơi này là nguồn, hạn nhớt, mức xăng, tiền mỗi km luôn tính lại từ đó (`so_xe.py`). Không tạo bút toán, hoàn ứng vẫn do Thu mua, Kế toán duyệt.
- Dấu hiệu lạ (quá bình, hai lần một ngày, khai trùng, km lùi, xăng nhiều) chỉ nhắc người duyệt, không chặn.
- Mặc định nhớt 2.000 km hoặc 180 ngày, cái nào tới trước; Kho sửa từng xe. Nhắc riêng người giữ xe, không vào nhóm Zalo.
- Ảnh cà vẹt, bảo hiểm là ảnh riêng tư, mở qua `so_xe.xem_anh`. Ca chốt `thu_so_xe_1337` (khung và bench).

## Điện thoại chờ duyệt vẫn giữ giờ bấm (01/01/2027, v1345)
- Máy chưa duyệt mà đúng Wifi, đủ ảnh: lượt Vào ca, Ra ca được ghi giờ, chờ xác nhận. Duyệt điện thoại xong thì hệ thống tự duyệt lượt đủ bằng chứng, giờ giữ nguyên. Từ chối điện thoại thì bỏ các lượt đang chờ của máy đó. Máy đã bị từ chối vẫn bị chặn.
- Hệ thống vẫn không tự duyệt điện thoại. Lý do trên lượt: một nguồn `cham_cong.LY_DO_TB`. Ca chốt `thu_man_treo_913` (khung), `thu_cham_cong_703` (bench).

## Bán thành phẩm chỉ cân 3 lần rồi thôi in phiếu (anh Việt 01/01/2027, v1346)
- Nguyên văn: "chỉ cần cân 3 lần thôi là lấy số trung bình để dùng được rồi" và "cái số nào của bán thành phẩm nào dùng chung mà đã xong rồi thì em đừng cho in nữa".
- Một lần cân là một NGÀY có số ô ★ (gram dùng được), quy về một mẻ. Nhiều tờ cùng ngày là một lần, lấy tờ sau. Ô ★ trống thì không tính.
- Đủ 3 lần: thôi in phiếu ở mọi cửa (in riêng, in theo phiếu, in bộ), thôi đòi giấy ở Bảng thông báo. Cân lại từ đầu thì in trở lại. Mousse, cheesecake vẫn in ô số cái vì Kiểm bánh cần.
- Số trung bình KHÔNG tự ghi vào công thức, người có quyền xem rồi mới sửa.
- Một nguồn `can_ba_lan.da_can`, luật tính ở `can_ba_lan_thuan.py`. Ca chốt `thu_can_ba_lan_1343` (khung và bench).

## Đơn hàng Madeleine (anh Việt 01/01/2027, v1350)
- Ô, màn "Đơn hàng" của Sales tên là "Đơn hàng Madeleine". Đường dẫn và mã ô QLDT giữ nguyên. Tên nội bộ, không đưa vào tin gửi khách. "Đơn mua hàng" không đổi.
- Tin báo đơn web ghi "Đã vào Đơn hàng Madeleine" và link mở thẳng đúng đơn. Một nguồn `bao_du_tien.link_don_web`.
- Đơn đã giao mà máy chưa lập được hoá đơn: màn Doanh số và tin 23:55 nêu mã đơn, lý do. Ca chốt `thu_go_pancake_1338` (khung và bench).

## Thông báo có việc cần làm, tờ ghim biết lắc (anh Việt 31/12/2026, v1330)
- Anh Việt: "ghim cái tiêu đề thông báo lên bảng ghim... khi bấm vào sẽ nhảy ra full cái thông báo, có màn để soạn thảo thông báo (chữ đậm, in nghiêng,...)"; "Nhiều khi cứ thông báo hết mà cũng chả đứa nào đọc... thông báo cũng không tạo ra được cái action cho nhân viên".
- Tờ chỉ lắc khi người xem còn nợ: chưa đọc (nhẹ), việc còn tối đa một ngày tới hạn mà chưa xong (mạnh). Mỗi lúc một tờ. Một nguồn `bang_tin_thuan.lac`.
- Nhắc đúng người còn nợ, không nhắc cả nhóm: người đăng bấm, hoặc máy tự nhắc 9 giờ sáng, mỗi hạn một lần. Chỉ nhắc, không chặn chấm công hay việc khác.
- Đổi việc hay đổi hạn thì mọi người đọc lại; sửa chữ thì không.
- Nội dung lọc ở máy chủ bằng `bang_tin_thuan.sach_html`. Ca chốt `thu_thong_bao_viec_1330` (khung và bench).

## Món mới tự lan, theo việc mở bán tới khi xong (anh Việt 31/12/2026, v1331)
- Anh Việt: món đã có mã thì "tự động lan truyền đến tất cả mọi người để mọi người nhận diện code, nhận diện hình bánh, học thuộc thành phần bánh"; việc đi kèm thì máy theo từng người tới khi hoàn thành.
- Nối vào phiếu Đề xuất món mới và Bảng thông báo, không có quy trình thứ hai. Danh sách việc, bộ phận, hạn: một nguồn `mon_moi_thuan.VIEC`.
- Việc app nhìn được (công thức, ảnh, web, bài đăng) thì app tự đánh dấu, không có nút tự khai là xong.
- Lỗi ở phần báo tin không được làm hỏng việc Kế toán tạo mã. Chỉ nhắc, không chặn bán.
- Ca chốt `thu_mon_moi_lan_1331` (khung và bench).

## Cuốc xe đặt ở app của hãng (anh Việt 01/01/2027, v1360)
- Be không có cổng gọi xe cho hệ thống; Grab cũng đặt ở app của Grab. GreenSM đặt trên app của Green mới áp được mã giảm giá, gọi qua cổng thì không. Nên chọn ba hãng này (và Lalamove) là vào chỗ ghi cuốc; gọi Green thẳng từ hệ thống chỉ là lối phụ. Ahamove vẫn gọi thẳng.
- Đầu vào là link chia sẻ chuyến và ảnh màn hình (anh Việt 10:18: "Gõ tay là thấy không ưng rồi đó"). Máy đọc mã cuốc, mã giảm giá, cước, các điểm giao từ ảnh; link vào ô `tracking_url` của mọi đơn trong cuốc để trang đơn của khách có nút Theo dõi tài xế. Gõ tay chỉ để dự phòng; thiếu thì nhắc, không chặn.
- Một cuốc nhiều điểm: máy tự dò điểm ra từng đơn và chia cước (theo km khi ảnh có đủ km, không thì chia đều), cộng lại đúng bằng cước thực trả. Không bắt nhân viên ghi từng đơn.
- Sao kê hãng nối theo mã cuốc: một mã là một cuốc, dù chở nhiều đơn. Cước đơn đã đối soát không bị chia lại.
- Gọi xe phải chọn được nơi lấy hàng (bếp 307/1 hoặc quầy).
- Máy phải chống dán nhầm link xe giữa hai khách (anh Việt 01/01/2027 15:24): đọc được điểm giao thì tự so, báo xe giao cho ai và mời chuyển sang đúng đơn; không đọc được thì hỏi lại tên khách khi lưu. Chỉ nhắc, không chặn.
- Chuyến GreenSM gọi từ hệ thống thì máy tự lấy tên, số điện thoại tài xế và tự chuyển Đã giao khi MỌI điểm giao đã xong (Sales báo lỗi 01/01/2027, v1371). Mang bánh về, giao hỏng thì là Không giao được. Cuốc ghi tay bằng link dán (GreenSM, Be): hiện tài xế và nhắc khi hãng báo đã giao, không bao giờ tự đóng đơn vì link có thể dán nhầm.
- Be không có API. Link chia sẻ của Be (tracking.be.com.vn) có đủ mã cuốc, cước gốc, được giảm, thực trả, tài xế, vị trí: máy đọc từ link, không bắt gõ hay chụp màn hình (anh Việt 01/01/2027 10:18, v1371). Grab ít dùng, làm sau (anh Việt 01/01/2027 18:31).
- Số tài xế gọi The Vagabond là hotline (Biên tập web, thẻ Liên hệ), mọi hãng đọc một hàm `giao_hang.so_lien_he`. Ô `ahamove_mobile` chỉ để đăng nhập Ahamove (Sales báo 02/01/2027, v1402).
- Một nguồn `cuoc_ngoai.py`; ca chốt `thu_cuoc_ngoai_1340` (khung và bench), `ghi_cuoc_xe_1340.js`.

## Bước chờ ai thì hiện ở Việc cần làm của người đó (anh Việt 01/01/2027, v1361)
- Anh Việt: "Cứ tới bước nào của người nào thì nó phải hiện vào đúng màn cần làm của người đó chứ". Luồng mới có bước chờ người bấm thì làm sẵn dòng ở Việc cần làm ngay trong PR đó.
- Kế toán: mỗi nhóm việc một dòng, đọc từ chính hàm của màn đích (`viec_ke_toan.py`), làm xong tự mất. Chỉ người ghi sổ thấy (vai AP Kiểm soát), quản lý bếp mang vai kế toán để xem giá vốn thì không.
- Việc chi tiền và việc ghi sổ không gắn nhãn "trễ hẹn", không đếm "đã quá hạn" ở Duyệt phiếu chi. Anh Việt 01/01/2027: "nhiều khi trễ hẹn mà không có đủ tiền hoặc là cần ưu tiên tiền cho chuyện khác thì tùy vào kế toán sắp xếp thôi chứ". Hạn trả vẫn xem được ở Hồ sơ thanh toán. Nhãn này còn cho việc có ngày hẹn thật: hàng về, chuyển kho, quà tặng.
- Ca chốt `thu_viec_ke_toan_1348` (khung và bench).

## Tiền về không rõ giờ của đơn cũ: máy tự kết luận, không báo từng đơn (anh Việt 01/01/2027, v1389)
- Anh Việt (loạt chuông "Đơn ... cần soát tiền" lúc 23:00): "Cái mớ này là sao? Máy lo được không em". Máy tự quyết được thì không báo ai; phần thật sự cần người thì gom một dòng ở Việc cần làm của Kế toán, không rung máy, không tới giám đốc.
- Một nguồn `so_don_erp_thuan.phai_hoi`: đơn hết nợ, Pancake chưa ghi khoản nào, hay tiền về nằm gọn trong số Pancake đã ghi thì máy tự kết luận. Chỉ hỏi khi đơn còn nợ mà tiền về nhiều hơn số đã ghi, hoặc đúng bằng số còn thiếu. Lúc chờ vẫn coi là khoản cũ, không cộng hai lần.
- Kế toán ghi sổ được bấm Ghi đã trả phần chuyển khoản của đúng đơn đang có dấu này, không được sửa gì khác trên đơn.
- Lượt chép hay quét hàng loạt không được bắn chuông theo từng bản ghi.
- Ca chốt `thu_go_pancake_1338`, `thu_viec_ke_toan_1348` (khung và bench).

## Duyệt xong thì phiếu rời màn người duyệt (anh Việt 01/01/2027, v1374)
- Anh Việt: "Mấy phiếu này là anh đã duyệt hết rồi mà sao nó vẫn nằm ở trong cái màn việc cần làm của anh nhỉ?". Việc cần làm của giám đốc chỉ giữ việc tới lượt giám đốc bấm, kể cả khi giám đốc mang thêm vai kế toán.
- Nguồn việc có bước chờ bên khác phải ghi ô `ben_cho`. Một nguồn lọc: `viec_can_lam.tach_cho_giam_doc`, cùng luật với khối Anh cần quyết.
- Việc của kế toán không giao đích danh cho giám đốc (`giao_viec.bo_giam_doc`), trừ khi không còn ai khác giữ vai.
- Ca chốt `thu_viec_da_duyet_1373` (khung và bench).

## Bảng chọn món ở quầy (anh Việt 01/01/2027, v1366)
- Bánh mã sỉ (BAWS, nhóm Bánh Wholesale) không hiện ở quầy. Ẩn bằng bộ lọc, không tắt mã: kế toán vẫn cần mã để xuất hoá đơn cho khách sỉ.
- Món ít bán tại quầy (chưa có giá, vé lớp học, phụ thu, chọn màu bánh, bánh trung thu ngoài mùa) không bày sẵn nhưng gõ tên vẫn ra, không chặn thu ngân. Một nguồn `posMonAn`, `posDonMon` (09-tinh-tien-quay.js).
- Cột hoá đơn giữ cỡ mặc định, có nút Mở rộng màn (mũi tên chéo hai đầu), nhớ riêng từng máy.
- Ca chốt `pos_o_anh_1296.js`.

## Trang quét QR tại bàn: máy làm trước, cần người mới gọi người (anh Việt 01/01/2027, v1370)
- "Xin tính tiền" là mời khách tự trả ngay trên điện thoại (số tiền, món, điểm, voucher, hoá đơn công ty, chuyển khoản). Gọi nhân viên chỉ là lựa chọn phụ, khi khách vẫn muốn. Thêm việc trợ giúp mới thì hỏi trước: máy làm trọn được không.
- Điểm và voucher tự trừ đã có sẵn mà khách không biết, nên phải MỜI ở đúng chỗ khách trả tiền, không giấu trong màn khác.
- Chỗ trợ giúp (trang khách và màn quầy) dùng chip, mỗi loại việc một màu. Không tô đỏ cả dải, cả thẻ; đỏ chỉ dành cho chữ số phút khi bàn chờ từ 5 phút.
- Khách ghi thông tin xuất hoá đơn được khi ô còn trống hoặc do chính khách ghi; không đè thông tin thu ngân nhập.

## Công nợ phải thu theo công ty cho kế toán (anh Việt 01/01/2027, v1377)
- Kế toán theo dõi công nợ theo mã số thuế, mỗi mã một dòng, khách lẻ chung một dòng; Sales vẫn theo tên người đặt. Làm bằng cách xem thứ hai trên màn Công nợ phải thu và Excel, KHÔNG gộp mã khách, KHÔNG đổi sổ 131.
- Mã số thuế lấy từ người mua trên chính hoá đơn (`vgb_xhd_mst`), không lấy từ hồ sơ khách. Mã sai dạng thì tính vào khách lẻ và báo rõ trên tờ đó.
- Số còn nợ chỉ có một phép `cong_no.tinh_con_doi`; tổng theo công ty phải bằng `tong_ca_phieu`. Tờ đã nằm trong phiếu đề nghị thanh toán vẫn có mặt.
- Một nguồn gom `gom_phap_nhan.gom_theo_mst`; ca chốt `thu_cong_no_cong_ty_1377` (khung và bench).
- Anh Việt chọn 02/01/2027 (v1395): tiền khách đã trả mà sổ chưa trừ vào hoá đơn nào thì HIỆN trên dòng công ty và trong Excel, không tự trừ vào số nợ, không ghi sổ. Nối theo mã số thuế của khách đứng tên khoản tiền.

## Thưởng và hoa hồng trả cùng lương (anh Việt 01/01/2027, v1378)
- Nguyên văn: "Không phải là làm phiếu chi thưởng nhé em", "toàn bộ tiền lương thưởng là đều phải qua Adecco hết, thì sẽ cộng vào bảng lương ở bên đó rồi bên đó chi". Thay điều cũ ngày 01/09/2026 (hoa hồng chuyển khoản tách khỏi lương).
- Phiếu thưởng, phiếu phạt và phiếu hoa hồng là sổ ghi trong tháng. Cuối tháng máy tổng kết vào tệp tính lương, trả một lần. Không đi qua luồng chi của tiệm, không lập đề nghị chi.
- Giám đốc duyệt phiếu hoa hồng xong là vào lương luôn. Phiếu của kỳ cũ hơn tháng trước thì người xem lại đã trả chưa rồi mới bấm Cộng vào lương, tránh trả hai lần.
- Một nguồn: `ttnb_thuong.cua_thang` gộp phiếu thưởng và `kpi.khoan_luong`. Ca chốt `thu_kpi` (khung), `thu_kpi_tu_khai_1379` (bench).
## Máy tự tính hoa hồng ba vị trí (anh Việt 01/01/2027, v1384)
- Nguyên văn: "sau này máy phụ trách hết nhé"; chọn "3 vị trí trước, cả tiệm sau". Từ kỳ 01/2027 máy tự tính, tự lập phiếu cho Sales, Marketing, Quản lý cửa hàng. Kế toán chỉ soát, giám đốc duyệt. Bếp, quầy làm đợt sau.
- Mức và luật lấy từ `docs/de-xuat-chinh-sach-hoa-hong-11-2026.md` (3.0 tới 3.3, 3.7, 3.8, 7.1). Một nguồn tính: `hoa_hong_may.py`.
- Cách hiểu của người làm, sửa được: món bán kèm là mọi món trong đơn có bánh ổ trừ bánh ổ, bánh theo mùa, phí giao, hàng sỉ, tiệc; đơn nhận ở quầy nào cũng tính cho quầy; hàng của đơn bán trước 2027 trả lại sau không trừ theo luật mới.
- Hàng trả (F2): kỳ chưa chốt thì tính lại phiếu; kỳ đã trả thì thu hoa hồng đã trả của đơn x tiền hoàn / tiền đơn, mỗi tờ trả một lần, không tính lại cả kỳ. Phần hoa hồng của từng đơn chia theo tiền trong tổng doanh thu của khoản đó. Số trên phiếu đứng yên từ lúc kế toán nhận, hàng trả sau lúc đó thu ở phiếu sau.

## Tiền khách chuyển khoản khớp vào hoá đơn còn nợ (kế toán trưởng 02/01/2027, v1396)
- Nguyên văn: "Nếu sao kê có tên hay nội dung có tên thì mình gắn với công nợ và hóa đơn để clear công nợ cho hết k?"
- Làm trên màn Sao kê chưa có chứng từ đang có. Máy khớp theo số hoá đơn, tên, mã số thuế và số tiền; kế toán bấm xác nhận. Chỉ lập phiếu thu nháp trỏ đúng hoá đơn, ghi sổ vẫn cần ảnh chuyển khoản khách gửi.
- Chỉ có số hoá đơn mà không đúng số tiền thì phải có thêm tên hay mã số thuế người mua mới tự nhận. Hai người mua cùng khớp thì không đoán. Tên phải đúng trọn: "Nguyễn Văn Anh" không phải Nguyễn Văn An; gần giống chỉ bày ra cho kế toán xem (`khop_cong_no.muc_ten`).
- Hoá đơn vừa có công nợ vừa có phần khách trả ngay chưa có phiếu thu: tiền đúng bằng đúng một phần thì máy nhận phần đó, không thì kế toán chọn. Phiếu thu mang dấu đúng phần để màn Công nợ trừ đúng một lần (`khop_cong_no.phan_thu`).
- Khách trả dư: máy không lập, kế toán quyết phần dư. Bút toán đã ghi sổ không sửa, chỉ liệt kê.
- Một nguồn: `khop_cong_no.de_xuat`; số còn nợ lấy ở `cong_no.tinh_con_doi` và `thu_tien.con_chua_phu`.

## Dạy trợ lý Madeleine ngay trên app (anh Việt 02/01/2027, v1399)
- Nguyên văn: "Cứ mỗi lần cập nhật cái gì là lại phải deploy à?... Hay là có thể đưa tài liệu vào để train luôn ở trên app?"; chọn "Làm, có cả tải tài liệu".
- Cách nói, tư vấn sửa ở Cài đặt trợ lý, mục Cách nói với khách: lưu là dùng, giữ mọi bản để quay lại. Tài liệu tải lên thì máy rút ý, người duyệt mới dùng.
- Phần khoá trong mã: rượu, dị ứng, tiền, giảm giá, không giục khách (`skill_tra_loi_khach.md`, dòng KHÔNG BAO GIỜ).
- Tin khách cũ hơn 30 phút, chuyện dị ứng, rượu, mang thai, câu hẹn giờ giao cụ thể: máy chỉ soạn, Sales gửi. Cửa này nằm trong mã (`phai_sales_xem`), ý sửa trên app không đổi được. Số còn nhận trên web không dùng để báo hết với khách mà tiệm đã nhận.

## Chuẩn chung bảo quản, hạn dùng, dị ứng cho mọi bánh (anh Việt 02/01/2027, v1403)
- Nguyên văn: "phần dị ứng bảo quản hạn dùng thì em tự tra cứu các tài liệu lớn về bảo quản bánh ngọt đi, rồi làm tổng quát luôn cho bếp, áp hết lên luôn đi, chứ bếp cũng không có chuyên môn đâu về phần này."
- Anh Việt chốt số (02/01/2027): croissant, chocolatine, bánh nướng nhân kem để tủ đông 30 ngày, khách ăn thì nướng lại thẳng từ tủ đông; cookie, biscotti trong hũ 45 ngày. Giữ số đã duyệt 27/12/2026: bánh ổ, bánh lạnh 3 ngày tủ mát, canelé 2 ngày.
- Anh Việt 02/01/2027: "không phải là máy tự điền mà là máy đề xuất ở phần này. Nếu như không có ai sửa thì lấy theo số của máy luôn. Máy thấy chung nhóm thì máy đề xuất điền giúp." Màn phải ghi rõ số nào do hệ thống đề xuất (Hướng dẫn chế biến, phiếu Đề xuất món mới).
- Một nguồn: `chuan_bao_quan.CHUAN`, ghi qua `an_toan_mon.ghi_mon` kèm dấu `chuan`. Món người đã tự chọn thì không ghi đè. Không đòi Bếp tra từng món nữa.
- Dị ứng theo công thức; thiếu dữ liệu thì báo dư, không bao giờ nói "không có". Số và nguồn: [chuan-bao-quan-banh.md](chuan-bao-quan-banh.md). Ca chốt `thu_chuan_bao_quan_1403` (khung và bench).

## Quảng cáo trên màn hình khách ở quầy (anh Việt 02/01/2027, v1407)
- Nguyên văn: "phải quảng cáo những món gì đang bán chứ, đang có tồn chẳng hạn". Món lên màn khách phải là món chính quầy đó đang có: bánh còn hàng theo Kiểm bánh, đồ uống đang bật trên menu. Một nguồn: `kiem_kho.con_tren_quay_web`, cùng danh sách tab Tại quầy trên web. Không lấy thẳng từ danh mục món.
- Bánh mùa nhận đặt trước và hình Marketing tự đặt ở thẻ Banner vẫn chạy.
## Khách gọi món, gọi nhân viên tại bàn không vào nhóm Zalo (anh Việt 02/01/2027, v1408)
- Anh chọn "Tắt hẳn ngay bây giờ" cho hai tin Khách gọi món tại bàn qua QR và Khách cần trợ giúp tại bàn. Không nhóm Zalo nào nhận, kể cả khi chờ lâu.
- Thay bằng: điện thoại người đang trong ca báo ngay, quá 3 phút chưa ai nhận thì báo lại một lần; máy quầy vẫn reo; chuông trong app giữ một dòng.
- Một nguồn: `bao_ban.py`. Ca chốt `thu_bao_ban_1405` (khung, bench).

## Khách điền form quảng cáo (anh Việt 02/01/2027, v1411)

- Anh Việt chọn "Vào thẳng Madeleine": nằm chung Chưa trả lời, nhãn Form quảng cáo, có số để Sales bấm gọi. Khách đã có chat thì nối vào chat cũ.
- Cách hiểu của người làm, sửa được: chat cũ hết giờ nhắn thì thành dòng gọi điện; khách điền xong nhắn luôn thì không dựng dòng thứ hai; trợ lý không đọc, máy không tự gửi gì cho khách form. Phiếu đã nằm trong chat Facebook, Instagram cũng vậy: Sales thấy, trợ lý chỉ đọc tin khách nhắn.
- 02/01/2027 14:31, anh Việt hỏi "không được lên nhắn tin hả em, chỉ có gọi điện hả?". Facebook không cho nhắn trước người chỉ điền form, nên thêm nút Nhắn Zalo mở khung chat Zalo theo số khách.
- Cách hiểu của người làm, sửa được: khách điền form trước, nhắn tin kèm số sau thì phiếu form chuyển sang chat đó. Một số nằm ở hai chat chưa chung hồ sơ thì không tự ghép.

## Thông tin lương, thưởng chỉ kế toán trưởng và giám đốc xem (anh Việt 02/01/2027, v1418)

- Nguyên văn: "Phần này đã chốt là sẽ vào ở trong phân hệ nhân sự và phải khóa lại để chỉ có mỗi kế toán và giám đốc thôi. Đây là những thông tin lương rất là nhạy cảm, tại sao em lại vẫn đưa vào trong phần thanh toán nội bộ."
- Phiếu thưởng xem và lập ở Nhân sự, Biến động nhân sự. Không hiện ở Thanh toán nội bộ với bất kỳ ai: danh sách, số đếm, tổng tiền, tìm kiếm, Excel.
- Cách hiểu của người làm, sửa được: "kế toán" là kế toán trưởng (vai AP Kiểm soát (FIN)), không gồm kế toán giá thành. Mua hàng, quản lý cửa hàng không xem.
- Cùng luật: phiếu hoa hồng, hoa hồng giới thiệu, tệp tính lương. Chính người nhận vẫn xem phiếu của mình. Quản lý trực tiếp vẫn chấm điểm KPI nhưng không thấy tiền.
- Phiếu chi có khoản lương, thưởng do nhân viên lập: chỉ người lập, kế toán trưởng, giám đốc thấy. Bước Mua hàng duyệt chuyển cho giám đốc, không dừng luồng chi. Tin nhắn không mang nội dung hay số tiền.
- Hàm nào đọc phiếu chi, phiếu KPI cũng phải lọc qua `luong_kin.py`, nguồn duy nhất. Ca chốt `thu_luong_kin_1418` (khung quét mọi hàm đọc, bench thử từng vai).

## Máy lo giấy tờ nhập kho, Kho đếm một lần (anh Việt chọn trên thẻ 02/01/2027, v1420)
- Nguyên văn câu hỏi: "thế phải làm sao để máy thay?". Chọn "Máy lo giấy tờ, Kho đếm một lần", KHÔNG chọn máy tự nhập kho khi giấy tờ khớp.
- Phiếu nhập nháp Thu mua lập sẵn là hàng chưa về, không tính là việc của Kho và không che đơn trễ hẹn. Chỉ tính khi có hoá đơn đúng món, ảnh phiếu giao, hoặc phiếu lập lúc hàng tới. Một nguồn `hang_ve.phan_loai`, mọi màn và tin hỏi hàm này.
- Số trên hoá đơn chỉ điền sẵn. Người đếm luôn là người bấm ghi sổ. Hàng cân không điền.
- Thu mua xác nhận đơn phần giao dư ở nút nào cũng là duyệt, máy nhập kho luôn, đúng một lần (`nhan_du.khi_xac_nhan_don`).
- Phiếu chuyển về kho phải bấm Đã nhận, quá 48 giờ không ai báo thiếu thì máy đóng việc (`nhan_dieu_chuyen.tu_dong`). Không ghi số thực nhận, không đụng sổ kho, khai lệch sau đó vẫn được.
- Tin cần đếm và đơn mua trễ hẹn chỉ ở app, không vào nhóm Zalo.
- 02/01/2027 22:54, anh Việt xem tin nhắc đếm phiếu chuyển và phiếu kiểm kê chờ duyệt ở nhóm Đặt hàng: "Các thông báo này hình như là sai hết đúng không em?". Hai loại tin này chỉ ở app: phiếu chuyển báo người giữ kho nhận (7 giờ tới 21 giờ), kiểm kê báo ở chuông và Việc cần làm. Phiếu cửa hàng lập tay: xem mục Phiếu kiểm kê hàng ngày, v1421.
- Ca chốt `thu_may_lo_nhap_kho_1385` (khung và bench).
