# Risk v2 summary (adaptive gate, seed 42, h = 300 s, PyBaMM set: v2)

```
{
 "weights": {
  "ridge": 0.0,
  "hist_gradient_boosting": 0.6,
  "extra_trees": 0.25,
  "persistence": 0.1,
  "thermal_slope": 0.05
 },
 "conformal_q90_C": 0.0850902357021816,
 "ood_threshold": 1.5950251817703247,
 "ambient_threshold_C": 28.100000381469727,
 "std_scale_conformal90_oxford_valcell": 0.6436256919935442,
 "persistence_conformal_q90_valcell_C": 0.1300945281982422,
 "std_scale_conformal90_oxford": 0.746303935423837,
 "persistence_conformal_q90_C": 0.4957630157470704,
 "oxford_scale_source": "loco",
 "std_scale_conformal90_pybamm_calib": 7.9841473474572116,
 "persistence_conformal_q90_pybamm_calib_C": 6.6995780944824235
}
```
Gate physics-branch fraction: oxford_cross_val 0.00, oxford_cross_test 0.03, calce_cx2_external 0.88, pybamm_calib 0.99, pybamm_test 1.00

## Interval calibration

```
      eval_setting                       method     n  rmse_C  bias_C  picp80  mpiw80_C  picp90  mpiw90_C  picp95  mpiw95_C  winkler90_C  crps_C
  oxford_cross_val                     gate_raw 40000  0.0678 -0.0087  0.9324    0.1831  0.9634    0.2350  0.9774    0.2801       0.2867  0.0298
  oxford_cross_val        gate_conformal_oxford 40000  0.0678 -0.0087  0.8784    0.1367  0.9259    0.1754  0.9509    0.2090       0.2646  0.0282
  oxford_cross_val persistence_conformal_oxford 40000  0.1009  0.0005  0.9873    0.7725  0.9931    0.9914  0.9963    1.1814       1.0139  0.0819
  oxford_cross_val        gate_conformal_pybamm 40000  0.0678 -0.0087  0.9999    1.4621  0.9999    1.8766  0.9999    2.2360       1.8775  0.1355
  oxford_cross_val persistence_conformal_pybamm 40000  0.1009  0.0005  1.0000   10.4387  1.0000   13.3980  1.0000   15.9647      13.3992  0.9528
 oxford_cross_test                     gate_raw 40000  0.1535 -0.0120  0.8920    0.2841  0.9420    0.3646  0.9650    0.4345       0.4406  0.0504
 oxford_cross_test        gate_conformal_oxford 40000  0.1535 -0.0120  0.8098    0.2120  0.8824    0.2721  0.9198    0.3242       0.4184  0.0491
 oxford_cross_test persistence_conformal_oxford 40000  0.3281  0.0037  0.9138    0.7725  0.9378    0.9914  0.9538    1.1814       1.6132  0.1377
 oxford_cross_test        gate_conformal_pybamm 40000  0.1535 -0.0120  0.9999    2.2681  1.0000    2.9111  1.0000    3.4687       2.9121  0.2107
 oxford_cross_test persistence_conformal_pybamm 40000  0.3281  0.0037  1.0000   10.4387  1.0000   13.3980  1.0000   15.9647      13.3992  0.9621
calce_cx2_external                     gate_raw  5016  1.9148 -0.0920  0.6406    0.7595  0.6575    0.9748  0.6720    1.1616       9.4058  0.5913
calce_cx2_external        gate_conformal_oxford  5016  1.9148 -0.0920  0.6272    0.5668  0.6374    0.7275  0.6497    0.8669       9.9999  0.5979
calce_cx2_external persistence_conformal_oxford  5016  1.9048 -0.0667  0.6517    0.7725  0.6581    0.9914  0.6631    1.1814       9.0043  0.5614
calce_cx2_external        gate_conformal_pybamm  5016  1.9148 -0.0920  0.9531    6.0641  0.9717    7.7832  0.9805    9.2743      10.0086  0.8063
calce_cx2_external persistence_conformal_pybamm  5016  1.9048 -0.0667  0.9940   10.4387  0.9940   13.3980  0.9940   15.9647      15.0073  1.1258
      pybamm_calib                     gate_raw  3088  5.1248 -0.7180  0.1801    0.9720  0.2351    1.2475  0.2769    1.4865      45.9920  2.6032
      pybamm_calib        gate_conformal_oxford  3088  5.1248 -0.7180  0.1373    0.7254  0.1739    0.9310  0.2056    1.1094      48.2307  2.6461
      pybamm_calib persistence_conformal_oxford  3088  5.5189  0.3384  0.0240    0.7725  0.0437    0.9914  0.0599    1.1814      63.4866  3.4456
      pybamm_calib        gate_conformal_pybamm  3088  5.1248 -0.7180  0.8196    7.7604  0.8999    9.9604  0.9216   11.8685      24.8267  2.2134
      pybamm_calib persistence_conformal_pybamm  3088  5.5189  0.3384  0.8368   10.4387  0.8999   13.3980  0.9268   15.9647      26.6157  2.6680
       pybamm_test                     gate_raw  3002  5.8159 -0.5986  0.1679    0.9207  0.2029    1.1817  0.2342    1.4081      54.7383  3.0287
       pybamm_test        gate_conformal_oxford  3002  5.8159 -0.5986  0.1292    0.6871  0.1609    0.8819  0.1875    1.0509      56.9152  3.0706
       pybamm_test persistence_conformal_oxford  3002  6.2534  0.4791  0.0266    0.7725  0.0403    0.9914  0.0540    1.1814      74.1990  3.9811
       pybamm_test        gate_conformal_pybamm  3002  5.8159 -0.5986  0.7778    7.3513  0.8504    9.4352  0.9014   11.2428      30.0512  2.5585
       pybamm_test persistence_conformal_pybamm  3002  6.2534  0.4791  0.8021   10.4387  0.8624   13.3980  0.8987   15.9647      31.6034  3.0703
```

## Exceedance scores (event: actual T >= 45 C)

```
            eval_setting     score    n  events  event_rate  auroc  recall_at_fa5  brier    ece  max_prob
      calce_cx2_external   p_gauss 5016    2485      0.4954 0.9969         0.9956 0.0026 0.0028    1.0000
calce_cx2_external_onset   p_gauss 2536      11      0.0043 0.3059         0.0000 0.0043 0.0043    0.0118
      calce_cx2_external     p_iso 5016    2485      0.4954 0.9977         0.9956 0.0054 0.0421    0.9841
calce_cx2_external_onset     p_iso 2536      11      0.0043 0.4808         0.0000 0.0097 0.0659    0.3827
      calce_cx2_external tri_gauss 5016    2485      0.4954 0.9958         0.9956    NaN    NaN       NaN
calce_cx2_external_onset tri_gauss 2536      11      0.0043 0.0586         0.0000    NaN    NaN       NaN
      calce_cx2_external   tri_iso 5016    2485      0.4954 0.9958         0.9956    NaN    NaN       NaN
calce_cx2_external_onset   tri_iso 2536      11      0.0043 0.0586         0.0000    NaN    NaN       NaN
      calce_cx2_external   ucb90_C 5016    2485      0.4954 0.9957         0.9956    NaN    NaN       NaN
calce_cx2_external_onset   ucb90_C 2536      11      0.0043 0.0214         0.0000    NaN    NaN       NaN
      calce_cx2_external current_C 5016    2485      0.4954 0.9957         0.9956    NaN    NaN       NaN
calce_cx2_external_onset current_C 2536      11      0.0043 0.0205         0.0000    NaN    NaN       NaN
             pybamm_test   p_gauss 3002    1374      0.4577 0.9458         0.8624 0.0894 0.0883    1.0000
       pybamm_test_onset   p_gauss 1585     158      0.0997 0.7079         0.3101 0.0984 0.0989    0.5918
             pybamm_test     p_iso 3002    1374      0.4577 0.9384         0.8595 0.0742 0.0246    0.9841
       pybamm_test_onset     p_iso 1585     158      0.0997 0.6417         0.3038 0.0822 0.0279    0.3827
             pybamm_test tri_gauss 3002    1374      0.4577 0.9517         0.8654    NaN    NaN       NaN
       pybamm_test_onset tri_gauss 1585     158      0.0997 0.6892         0.3165    NaN    NaN       NaN
             pybamm_test   tri_iso 3002    1374      0.4577 0.9516         0.8675    NaN    NaN       NaN
       pybamm_test_onset   tri_iso 1585     158      0.0997 0.6902         0.3101    NaN    NaN       NaN
             pybamm_test   ucb90_C 3002    1374      0.4577 0.9511         0.8697    NaN    NaN       NaN
       pybamm_test_onset   ucb90_C 1585     158      0.0997 0.6829         0.3165    NaN    NaN       NaN
             pybamm_test current_C 3002    1374      0.4577 0.9428         0.8493    NaN    NaN       NaN
       pybamm_test_onset current_C 1585     158      0.0997 0.6210         0.1392    NaN    NaN       NaN
```

## Risk by actual temperature bin

```
fine_bin    n  mean_pred_C   bias_C  p_gauss  p_iso  tri_iso  tri_iso_min       eval_setting
     <40 1924      29.8987   0.0665   0.0000 0.0639   0.0475       0.0383 calce_cx2_external
   40-45  607      41.3436  -0.2817   0.0049 0.0942   0.1595       0.0386 calce_cx2_external
   45-50 1604      48.6307   0.1586   0.9994 0.9836   0.7870       0.0386 calce_cx2_external
   50-55  880      49.7496  -0.7270   0.9898 0.9721   0.8190       0.0388 calce_cx2_external
   55-60    1      22.1218 -32.8782   0.0000 0.0639   0.0389       0.0389 calce_cx2_external
     <40 1188      32.8185   0.4178   0.0000 0.0651   0.0612       0.0382        pybamm_test
   40-45  440      42.5325   0.1468   0.2470 0.2997   0.3000       0.0389        pybamm_test
   45-50  357      47.1322  -0.2364   0.7891 0.7776   0.6660       0.0390        pybamm_test
   50-55  326      51.6353  -0.5830   0.8855 0.8703   0.7956       0.0390        pybamm_test
   55-60  209      56.5925  -0.7490   0.9024 0.8933   0.8514       0.0400        pybamm_test
   60-65  164      59.7113  -2.8609   0.8598 0.8590   0.8245       0.0478        pybamm_test
   65-70  146      62.9564  -4.6078   0.9180 0.9066   0.8676       0.0411        pybamm_test
    >=70  172      70.8395  -4.5649   0.9826 0.9669   0.9303       0.0521        pybamm_test
```

## Band x actual class (TRI with isotonic P)

```
temp_class       eval_setting   low  watch  warning  critical
       <45   oxford_cross_val 40000      0        0         0
     45-50   oxford_cross_val     0      0        0         0
     50-55   oxford_cross_val     0      0        0         0
      >=55   oxford_cross_val     0      0        0         0
       <45  oxford_cross_test 40000      0        0         0
     45-50  oxford_cross_test     0      0        0         0
     50-55  oxford_cross_test     0      0        0         0
      >=55  oxford_cross_test     0      0        0         0
       <45 calce_cx2_external  2434     96        1         0
     45-50 calce_cx2_external     1      0      345      1258
     50-55 calce_cx2_external     9      0       20       851
      >=55 calce_cx2_external     1      0        0         0
       <45       pybamm_calib  1416    157       51        15
     45-50       pybamm_calib    52     44      130       236
     50-55       pybamm_calib    24     12       26       268
      >=55       pybamm_calib    33     12       11       601
       <45        pybamm_test  1409    126       69        24
     45-50        pybamm_test    46     36       46       229
     50-55        pybamm_test    26     14       19       267
      >=55        pybamm_test    47     12       10       622
```

## Alarm rates (alarm = warning or critical)

```
      eval_setting     n  n_actual_ge45  false_alarm_rate  miss_rate
  oxford_cross_val 40000              0            0.0000        NaN
 oxford_cross_test 40000              0            0.0000        NaN
calce_cx2_external  5016           2485            0.0004     0.0044
      pybamm_calib  3088           1449            0.0403     0.1222
       pybamm_test  3002           1374            0.0571     0.1317
```
