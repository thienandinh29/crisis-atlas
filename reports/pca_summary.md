# PCA và Neighborhood Lift (không gian D)

Mỗi dòng dữ liệu là một quốc gia–tháng của 12 nước; nhãn 3σ. Chế độ historical: chuẩn hóa và PCA fit toàn lịch sử. Blind: fit đến 2005-12 rồi đóng băng.

## Chế độ historical

Phương sai giải thích: PC1 19.2%, PC2 15.5%, PC3 13.4%, PC4 10.8%, PC5 7.8%, PC6 7.3%. **PC1+PC2 = 34.6%.**
Độ tin cậy của bản chiếu 2D (trustworthiness, 20 láng giềng): **0.790** (1 là hoàn hảo).

Loading của PC1, PC2 (đã nhân trọng số nhóm):

|                           |   PC1 |   PC2 |
|:--------------------------|------:|------:|
| C:E_fed_rate              | -0.03 |  0.01 |
| C:E_usd_strength          |  0.08 | -0.05 |
| C:E_risk_aversion         | -0.08 | -0.17 |
| C:E_oil                   | -0.03 | -0.01 |
| C:E_geopolitics           |  0.01 |  0.07 |
| V:credit_growth           |  0.06 |  0.07 |
| V:inflation               |  0.48 | -0.13 |
| V:current_account         | -0.51 |  0.08 |
| R:reserves_months_imports | -0.27 |  0.71 |
| R:reserves_chg_12m_lag1   | -0.25 | -0.62 |
| R:fx_chg_12m_lag1         |  0.6  |  0.21 |

Khác biệt giữa pha pre và normal trên từng thành phần (Cohen's d, mô tả):

| component   |   mean_pre |   mean_normal |   cohens_d |   n_pre |   n_normal |
|:------------|-----------:|--------------:|-----------:|--------:|-----------:|
| PC1         |      0.263 |        -0.093 |      0.546 |     350 |       3704 |
| PC2         |     -0.239 |        -0.003 |     -0.375 |     350 |       3704 |

## Chế độ blind

Phương sai giải thích: PC1 18.0%, PC2 15.6%, PC3 14.3%, PC4 11.6%, PC5 7.6%, PC6 7.2%. **PC1+PC2 = 33.6%.**
Độ tin cậy của bản chiếu 2D (trustworthiness, 20 láng giềng): **0.782** (1 là hoàn hảo).

Loading của PC1, PC2 (đã nhân trọng số nhóm):

|                           |   PC1 |   PC2 |
|:--------------------------|------:|------:|
| C:E_fed_rate              |  0.07 | -0.09 |
| C:E_usd_strength          | -0.05 | -0.05 |
| C:E_risk_aversion         | -0.08 | -0.22 |
| C:E_oil                   |  0.01 |  0.01 |
| C:E_geopolitics           |  0.06 |  0    |
| V:credit_growth           | -0.39 | -0.37 |
| V:inflation               | -0.09 |  0.45 |
| V:current_account         |  0.6  |  0.24 |
| R:reserves_months_imports |  0.18 |  0.49 |
| R:reserves_chg_12m_lag1   |  0.38 | -0.38 |
| R:fx_chg_12m_lag1         | -0.53 |  0.39 |

Khác biệt giữa pha pre và normal trên từng thành phần (Cohen's d, mô tả):

| component   |   mean_pre |   mean_normal |   cohens_d |   n_pre |   n_normal |
|:------------|-----------:|--------------:|-----------:|--------:|-----------:|
| PC1         |     -0.142 |         0.162 |     -0.556 |     350 |       3704 |
| PC2         |     -0.068 |         0.099 |     -0.3   |     350 |       3704 |

## Chuẩn hóa theo từng nước (historical)

PC1+PC2 = 35.9%; trustworthiness = 0.767. So sánh với bản chuẩn hóa chung ở trên: nếu hai bản đồ cho cùng câu chuyện thì kết luận không phụ thuộc cách chuẩn hóa.
