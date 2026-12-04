# Ablation: không gian nào lộ ra cấu trúc khủng hoảng?

B = nội tại (V, R); C = ngoại lực hiệu dụng; D = C + B; G = lực toàn cầu thô, báo cáo riêng. Lift tính trên không gian gốc, trung bình qua k = 10, 20, 30, 50; hiệu = Lift tháng pre − Lift tháng normal. **Đây là số liệu mô tả trong mẫu, không phải dự báo.**

Hai quy tắc loại láng giềng cùng làn sóng được báo cáo song song: **onset** (chính, chốt 2026-12-05) gán cho mỗi tháng làn sóng của đợt khởi phát kế tiếp (chế độ blind: tháng truy vấn dùng làn sóng theo lịch, vì khởi phát kế tiếp của nó là tương lai) và **calendar** (độ nhạy) chỉ dùng làn sóng theo lịch của tháng.

## Tóm tắt: hiệu (Lift pre − Lift normal), 3σ, theo hai quy tắc

| chế độ     | quy tắc   |      B |     C |     D |   D − B |   C − B |
|:-----------|:----------|-------:|------:|------:|--------:|--------:|
| historical | onset     | -0.264 | 0.149 | 0.01  |   0.274 |   0.413 |
| historical | calendar  | -0.05  | 0.238 | 0.171 |   0.221 |   0.287 |
| blind      | onset     |  0.159 | 0.261 | 0.337 |   0.178 |   0.102 |
| blind      | calendar  |  0.157 | 0.256 | 0.332 |   0.175 |   0.099 |

# Bảng B/C/D · quy tắc chính: làn sóng của đợt khởi phát kế tiếp (onset)

## historical · 3σ (chính) · onset

| không gian   | Lift tại tháng pre (khoảng qua k)   |   Lift tại tháng normal |   hiệu |   AUC mô tả |   n_pre |   n_normal |
|:-------------|:------------------------------------|------------------------:|-------:|------------:|--------:|-----------:|
| B            | 0.78 (0.70–0.87)                    |                   1.04  | -0.264 |       0.474 |     350 |       3566 |
| C            | 1.04 (0.98–1.08)                    |                   0.889 |  0.149 |       0.557 |     350 |       3566 |
| D            | 0.96 (0.89–0.99)                    |                   0.948 |  0.01  |       0.536 |     350 |       3566 |
| G            | 0.83 (0.65–0.96)                    |                   0.81  |  0.024 |       0.517 |     350 |       3566 |

## historical · 2σ (độ nhạy) · onset

| không gian   | Lift tại tháng pre (khoảng qua k)   |   Lift tại tháng normal |   hiệu |   AUC mô tả |   n_pre |   n_normal |
|:-------------|:------------------------------------|------------------------:|-------:|------------:|--------:|-----------:|
| B            | 1.06 (1.02–1.08)                    |                   0.909 |  0.147 |       0.531 |     668 |       2952 |
| C            | 1.06 (1.01–1.13)                    |                   0.871 |  0.192 |       0.581 |     668 |       2952 |
| D            | 1.01 (0.97–1.04)                    |                   0.839 |  0.168 |       0.547 |     668 |       2952 |
| G            | 0.91 (0.86–0.93)                    |                   0.865 |  0.04  |       0.524 |     668 |       2952 |

## blind · 3σ (chính) · onset

| không gian   | Lift tại tháng pre (khoảng qua k)   |   Lift tại tháng normal |   hiệu |   AUC mô tả |   n_pre |   n_normal |
|:-------------|:------------------------------------|------------------------:|-------:|------------:|--------:|-----------:|
| B            | 0.79 (0.66–0.90)                    |                   0.631 |  0.159 |       0.519 |     210 |       2240 |
| C            | 1.00 (0.95–1.05)                    |                   0.742 |  0.261 |       0.599 |     210 |       2240 |
| D            | 1.03 (1.00–1.06)                    |                   0.693 |  0.337 |       0.587 |     210 |       2240 |
| G            | 1.11 (1.03–1.31)                    |                   0.932 |  0.182 |       0.578 |     210 |       2240 |

## blind · 2σ (độ nhạy) · onset

| không gian   | Lift tại tháng pre (khoảng qua k)   |   Lift tại tháng normal |   hiệu |   AUC mô tả |   n_pre |   n_normal |
|:-------------|:------------------------------------|------------------------:|-------:|------------:|--------:|-----------:|
| B            | 0.79 (0.76–0.84)                    |                   0.74  |  0.053 |       0.486 |     408 |       1853 |
| C            | 0.90 (0.87–0.97)                    |                   0.682 |  0.222 |       0.599 |     408 |       1853 |
| D            | 0.93 (0.90–0.97)                    |                   0.698 |  0.232 |       0.571 |     408 |       1853 |
| G            | 0.99 (0.95–1.05)                    |                   0.913 |  0.075 |       0.539 |     408 |       1853 |

## historical · 3σ · biến thể nghiêm (loại mọi nước trong ±6 tháng) · onset

| không gian   | Lift tại tháng pre (khoảng qua k)   |   Lift tại tháng normal |   hiệu |   AUC mô tả |   n_pre |   n_normal |
|:-------------|:------------------------------------|------------------------:|-------:|------------:|--------:|-----------:|
| B            | 0.78 (0.70–0.87)                    |                   1.079 | -0.304 |       0.469 |     350 |       3566 |
| C            | 1.10 (1.03–1.16)                    |                   0.922 |  0.179 |       0.561 |     350 |       3566 |
| D            | 0.97 (0.90–1.00)                    |                   0.986 | -0.019 |       0.527 |     350 |       3566 |
| G            | 1.08 (1.04–1.11)                    |                   0.985 |  0.093 |       0.541 |     350 |       3566 |
Ở chế độ blind biến thể này trùng với bản thường vì láng giềng đã phải cách ít nhất 12 tháng.

## Độ nhạy: bỏ tỷ giá và dự trữ theo tháng khỏi nhóm R · historical · 3σ · onset

| không gian   | Lift tại tháng pre (khoảng qua k)   |   Lift tại tháng normal |   hiệu |   AUC mô tả |   n_pre |   n_normal |
|:-------------|:------------------------------------|------------------------:|-------:|------------:|--------:|-----------:|
| B            | 0.78 (0.70–0.87)                    |                   1.04  | -0.264 |       0.474 |     350 |       3566 |
| D            | 0.96 (0.89–0.99)                    |                   0.948 |  0.01  |       0.536 |     350 |       3566 |
| B_nofx       | 0.85 (0.67–1.07)                    |                   0.983 | -0.138 |       0.484 |     350 |       3566 |
| D_nofx       | 0.90 (0.80–0.97)                    |                   0.937 | -0.039 |       0.537 |     350 |       3566 |

## Độ nhạy: bỏ tỷ giá và dự trữ theo tháng khỏi nhóm R · blind · 3σ · onset

| không gian   | Lift tại tháng pre (khoảng qua k)   |   Lift tại tháng normal |   hiệu |   AUC mô tả |   n_pre |   n_normal |
|:-------------|:------------------------------------|------------------------:|-------:|------------:|--------:|-----------:|
| B            | 0.79 (0.66–0.90)                    |                   0.631 |  0.159 |       0.519 |     210 |       2240 |
| D            | 1.03 (1.00–1.06)                    |                   0.693 |  0.337 |       0.587 |     210 |       2240 |
| B_nofx       | 0.83 (0.71–0.89)                    |                   0.627 |  0.202 |       0.535 |     210 |       2240 |
| D_nofx       | 1.04 (1.01–1.07)                    |                   0.719 |  0.325 |       0.592 |     210 |       2240 |

## Theo làn sóng của đợt kế tiếp · hiệu (pre − normal) · historical · 3σ · onset

| wave   |     B |     C |     D |   n_pre (tháng) | D > B?   |
|:-------|------:|------:|------:|----------------:|:---------|
| 1997   | -0.49 | -0.08 |  0.01 |              72 | có       |
| 2008   | -0.55 |  0.14 | -0.56 |              79 | không    |
| 2013   |  0.09 |  0.32 | -0.41 |               6 | không    |
| 2018   |  0.58 |  0.16 |  1.12 |              24 | có       |
| 2020   | -0.91 | -0.34 | -0.79 |              12 | có       |
| 2022   |  0.37 |  0.7  | -0.24 |              12 | không    |
| none   | -0.15 |  0.25 |  0.24 |             145 | có       |

D hơn B ở 4/7 làn sóng; D hơn C ở 2/7.

## Theo làn sóng của đợt kế tiếp · hiệu (pre − normal) · blind · 3σ · onset

| wave   |     B |     C |     D |   n_pre (tháng) | D > B?   |
|:-------|------:|------:|------:|----------------:|:---------|
| 2008   |  0.08 |  0.08 |  0.11 |              79 | có       |
| 2013   | -0.54 |  0.99 |  1.05 |               6 | có       |
| 2018   |  1.1  |  0.13 |  1.71 |              24 | có       |
| 2020   | -0.52 | -0.27 | -0.45 |              12 | có       |
| 2022   | -0.13 |  1.07 | -0.14 |              12 | không    |
| none   |  0.15 |  0.38 |  0.28 |              77 | có       |

D hơn B ở 5/6 làn sóng; D hơn C ở 3/6.

## Bootstrap theo cụm, ghép đôi giữa hai không gian (3σ) · onset

Cụm theo đợt coi các nước cùng làn sóng là độc lập nên khoảng quá hẹp (lạc quan). Cụm theo làn sóng thận trọng hơn nhưng có ít cụm. Khoảng chứa 0 nghĩa là chưa thấy khác biệt đáng tin.

| mode       | cluster      | pair            |   diff_point | khoảng 95%    |   share_positive |   n_clusters_pre |
|:-----------|:-------------|:----------------|-------------:|:--------------|-----------------:|-----------------:|
| historical | ep_cluster   | D − B           |        0.274 | [0.03, 0.54]  |            0.983 |               31 |
| historical | ep_cluster   | D − C           |       -0.139 | [-0.43, 0.20] |            0.182 |               31 |
| historical | ep_cluster   | C − B           |        0.413 | [0.07, 0.74]  |            0.992 |               31 |
| historical | ep_cluster   | D_nofx − B_nofx |        0.099 | [-0.45, 0.57] |            0.688 |               31 |
| historical | wave_cluster | D − B           |        0.274 | [0.00, 0.55]  |            0.978 |               19 |
| historical | wave_cluster | D − C           |       -0.139 | [-0.47, 0.23] |            0.242 |               19 |
| historical | wave_cluster | C − B           |        0.413 | [0.09, 0.70]  |            0.991 |               19 |
| historical | wave_cluster | D_nofx − B_nofx |        0.099 | [-0.36, 0.58] |            0.658 |               19 |
| blind      | ep_cluster   | D − B           |        0.178 | [-0.08, 0.45] |            0.912 |               19 |
| blind      | ep_cluster   | D − C           |        0.076 | [-0.36, 0.61] |            0.584 |               19 |
| blind      | ep_cluster   | C − B           |        0.102 | [-0.37, 0.55] |            0.678 |               19 |
| blind      | ep_cluster   | D_nofx − B_nofx |        0.123 | [-0.28, 0.49] |            0.767 |               19 |
| blind      | wave_cluster | D − B           |        0.178 | [-0.04, 0.49] |            0.946 |               12 |
| blind      | wave_cluster | D − C           |        0.076 | [-0.41, 0.60] |            0.605 |               12 |
| blind      | wave_cluster | C − B           |        0.102 | [-0.34, 0.64] |            0.69  |               12 |
| blind      | wave_cluster | D_nofx − B_nofx |        0.123 | [-0.45, 0.45] |            0.684 |               12 |

# Bảng B/C/D · độ nhạy: làn sóng theo lịch (calendar)

## historical · 3σ (chính) · calendar

| không gian   | Lift tại tháng pre (khoảng qua k)   |   Lift tại tháng normal |   hiệu |   AUC mô tả |   n_pre |   n_normal |
|:-------------|:------------------------------------|------------------------:|-------:|------------:|--------:|-----------:|
| B            | 1.00 (0.98–1.04)                    |                   1.048 | -0.05  |       0.515 |     350 |       3566 |
| C            | 1.14 (1.05–1.21)                    |                   0.899 |  0.238 |       0.586 |     350 |       3566 |
| D            | 1.13 (1.08–1.17)                    |                   0.958 |  0.171 |       0.565 |     350 |       3566 |
| G            | 1.26 (1.21–1.31)                    |                   0.832 |  0.427 |       0.593 |     350 |       3566 |

## historical · 2σ (độ nhạy) · calendar

| không gian   | Lift tại tháng pre (khoảng qua k)   |   Lift tại tháng normal |   hiệu |   AUC mô tả |   n_pre |   n_normal |
|:-------------|:------------------------------------|------------------------:|-------:|------------:|--------:|-----------:|
| B            | 1.11 (1.05–1.16)                    |                   0.916 |  0.197 |       0.547 |     668 |       2952 |
| C            | 1.11 (1.05–1.19)                    |                   0.878 |  0.231 |       0.599 |     668 |       2952 |
| D            | 1.06 (1.01–1.10)                    |                   0.844 |  0.214 |       0.562 |     668 |       2952 |
| G            | 1.11 (1.05–1.17)                    |                   0.878 |  0.232 |       0.592 |     668 |       2952 |

## blind · 3σ (chính) · calendar

| không gian   | Lift tại tháng pre (khoảng qua k)   |   Lift tại tháng normal |   hiệu |   AUC mô tả |   n_pre |   n_normal |
|:-------------|:------------------------------------|------------------------:|-------:|------------:|--------:|-----------:|
| B            | 0.79 (0.66–0.90)                    |                   0.633 |  0.157 |       0.518 |     210 |       2240 |
| C            | 1.00 (0.95–1.05)                    |                   0.746 |  0.256 |       0.598 |     210 |       2240 |
| D            | 1.03 (1.00–1.06)                    |                   0.697 |  0.332 |       0.586 |     210 |       2240 |
| G            | 1.12 (1.03–1.32)                    |                   0.936 |  0.181 |       0.578 |     210 |       2240 |

## blind · 2σ (độ nhạy) · calendar

| không gian   | Lift tại tháng pre (khoảng qua k)   |   Lift tại tháng normal |   hiệu |   AUC mô tả |   n_pre |   n_normal |
|:-------------|:------------------------------------|------------------------:|-------:|------------:|--------:|-----------:|
| B            | 0.79 (0.76–0.84)                    |                   0.743 |  0.05  |       0.485 |     408 |       1853 |
| C            | 0.91 (0.87–0.98)                    |                   0.687 |  0.223 |       0.6   |     408 |       1853 |
| D            | 0.93 (0.90–0.97)                    |                   0.705 |  0.227 |       0.57  |     408 |       1853 |
| G            | 0.99 (0.95–1.05)                    |                   0.916 |  0.073 |       0.537 |     408 |       1853 |

## historical · 3σ · biến thể nghiêm (loại mọi nước trong ±6 tháng) · calendar

| không gian   | Lift tại tháng pre (khoảng qua k)   |   Lift tại tháng normal |   hiệu |   AUC mô tả |   n_pre |   n_normal |
|:-------------|:------------------------------------|------------------------:|-------:|------------:|--------:|-----------:|
| B            | 0.89 (0.86–0.92)                    |                   1.084 | -0.197 |       0.492 |     350 |       3566 |
| C            | 1.11 (1.05–1.17)                    |                   0.93  |  0.184 |       0.564 |     350 |       3566 |
| D            | 1.03 (0.97–1.08)                    |                   0.992 |  0.041 |       0.54  |     350 |       3566 |
| G            | 1.12 (1.10–1.14)                    |                   0.996 |  0.123 |       0.549 |     350 |       3566 |
Ở chế độ blind biến thể này trùng với bản thường vì láng giềng đã phải cách ít nhất 12 tháng.

## Độ nhạy: bỏ tỷ giá và dự trữ theo tháng khỏi nhóm R · historical · 3σ · calendar

| không gian   | Lift tại tháng pre (khoảng qua k)   |   Lift tại tháng normal |   hiệu |   AUC mô tả |   n_pre |   n_normal |
|:-------------|:------------------------------------|------------------------:|-------:|------------:|--------:|-----------:|
| B            | 1.00 (0.98–1.04)                    |                   1.048 | -0.05  |       0.515 |     350 |       3566 |
| D            | 1.13 (1.08–1.17)                    |                   0.958 |  0.171 |       0.565 |     350 |       3566 |
| B_nofx       | 0.99 (0.80–1.23)                    |                   0.989 |  0.001 |       0.506 |     350 |       3566 |
| D_nofx       | 0.96 (0.82–1.06)                    |                   0.946 |  0.014 |       0.55  |     350 |       3566 |

## Độ nhạy: bỏ tỷ giá và dự trữ theo tháng khỏi nhóm R · blind · 3σ · calendar

| không gian   | Lift tại tháng pre (khoảng qua k)   |   Lift tại tháng normal |   hiệu |   AUC mô tả |   n_pre |   n_normal |
|:-------------|:------------------------------------|------------------------:|-------:|------------:|--------:|-----------:|
| B            | 0.79 (0.66–0.90)                    |                   0.633 |  0.157 |       0.518 |     210 |       2240 |
| D            | 1.03 (1.00–1.06)                    |                   0.697 |  0.332 |       0.586 |     210 |       2240 |
| B_nofx       | 0.83 (0.71–0.89)                    |                   0.631 |  0.198 |       0.534 |     210 |       2240 |
| D_nofx       | 1.04 (1.01–1.07)                    |                   0.724 |  0.32  |       0.59  |     210 |       2240 |

## Theo làn sóng của đợt kế tiếp · hiệu (pre − normal) · historical · 3σ · calendar

| wave   |     B |     C |     D |   n_pre (tháng) | D > B?   |
|:-------|------:|------:|------:|----------------:|:---------|
| 1997   |  0.46 |  0.12 |  0.62 |              72 | có       |
| 2008   | -0.47 |  0.39 | -0.39 |              79 | có       |
| 2013   |  0.08 |  0.19 | -0.43 |               6 | không    |
| 2018   |  0.57 |  0.14 |  1.11 |              24 | có       |
| 2020   | -0.92 | -0.35 | -0.8  |              12 | có       |
| 2022   |  0.36 |  0.63 | -0.25 |              12 | không    |
| none   | -0.15 |  0.24 |  0.24 |             145 | có       |

D hơn B ở 5/7 làn sóng; D hơn C ở 2/7.

## Theo làn sóng của đợt kế tiếp · hiệu (pre − normal) · blind · 3σ · calendar

| wave   |     B |     C |     D |   n_pre (tháng) | D > B?   |
|:-------|------:|------:|------:|----------------:|:---------|
| 2008   |  0.08 |  0.08 |  0.11 |              79 | có       |
| 2013   | -0.54 |  0.99 |  1.04 |               6 | có       |
| 2018   |  1.09 |  0.13 |  1.7  |              24 | có       |
| 2020   | -0.52 | -0.27 | -0.46 |              12 | có       |
| 2022   | -0.14 |  1.07 | -0.14 |              12 | không    |
| none   |  0.15 |  0.38 |  0.28 |              77 | có       |

D hơn B ở 5/6 làn sóng; D hơn C ở 3/6.

## Bootstrap theo cụm, ghép đôi giữa hai không gian (3σ) · calendar

Cụm theo đợt coi các nước cùng làn sóng là độc lập nên khoảng quá hẹp (lạc quan). Cụm theo làn sóng thận trọng hơn nhưng có ít cụm. Khoảng chứa 0 nghĩa là chưa thấy khác biệt đáng tin.

| mode       | cluster      | pair            |   diff_point | khoảng 95%    |   share_positive |   n_clusters_pre |
|:-----------|:-------------|:----------------|-------------:|:--------------|-----------------:|-----------------:|
| historical | ep_cluster   | D − B           |        0.221 | [-0.05, 0.50] |            0.952 |               31 |
| historical | ep_cluster   | D − C           |       -0.066 | [-0.38, 0.29] |            0.336 |               31 |
| historical | ep_cluster   | C − B           |        0.287 | [-0.11, 0.65] |            0.925 |               31 |
| historical | ep_cluster   | D_nofx − B_nofx |        0.013 | [-0.55, 0.50] |            0.55  |               31 |
| historical | wave_cluster | D − B           |        0.221 | [-0.01, 0.48] |            0.973 |               19 |
| historical | wave_cluster | D − C           |       -0.066 | [-0.49, 0.35] |            0.4   |               19 |
| historical | wave_cluster | C − B           |        0.287 | [-0.13, 0.71] |            0.9   |               19 |
| historical | wave_cluster | D_nofx − B_nofx |        0.013 | [-0.37, 0.47] |            0.532 |               19 |
| blind      | ep_cluster   | D − B           |        0.175 | [-0.08, 0.45] |            0.908 |               19 |
| blind      | ep_cluster   | D − C           |        0.076 | [-0.36, 0.61] |            0.582 |               19 |
| blind      | ep_cluster   | C − B           |        0.099 | [-0.37, 0.55] |            0.672 |               19 |
| blind      | ep_cluster   | D_nofx − B_nofx |        0.121 | [-0.28, 0.48] |            0.764 |               19 |
| blind      | wave_cluster | D − B           |        0.175 | [-0.05, 0.48] |            0.941 |               12 |
| blind      | wave_cluster | D − C           |        0.076 | [-0.41, 0.60] |            0.604 |               12 |
| blind      | wave_cluster | C − B           |        0.099 | [-0.34, 0.64] |            0.681 |               12 |
| blind      | wave_cluster | D_nofx − B_nofx |        0.121 | [-0.45, 0.45] |            0.684 |               12 |
