# PCA và Neighborhood Lift (không gian D)

Mỗi dòng dữ liệu là một quốc gia–tháng của 12 nước; nhãn 3σ. Chế độ historical: chuẩn hóa và PCA fit toàn lịch sử. Blind: fit đến 2005-12 rồi đóng băng.

## Chế độ historical

Phương sai giải thích: PC1 19.2%, PC2 15.4%, PC3 13.3%, PC4 11.1%, PC5 7.9%, PC6 7.4%. **PC1+PC2 = 34.6%.**
Độ tin cậy của bản chiếu 2D (trustworthiness, 20 láng giềng): **0.787** (1 là hoàn hảo).

Loading của PC1, PC2 (đã nhân trọng số nhóm):

|                           |   PC1 |   PC2 |
|:--------------------------|------:|------:|
| C:E_fed_rate              | -0.03 |  0.02 |
| C:E_usd_strength          |  0.08 | -0.06 |
| C:E_risk_aversion         | -0.02 | -0.12 |
| C:E_oil                   | -0.03 | -0    |
| C:E_geopolitics           |  0    |  0.07 |
| V:credit_growth           |  0.06 |  0.1  |
| V:inflation               |  0.47 | -0.14 |
| V:current_account         | -0.51 |  0.05 |
| R:reserves_months_imports | -0.29 |  0.69 |
| R:reserves_chg_12m_lag1   | -0.25 | -0.65 |
| R:fx_chg_12m_lag1         |  0.6  |  0.22 |

Khác biệt giữa pha pre và normal trên từng thành phần (Cohen's d, mô tả):

| component   |   mean_pre |   mean_normal |   cohens_d |   n_pre |   n_normal |
|:------------|-----------:|--------------:|-----------:|--------:|-----------:|
| PC1         |      0.268 |        -0.093 |      0.554 |     350 |       3704 |
| PC2         |     -0.23  |        -0.005 |     -0.36  |     350 |       3704 |

## Chế độ blind

Phương sai giải thích: PC1 18.1%, PC2 15.5%, PC3 14.3%, PC4 12.1%, PC5 7.6%, PC6 7.2%. **PC1+PC2 = 33.6%.**
Độ tin cậy của bản chiếu 2D (trustworthiness, 20 láng giềng): **0.775** (1 là hoàn hảo).

Loading của PC1, PC2 (đã nhân trọng số nhóm):

|                           |   PC1 |   PC2 |
|:--------------------------|------:|------:|
| C:E_fed_rate              |  0.07 | -0.08 |
| C:E_usd_strength          | -0.05 | -0.05 |
| C:E_risk_aversion         | -0.16 | -0.17 |
| C:E_oil                   |  0.01 |  0.01 |
| C:E_geopolitics           |  0.06 | -0.01 |
| V:credit_growth           | -0.38 | -0.36 |
| V:inflation               | -0.06 |  0.45 |
| V:current_account         |  0.59 |  0.23 |
| R:reserves_months_imports |  0.21 |  0.5  |
| R:reserves_chg_12m_lag1   |  0.38 | -0.4  |
| R:fx_chg_12m_lag1         | -0.53 |  0.4  |

Khác biệt giữa pha pre và normal trên từng thành phần (Cohen's d, mô tả):

| component   |   mean_pre |   mean_normal |   cohens_d |   n_pre |   n_normal |
|:------------|-----------:|--------------:|-----------:|--------:|-----------:|
| PC1         |     -0.133 |         0.172 |     -0.559 |     350 |       3704 |
| PC2         |     -0.059 |         0.107 |     -0.3   |     350 |       3704 |

## Chuẩn hóa theo từng nước (historical)

PC1+PC2 = 36.0%; trustworthiness = 0.766. So sánh với bản chuẩn hóa chung ở trên: nếu hai bản đồ cho cùng câu chuyện thì kết luận không phụ thuộc cách chuẩn hóa.
