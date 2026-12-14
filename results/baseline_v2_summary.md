# Baseline v2 summary

Runtime 46 s. Features: cell_temperature_C, ambient_temperature_C, temp_delta_ambient_C, voltage_V, c_rate, c_rate_abs, c_rate_ma_5min, c_rate_rms_5min, temp_ma_5min, dT_dt_60s_C_per_s, dT_dt_5min_C_per_s, heat_proxy_W_per_Ah, heat_proxy_ma_5min.

## h = 60 s, calce_cx2_external (n = 7,615, target std = 9.616 C)

```
    train_setting                            model  rmse_C  mae_C  bias_C  max_abs_error_C  skill_vs_persistence
oxford_cross_cell                      persistence  0.8510 0.2199 -0.0244          32.0000                0.0000
oxford_cross_cell hist_gradient_boosting_increment  0.8610 0.2995 -0.0564          31.9462               -0.0118
oxford_cross_cell            extra_trees_increment  0.8814 0.3840 -0.2019          31.8789               -0.0357
oxford_cross_cell                  ridge_increment  0.9674 0.4493  0.0402          30.2707               -0.1368
oxford_cross_cell                        ridge_abs  0.9676 0.4494  0.0403          30.2704               -0.1370
oxford_cross_cell         slope_extrapolation_5min  0.9847 0.3493  0.0095          31.8000               -0.1571
oxford_cross_cell       hist_gradient_boosting_abs 10.7676 8.1590 -7.7899          30.6605              -11.6529
oxford_cross_cell                  extra_trees_abs 11.9550 9.2763 -9.0308          30.7104              -13.0481
```

## h = 60 s, oxford_chron_test (n = 200,000, target std = 1.265 C)

```
       train_setting                            model  rmse_C  mae_C  bias_C  max_abs_error_C  skill_vs_persistence
oxford_chronological            extra_trees_increment  0.0820 0.0477 -0.0007           2.6821                0.4434
oxford_chronological hist_gradient_boosting_increment  0.0840 0.0485  0.0040           2.6896                0.4301
oxford_chronological                  extra_trees_abs  0.0885 0.0514 -0.0048           2.6977                0.3994
oxford_chronological       hist_gradient_boosting_abs  0.0950 0.0547  0.0032           2.6833                0.3555
oxford_chronological                  ridge_increment  0.1159 0.0705  0.0110           3.1393                0.2139
oxford_chronological                        ridge_abs  0.1159 0.0705  0.0110           3.1370                0.2139
oxford_chronological         slope_extrapolation_5min  0.1290 0.0640  0.0031           3.0095                0.1245
oxford_chronological                      persistence  0.1474 0.0718  0.0031           2.7004                0.0000
```

## h = 60 s, oxford_cross_test (n = 200,000, target std = 1.128 C)

```
    train_setting                            model  rmse_C  mae_C  bias_C  max_abs_error_C  skill_vs_persistence
oxford_cross_cell            extra_trees_increment  0.0640 0.0384 -0.0082           2.6593                0.5604
oxford_cross_cell hist_gradient_boosting_increment  0.0643 0.0387 -0.0089           2.6450                0.5581
oxford_cross_cell       hist_gradient_boosting_abs  0.0708 0.0424 -0.0081           2.6257                0.5138
oxford_cross_cell                  extra_trees_abs  0.0742 0.0446 -0.0055           2.6696                0.4902
oxford_cross_cell                        ridge_abs  0.1058 0.0631  0.0026           3.3566                0.2727
oxford_cross_cell                  ridge_increment  0.1058 0.0631  0.0026           3.3598                0.2727
oxford_cross_cell         slope_extrapolation_5min  0.1296 0.0673  0.0024           3.1813                0.1095
oxford_cross_cell                      persistence  0.1455 0.0761  0.0025           2.9883                0.0000
```

## h = 60 s, oxford_cross_val (n = 200,000, target std = 0.568 C)

```
    train_setting                            model  rmse_C  mae_C  bias_C  max_abs_error_C  skill_vs_persistence
oxford_cross_cell hist_gradient_boosting_increment  0.0452 0.0241 -0.0073           1.9630                0.3043
oxford_cross_cell            extra_trees_increment  0.0461 0.0243 -0.0080           1.9716                0.2900
oxford_cross_cell       hist_gradient_boosting_abs  0.0483 0.0268 -0.0088           1.9732                0.2557
oxford_cross_cell                  extra_trees_abs  0.0524 0.0289 -0.0080           1.9626                0.1931
oxford_cross_cell                        ridge_abs  0.0609 0.0412 -0.0129           2.0493                0.0610
oxford_cross_cell                  ridge_increment  0.0609 0.0412 -0.0129           2.0493                0.0609
oxford_cross_cell         slope_extrapolation_5min  0.0627 0.0305  0.0003           2.3477                0.0346
oxford_cross_cell                      persistence  0.0649 0.0324  0.0003           2.1561                0.0000
```

## h = 300 s, calce_cx2_external (n = 6,711, target std = 9.576 C)

```
    train_setting                            model  rmse_C   mae_C  bias_C  max_abs_error_C  skill_vs_persistence
oxford_cross_cell                      persistence  1.7456  0.6054 -0.1201          33.0000                0.0000
oxford_cross_cell            extra_trees_increment  1.8629  0.9952 -0.6520          32.5704               -0.0672
oxford_cross_cell hist_gradient_boosting_increment  1.9995  1.2474 -0.9632          32.2904               -0.1454
oxford_cross_cell                        ridge_abs  2.0447  1.0932 -0.0787          32.4919               -0.1714
oxford_cross_cell                  ridge_increment  2.0449  1.0932 -0.0787          32.4942               -0.1715
oxford_cross_cell         slope_extrapolation_5min  3.0468  1.2823  0.0780          37.0000               -0.7454
oxford_cross_cell       hist_gradient_boosting_abs 11.8734  9.3257 -8.9380          30.3453               -5.8019
oxford_cross_cell                  extra_trees_abs 12.6437 10.1086 -9.7939          30.5454               -6.2432
```

## h = 300 s, oxford_chron_test (n = 200,000, target std = 1.263 C)

```
       train_setting                            model  rmse_C  mae_C  bias_C  max_abs_error_C  skill_vs_persistence
oxford_chronological hist_gradient_boosting_increment  0.1455 0.0776  0.0006           4.1646                0.5860
oxford_chronological            extra_trees_increment  0.1458 0.0764 -0.0069           4.5857                0.5850
oxford_chronological                  extra_trees_abs  0.1617 0.0832 -0.0106           4.2351                0.5399
oxford_chronological       hist_gradient_boosting_abs  0.1675 0.0869 -0.0013           4.5166                0.5234
oxford_chronological                  ridge_increment  0.2589 0.1397  0.0254           5.0334                0.2630
oxford_chronological                        ridge_abs  0.2590 0.1397  0.0254           5.0338                0.2630
oxford_chronological         slope_extrapolation_5min  0.3384 0.1298  0.0038           6.4136                0.0368
oxford_chronological                      persistence  0.3514 0.1398  0.0040           5.4711                0.0000
```

## h = 300 s, oxford_cross_test (n = 200,000, target std = 1.131 C)

```
    train_setting                            model  rmse_C  mae_C  bias_C  max_abs_error_C  skill_vs_persistence
oxford_cross_cell            extra_trees_increment  0.0984 0.0588 -0.0119           3.1476                0.7057
oxford_cross_cell hist_gradient_boosting_increment  0.1020 0.0608 -0.0141           3.5060                0.6950
oxford_cross_cell       hist_gradient_boosting_abs  0.1088 0.0650 -0.0151           2.7460                0.6749
oxford_cross_cell                  extra_trees_abs  0.1102 0.0666 -0.0087           2.6619                0.6707
oxford_cross_cell                        ridge_abs  0.2303 0.1185  0.0073           4.4365                0.3118
oxford_cross_cell                  ridge_increment  0.2303 0.1186  0.0073           4.4361                0.3118
oxford_cross_cell                      persistence  0.3346 0.1446  0.0014           5.1947                0.0000
oxford_cross_cell         slope_extrapolation_5min  0.3381 0.1359  0.0019           6.3743               -0.0105
```

## h = 300 s, oxford_cross_val (n = 200,000, target std = 0.568 C)

```
    train_setting                            model  rmse_C  mae_C  bias_C  max_abs_error_C  skill_vs_persistence
oxford_cross_cell hist_gradient_boosting_increment  0.0662 0.0369 -0.0104           2.6464                0.3454
oxford_cross_cell            extra_trees_increment  0.0665 0.0363 -0.0107           2.6582                0.3433
oxford_cross_cell       hist_gradient_boosting_abs  0.0702 0.0403 -0.0117           3.1940                0.3062
oxford_cross_cell                  extra_trees_abs  0.0748 0.0422 -0.0105           2.8861                0.2608
oxford_cross_cell                      persistence  0.1012 0.0527  0.0003           2.4862                0.0000
oxford_cross_cell         slope_extrapolation_5min  0.1014 0.0541  0.0003           4.9962               -0.0021
oxford_cross_cell                        ridge_abs  0.1058 0.0748 -0.0178           3.8173               -0.0455
oxford_cross_cell                  ridge_increment  0.1058 0.0748 -0.0178           3.8175               -0.0455
```

## h = 600 s, calce_cx2_external (n = 5,581, target std = 9.557 C)

```
    train_setting                            model  rmse_C   mae_C   bias_C  max_abs_error_C  skill_vs_persistence
oxford_cross_cell                      persistence  2.5417  0.9330  -0.2167          33.0000                0.0000
oxford_cross_cell                        ridge_abs  2.6801  1.6410  -0.2475          30.7575               -0.0544
oxford_cross_cell                  ridge_increment  2.6804  1.6412  -0.2476          30.7615               -0.0546
oxford_cross_cell            extra_trees_increment  2.6909  1.3892  -0.9482          32.8448               -0.0587
oxford_cross_cell hist_gradient_boosting_increment  2.8016  1.6026  -1.1643          32.5057               -0.1023
oxford_cross_cell         slope_extrapolation_5min  5.9192  2.5009   0.2900          70.0000               -1.3288
oxford_cross_cell       hist_gradient_boosting_abs 13.2765 10.8016 -10.4117          30.2250               -4.2234
oxford_cross_cell                  extra_trees_abs 13.7242 11.2895 -10.9482          30.6079               -4.3995
```

## h = 600 s, oxford_chron_test (n = 200,000, target std = 1.265 C)

```
       train_setting                            model  rmse_C  mae_C  bias_C  max_abs_error_C  skill_vs_persistence
oxford_chronological       hist_gradient_boosting_abs  0.2234 0.1214  0.0038           6.0874                0.6075
oxford_chronological            extra_trees_increment  0.2237 0.1121 -0.0065           5.9068                0.6070
oxford_chronological hist_gradient_boosting_increment  0.2293 0.1137 -0.0019           5.3720                0.5971
oxford_chronological                  extra_trees_abs  0.2379 0.1205 -0.0078           5.7003                0.5820
oxford_chronological                  ridge_increment  0.4562 0.2382  0.0455           6.8863                0.1985
oxford_chronological                        ridge_abs  0.4562 0.2382  0.0455           6.8864                0.1984
oxford_chronological                      persistence  0.5692 0.2120  0.0008           7.1031                0.0000
oxford_chronological         slope_extrapolation_5min  0.6865 0.2313  0.0005          13.1807               -0.2062
```

## h = 600 s, oxford_cross_test (n = 200,000, target std = 1.135 C)

```
    train_setting                            model  rmse_C  mae_C  bias_C  max_abs_error_C  skill_vs_persistence
oxford_cross_cell            extra_trees_increment  0.1687 0.0878 -0.0143           6.3913                0.6806
oxford_cross_cell hist_gradient_boosting_increment  0.1716 0.0916 -0.0176           6.2700                0.6752
oxford_cross_cell       hist_gradient_boosting_abs  0.1766 0.0947 -0.0175           6.6094                0.6656
oxford_cross_cell                  extra_trees_abs  0.1801 0.0967 -0.0109           6.1151                0.6589
oxford_cross_cell                  ridge_increment  0.3856 0.1815  0.0129           6.8177                0.2698
oxford_cross_cell                        ridge_abs  0.3856 0.1815  0.0129           6.8176                0.2698
oxford_cross_cell                      persistence  0.5281 0.2207  0.0020           7.3787                0.0000
oxford_cross_cell         slope_extrapolation_5min  0.6838 0.2459  0.0025          13.6079               -0.2948
```

## h = 600 s, oxford_cross_val (n = 200,000, target std = 0.567 C)

```
    train_setting                            model  rmse_C  mae_C  bias_C  max_abs_error_C  skill_vs_persistence
oxford_cross_cell hist_gradient_boosting_increment  0.0944 0.0513 -0.0116           3.2358                0.3487
oxford_cross_cell            extra_trees_increment  0.0980 0.0506 -0.0105           4.0219                0.3236
oxford_cross_cell       hist_gradient_boosting_abs  0.0997 0.0548 -0.0136           3.1562                0.3117
oxford_cross_cell                  extra_trees_abs  0.1117 0.0582 -0.0085           4.2703                0.2293
oxford_cross_cell                      persistence  0.1449 0.0753  0.0005           2.6106                0.0000
oxford_cross_cell                        ridge_abs  0.1643 0.1168 -0.0160           3.2468               -0.1338
oxford_cross_cell                  ridge_increment  0.1643 0.1168 -0.0160           3.2499               -0.1338
oxford_cross_cell         slope_extrapolation_5min  0.1647 0.0876  0.0004           5.1638               -0.1368
```
