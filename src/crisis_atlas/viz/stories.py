"""Hai User Story (nguyên văn theo yêu cầu của người làm đồ án), lý do chọn nhóm biểu đồ, thuộc tính tiền chú ý và nguyên lý Gestalt.

Nguồn duy nhất cho trang "User Stories & wireframe" (hạng mục 7), trang "Đáp ứng User Stories" (hạng mục 8) và các test.
Mọi mô tả "ở đâu trong app" phải đúng với code; test kiểm các ảnh minh họa có tồn tại.
"""

from __future__ import annotations

# Nguyên văn, không sửa chữ.
USER_STORIES = {
    "US1": {
        "level": "cấp chiến lược",
        "role": "giám đốc rủi ro của một quỹ đầu tư vào thị trường mới nổi",
        "text": ("Là giám đốc rủi ro của một quỹ đầu tư vào thị trường mới nổi, tôi muốn xem ngoại lực toàn cầu đang tích tụ ở đâu "
                 "và nước nào phơi nhiễm nhiều nhất để quyết định giảm tỷ trọng ở những thị trường dễ tổn thương trước khi áp lực bùng phát."),
        "modules": "Module 1, Module 2, bản đồ",
    },
    "US2": {
        "level": "cấp chuyên viên",
        "role": "chuyên viên phân tích rủi ro quốc gia",
        "text": ("Là chuyên viên phân tích rủi ro quốc gia, tôi muốn so sánh trạng thái hiện tại của một nước với các giai đoạn lịch sử "
                 "tương tự và xem chúng đã kết thúc ra sao để viết báo cáo cảnh báo có căn cứ."),
        "modules": "Module 3, Module 4, Module 5",
    },
}

CHOICE_COLUMNS = ["Câu hỏi của người dùng", "Dữ liệu", "Nhóm biểu đồ", "Biểu đồ trong app", "Vì sao (kênh thị giác, nguyên tắc)"]

CHART_CHOICES = {
    "US1": [
        ("Ngoại lực toàn cầu tích tụ khi nào?", "5 lực × 360 tháng (khoảng, tỉ lệ)", "Xu hướng theo thời gian, nhiều chuỗi cùng lúc",
         "Module 1: heatmap lực × tháng",
         "5 đường × 360 tháng chồng nhau thì rối; heatmap để màu mang giá trị nên thấy ngay lúc nhiều lực cùng cam (xem trang Before/After)."),
        ("Nước nào phơi nhiễm nhiều nhất, qua kênh nào?", "12 nước (định danh) × tháng × 5 kênh", "So sánh theo hạng mục, theo thời gian",
         "Module 2: heatmap nước × tháng, mỗi kênh một tab; bảng 3 nước đầu",
         "Mỗi nước một hàng, chung một thang màu: so sánh bằng vị trí và màu. Bảng cho con số xếp hạng chính xác."),
        ("Áp lực nằm ở đâu trên thế giới?", "Mã ISO-3 (không gian) × giá trị tại một tháng", "Không gian (choropleth)",
         "Bản đồ dưới Module 2, bấm nước để chọn",
         "Bản đồ cho thấy cụm địa lý (ví dụ nhiều nước châu Á cùng khởi phát 1997); chọn nước ở bản đồ làm sáng hàng ở heatmap."),
        ("Áp lực bùng phát khi nào, để quyết định trước?", "Sự kiện khởi phát 3σ trên trục thời gian", "Chú thích sự kiện lên biểu đồ chính",
         "Chấm trắng viền đen ở tháng khởi phát; viền chấm quanh các làn sóng",
         "Gắn sự kiện vào đúng ô thời gian để mắt so ngoại lực trước, trong và sau khởi phát mà không phải chuyển sang biểu đồ khác."),
    ],
    "US2": [
        ("Trạng thái hiện tại của một nước so với lịch sử?", "12 nước × 360 tháng, nhiều biến thu về 2 chiều", "Phân tán (quan hệ, khoảng cách)",
         "Module 3: bản đồ trạng thái PCA, quỹ đạo của nước đang chọn",
         "Khoảng cách trên bản đồ = mức giống nhau; màu và marker theo pha. Có ghi phương sai giữ lại và độ tin cậy vì PCA 2 chiều làm méo khoảng cách."),
        ("Giai đoạn lịch sử nào giống nhất, kết cục ra sao?", "5 giai đoạn gần nhất (định danh, thời gian) + kết cục", "Bảng xếp hạng",
         "Module 5: tab Giai đoạn tương tự",
         "Cần đọc từng giai đoạn và kết cục có/không: bảng cho giá trị chính xác, 5 hàng đủ ít để đọc hết."),
        ("Các làn sóng khủng hoảng kết thúc giống hay khác nhau?", "Chuỗi theo thời gian sự kiện (−24 đến +12 tháng)", "So sánh nhiều chuỗi cùng thang",
         "Module 4: small multiples, mỗi làn sóng một ô",
         "Cùng trục, cùng bố cục nên mắt so hình dạng ngay (Munzner: small multiples); ô ít đợt được cảnh báo là chưa đủ để nói mẫu hình."),
        ("Tin kết quả tới đâu khi viết báo cáo?", "Ước lượng kèm khoảng, phân phối", "Bất định và phân phối",
         "Lift qua k ở Module 3; forest plot; phân phối EMP và Lift",
         "Thanh sai số và khoảng tin cậy cho biết chỗ nào chưa vững: khoảng chứa 0 nghĩa là chưa thấy khác biệt đáng tin."),
    ],
}

PREATTENTIVE_COLUMNS = ["Thuộc tính", "Dùng ở đâu trong app", "Để kéo mắt tới"]
PREATTENTIVE = [
    ("Màu (sắc độ)", "Module 1, 2, bản đồ: thang xanh dương – cam quanh một điểm giữa gần trắng", "khối cam = ngoại lực cao hơn bình thường"),
    ("Cường độ (độ đậm)", "Heatmap và bản đồ: ô càng đậm thì |z| càng lớn; z gần 0 gần như không có mực", "những ô cực đoan trong một biểu đồ 12 × 360 ô"),
    ("Hình dạng (marker)", "Module 3: tròn (bình thường), tam giác (tiền khủng hoảng), chữ x (khủng hoảng), vuông (hậu khủng hoảng)", "pha khủng hoảng, kể cả khi in trắng đen"),
    ("Độ dày viền, vòng bao", "Bản đồ: viền đỏ sẫm dày = nước khởi phát trong tháng; viền xanh = nước đang chọn", "nước cần chú ý trong tháng đang xem"),
    ("Vị trí so với mốc", "Forest plot: vạch đỏ sẫm ở 0; hình thoi rỗng là khoảng sát 0", "khoảng nào chứa 0, khoảng nào không"),
    ("Kích cỡ", "Module 3: quỹ đạo có chấm to dần và đậm dần về tháng hiện tại", "hướng đi và độ gần với hiện tại"),
]

GESTALT_COLUMNS = ["Nguyên lý", "Dùng ở đâu trong app", "Tác dụng"]
GESTALT = [
    ("Gần (proximity)", "Module 4 và hàng ngoại lực của Blind Replay: tên kênh ghi ngay ở đầu cuối đường", "không phải nhìn qua lại giữa chú giải và đường"),
    ("Tương đồng (similarity)", "Cùng màu và kiểu nét = cùng một kênh ở mọi ô small multiples; cùng marker = cùng pha ở mọi module", "nhận ra cùng một thứ ở nhiều nơi"),
    ("Bao quanh (enclosure)", "Viền chấm quanh các làn sóng ở Module 1 và 2; hộp tứ phân vị ở biểu đồ phân phối", "nhóm các tháng thuộc cùng một làn sóng"),
    ("Liên tục (continuity)", "Đường chuỗi thời gian; quỹ đạo có đuôi mờ dần ở Module 3", "mắt đi theo đường qua thời gian"),
    ("Nền – hình (figure–ground)", "Bản đồ: nước ngoài 12 nước xám rất nhạt, 12 nước tô màu", "12 nước nổi lên khỏi nền địa lý"),
]

# Ảnh minh họa: tên file trong reports/figures (do scripts/make_gestalt_crops.py cắt từ ảnh chụp app)
EXAMPLE_IMAGES = {
    "color_intensity": ("item7_ex_color_intensity.png", "Màu và cường độ: khối cam của Module 1 nổi lên trên nền gần trắng"),
    "outline_figure_ground": ("item7_ex_outline_figure_ground.png", "Viền dày và nền–hình: 6 nước khởi phát 10/2008 có viền đỏ sẫm, 12 nước nổi trên nền xám"),
    "shape_similarity": ("item7_ex_shape_similarity.png", "Hình dạng và tương đồng: bốn pha khác nhau về marker và màu, giống nhau ở mọi module"),
    "proximity": ("item7_ex_proximity.png", "Gần: tên kênh ghi ngay ở đầu đường, cùng màu với đường"),
    "enclosure": ("item7_ex_enclosure.png", "Bao quanh: viền chấm quanh các làn sóng khủng hoảng"),
    "continuity": ("item7_ex_continuity.png", "Liên tục: mắt đi theo từng đường chuỗi thời gian"),
}

WIREFRAMES = {
    "US1": ("wireframe_us1.png", "Wireframe US1: đọc từ trên xuống (1 → 4). Bấm một nước ở bản đồ thì hàng của nước đó sáng lên ở Module 2."),
    "US2": ("wireframe_us2.png", "Wireframe US2: chọn nước và tháng (1), đối chiếu trạng thái với lịch sử (2, 3), đọc các giai đoạn tương tự (4), so các làn sóng (5), rồi tự phán đoán và mở kết quả (6)."),
}

# ---------------------------------------------------------------- hạng mục 8: kịch bản theo vai
# Đứng ở vai người dùng: việc họ cần làm, các bước trong app, đầu ra, và điều họ vẫn không làm được.
# Số liệu của kịch bản không viết ở đây: trang 11 tính từ dữ liệu (crisis_atlas.analysis.role_scenarios), có test.
ROLE_SCENARIOS = {
    "US1": {
        "job": "Quyết định giảm tỷ trọng ở thị trường dễ tổn thương **trước khi** áp lực bùng phát, nên chỉ được dùng những gì "
               "đã biết ở tháng ra quyết định.",
        "steps": [
            "Thanh bên: chọn chế độ **Blind Replay**, kéo \"Đến tháng\" về tháng ra quyết định. Module 1 và 2 không còn hiện tháng nào "
            "sau đó, và chuẩn hóa đóng băng đến hết 2005.",
            "Module 1: lực toàn cầu nào đang tích tụ (ví dụ lãi suất Fed tăng liên tục trong 12 tháng).",
            "Module 2: tab của kênh tương ứng cho thấy nước nào hứng lực đó nặng nhất. **Danh sách theo dõi** dưới bản đồ gộp "
            "5 kênh: nước nào nằm trong 3 nước đầu ở nhiều kênh nhất trong 12 tháng gần đây.",
            "Bản đồ: xem các nước đó nằm ở đâu, có cùng khu vực không.",
            "Với từng nước trong danh sách: mở Module 3 hoặc Blind Replay để xem trạng thái trong nước (đó là việc của US2).",
        ],
        "output": "Một danh sách ngắn các nước cần xem kỹ, kèm kênh gây áp lực (Fed, USD, VIX, dầu, địa chính trị).",
        "cannot": [
            "Không cho xác suất khủng hoảng và không dự báo: danh sách xếp theo áp lực đang có, không theo khả năng đổ vỡ.",
            "Không có dữ liệu danh mục của quỹ (tỷ trọng, thanh khoản), nên không nói được giảm bao nhiêu.",
            "Kênh địa chính trị không nhân với phơi nhiễm, nên một nước có căng thẳng lớn (Hàn Quốc) có thể đứng đầu dù nền kinh tế vững.",
            "Biến năm (nợ ngắn hạn, mở cửa vốn) trễ 12–18 tháng; proxy nợ ngắn hạn yếu ở Argentina, Thái Lan và Nam Phi.",
        ],
        "level": "Đủ ở bước nhận diện (lực nào, nước nào, qua kênh nào, không dùng tương lai). Một phần ở bước quyết định: "
                 "app thu hẹp danh sách, còn quyết định cần thêm dữ liệu của quỹ và đánh giá trong nước của từng nước.",
    },
    "US2": {
        "job": "Với một nước ở một tháng, so trạng thái hiện tại với các giai đoạn lịch sử tương tự, xem chúng kết thúc ra sao, rồi viết "
               "**báo cáo cảnh báo có căn cứ**. Chỉ được dùng những gì đã biết ở tháng đó.",
        "steps": [
            "Nhận danh sách nước từ US1 (danh sách theo dõi ở Module 2), xem từng nước một.",
            "Blind Replay (chế độ tự do): chọn nước và tháng. Tab \"Chuỗi thời gian\": tỷ giá, dự trữ, EMP so với ngưỡng, 5 kênh ngoại lực.",
            "Tab \"Bản đồ trạng thái\": nước đang ở vùng nào so với các tháng tiền khủng hoảng trong quá khứ; số Neighborhood Lift kèm dải qua k.",
            "Tab \"Giai đoạn tương tự\": 5 giai đoạn gần nhất đã biết kết cục, mỗi giai đoạn có khởi phát hay không, sau bao lâu, "
            "và áp lực lên cao tới đâu so với ngưỡng.",
            "Module 3 (chế độ Blind Replay) để xem quỹ đạo dài hơn. Module 4 để so với hình dạng các làn sóng trước; Module 4 "
            "vẽ mọi làn sóng 1995–2024 nên chuyên viên phải tự bỏ qua các làn sóng sau tháng đang xem.",
            "Bấm \"Tải ghi chú bằng chứng\": một trang Markdown có Lift, 5 giai đoạn tương tự và kết cục, kèm giới hạn, để đưa vào báo cáo.",
        ],
        "output": "Một ghi chú bằng chứng cho từng nước: vùng lân cận trong quá khứ có nhiều tháng tiền khủng hoảng không (Lift), "
                  "các giai đoạn giống nhất đã kết thúc ra sao, và các giới hạn phải nêu.",
        "cannot": [
            "Bằng chứng yếu trên toàn mẫu: Lift của tháng tiền khủng hoảng gần như bằng tháng bình thường. Lift cao đáng xem kỹ, "
            "nhưng Lift thấp không có nghĩa là an toàn (Thổ Nhĩ Kỳ 2018 ở dưới).",
            "Lift thường bằng 0 khi vùng lân cận không có tháng tiền khủng hoảng nào: chỉ có 32 đợt 3σ trong 12 nước.",
            "Không giải thích nguyên nhân: app cho biết \"giống giai đoạn nào\", không cho biết vì sao (ví dụ chính sách trong nước).",
            "Pseudo-real-time: không có dữ liệu theo phiên bản công bố; biến năm trễ 12–18 tháng.",
        ],
        "level": "Đủ ở bước so sánh và xem kết cục (không dùng tương lai, có ghi chú để đưa vào báo cáo). Một phần ở bước \"có căn cứ\": "
                 "căn cứ mang tính mô tả và yếu, nên báo cáo phải nêu rõ giới hạn.",
    },
}

# ---------------------------------------------------------------- hạng mục 8: đáp ứng User Stories
EVAL_COLUMNS = ["Tiêu chí (từ câu chữ của story)", "Module đáp ứng", "Mức đáp ứng", "Bằng chứng"]
LEVELS = ["Đủ", "Một phần", "Chưa đạt", "Chưa đánh giá"]

EVALUATION = {
    "US1": [
        ("Thấy ngoại lực toàn cầu tích tụ khi nào", "Module 1", "Đủ",
         "Thay đổi 12 tháng làm các đợt Fed thắt chặt 2004–06, 2017–18, 2022 hiện thành khối liền (ảnh item1_m1_light.jpg)."),
        ("Biết nước nào phơi nhiễm nhiều nhất, qua kênh nào", "Module 2 (một tab mỗi kênh, bảng 3 nước), bản đồ", "Đủ",
         "Tháng 10/2008 bản đồ viền đỏ sẫm đúng 6 nước khởi phát; tab VIX tô đậm các nước mở cửa vốn (ảnh item6_map_2008-10_light.jpg)."),
        ("Quyết định trước khi áp lực bùng phát", "Module 1, 2 ở chế độ Blind Replay; danh sách theo dõi", "Một phần",
         "Module 1, 2 đứng được ở một tháng, không dùng tương lai; danh sách theo dõi thu hẹp các nước cần xem (kịch bản theo vai ở trên). "
         "Nhưng đồ án chỉ mô tả, không dự báo: ở chế độ blind mọi khoảng tin cậy của C − B và D − B đều chứa 0 (ảnh item5_forest_dark.jpg)."),
        ("Đọc ra đúng và nhanh (nhiệm vụ US1 trong user study)", "Module 2 và bản đồ so với baseline 12 đường", "Đủ",
         "3 người không chuyên: số nước đúng trung bình 2,83/3 trên ATLAS so với 2,00/3 trên baseline; thời gian trung vị 20 so với 27 giây. "
         "Người tham gia chỉ cần nhìn ô đỏ hoặc cao nhất (docs/ket_qua_user_study.md)."),
    ],
    "US2": [
        ("So sánh trạng thái hiện tại với các giai đoạn tương tự", "Module 3, bảng Giai đoạn tương tự (Module 5)", "Đủ",
         "Bản đồ PCA giữ 35% phương sai (độ tin cậy 0,79) nên khoảng cách và Lift tính trên không gian gốc; bảng chỉ lấy giai đoạn đã biết kết cục."),
        ("Xem các giai đoạn đó kết thúc ra sao", "Module 5 (kết cục, sau bao lâu, áp lực cao nhất), Module 4", "Đủ",
         "Bảng giai đoạn tương tự có khởi phát hay không, sau bao lâu và EMP cao nhất so với ngưỡng trong 12 tháng sau. "
         "Module 4: mỗi làn sóng một ô từ −24 đến +12 tháng; ô chỉ có 1–2 đợt được cảnh báo là chưa đủ để nói mẫu hình."),
        ("Viết báo cáo cảnh báo có căn cứ", "Ghi chú bằng chứng (Blind Replay), Lift qua k, forest plot, phân phối", "Một phần",
         "Có ghi chú bằng chứng để đưa vào báo cáo (kịch bản theo vai ở trên). Nhưng Lift tháng tiền khủng hoảng gần như trùng tháng "
         "bình thường (chênh B −0,26, C +0,15, D +0,01): căn cứ mang tính mô tả, không phải xác suất."),
        ("Phán đoán bất ổn đúng hơn (nhiệm vụ US2 trong user study)", "Blind Replay so với baseline", "Chưa đạt",
         "3 người không chuyên: đúng 0,33 trên ATLAS so với 0,75 trên baseline; tách theo bộ câu hỏi, baseline vẫn bằng hoặc cao hơn "
         "(S1: 0,75 so với 1,00; S2: 0,12 so với 0,25). Người tham gia đọc đúng rằng căn cứ lịch sử yếu và khủng hoảng có thể ập đến "
         "không báo trước, nhưng tab bản đồ trạng thái và giai đoạn tương tự không giúp họ quyết định. Chưa thử với chuyên gia."),
    ],
}
EVIDENCE_IMAGES = {
    "US1": [("item1_m1_light.jpg", "Module 1: tích tụ ngoại lực"), ("item6_map_2008-10_light.jpg", "Bản đồ 10/2008: 6 nước khởi phát")],
    "US2": [("item5_m3_lift_k_light.jpg", "Module 3: Lift kèm khoảng qua k"), ("item2_m4_labels_light.jpg", "Module 4: các làn sóng")],
}
