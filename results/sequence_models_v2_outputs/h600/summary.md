# Sequence models v2, h = 600 s

Seeds [42, 43, 44]; epochs 8; train ends 120,000; eval ends <= 40,000; runtime 1663 s.

## calce_cx2_external (n = 3,893, target std 9.376 C)

```
                           model  rmse_C_mean  rmse_C_std  mae_C_mean  bias_C_mean  skill_vs_persistence_mean  picp90_mean  mpiw90_C_mean  auroc_ge45_mean
                     physics_gru       2.4464      0.0131      0.9943      -0.1170                     0.0005       0.5832         1.6729           0.9945
                     persistence       2.4476      0.0000      0.8885      -0.1330                     0.0000          NaN            NaN              NaN
                   adaptive_gate       2.4532      0.0164      1.0070      -0.1058                    -0.0023       0.6006         1.8515           0.9941
                             gru       2.4721      0.0353      1.0702      -0.0432                    -0.0100          NaN            NaN              NaN
                            lstm       2.4832      0.0329      1.0763      -0.2092                    -0.0145          NaN            NaN              NaN
                     transformer       2.5250      0.0181      1.0582      -0.1080                    -0.0316          NaN            NaN              NaN
                 ridge_increment       2.6048      0.0014      1.6065      -0.3438                    -0.0642          NaN            NaN              NaN
                hybrid_conformal       2.6723      0.0616      1.5379      -1.0766                    -0.0918       0.5959         4.0410           0.9981
           extra_trees_increment       2.6862      0.0318      1.5355      -1.1581                    -0.0975          NaN            NaN              NaN
hist_gradient_boosting_increment       2.8467      0.0676      1.7817      -1.3805                    -0.1631          NaN            NaN              NaN
```

## oxford_chron_test (n = 40,000, target std 1.251 C)

```
                           model  rmse_C_mean  rmse_C_std  mae_C_mean  bias_C_mean  skill_vs_persistence_mean  picp90_mean  mpiw90_C_mean  auroc_ge45_mean
                hybrid_conformal       0.2185      0.0006      0.1095      -0.0046                     0.6094       0.9720         0.7802              NaN
           extra_trees_increment       0.2185      0.0006      0.1097      -0.0050                     0.6093          NaN            NaN              NaN
hist_gradient_boosting_increment       0.2323      0.0027      0.1132       0.0027                     0.5847          NaN            NaN              NaN
                            lstm       0.2326      0.0118      0.1122       0.0129                     0.5841          NaN            NaN              NaN
                             gru       0.2356      0.0104      0.1135       0.0111                     0.5787          NaN            NaN              NaN
                     transformer       0.2372      0.0114      0.1161       0.0116                     0.5760          NaN            NaN              NaN
                   adaptive_gate       0.3285      0.0271      0.1290      -0.0099                     0.4127       0.9638         0.7186              NaN
                     physics_gru       0.3373      0.0288      0.1302      -0.0118                     0.3969       0.8711         0.4940              NaN
                 ridge_increment       0.4414      0.0003      0.2335       0.0498                     0.2109          NaN            NaN              NaN
                     persistence       0.5594      0.0000      0.2090       0.0043                     0.0000          NaN            NaN              NaN
```

## oxford_cross_test (n = 40,000, target std 1.128 C)

```
                           model  rmse_C_mean  rmse_C_std  mae_C_mean  bias_C_mean  skill_vs_persistence_mean  picp90_mean  mpiw90_C_mean  auroc_ge45_mean
           extra_trees_increment       0.1668      0.0012      0.0880      -0.0125                     0.6824          NaN            NaN              NaN
hist_gradient_boosting_increment       0.1696      0.0013      0.0915      -0.0161                     0.6770          NaN            NaN              NaN
                     transformer       0.1746      0.0035      0.0913      -0.0067                     0.6675          NaN            NaN              NaN
                            lstm       0.1774      0.0104      0.0881      -0.0087                     0.6622          NaN            NaN              NaN
                             gru       0.1824      0.0120      0.0944      -0.0011                     0.6527          NaN            NaN              NaN
                hybrid_conformal       0.1963      0.0135      0.0975      -0.0106                     0.6262       0.9437         0.6212              NaN
                   adaptive_gate       0.2662      0.0137      0.1084      -0.0087                     0.4931       0.9427         0.6017              NaN
                     physics_gru       0.3451      0.0073      0.1304       0.0011                     0.3430       0.9392         0.6608              NaN
                 ridge_increment       0.3848      0.0011      0.1812       0.0149                     0.2673          NaN            NaN              NaN
                     persistence       0.5252      0.0000      0.2185       0.0030                     0.0000          NaN            NaN              NaN
```

## oxford_cross_val (n = 40,000, target std 0.559 C)

```
                           model  rmse_C_mean  rmse_C_std  mae_C_mean  bias_C_mean  skill_vs_persistence_mean  picp90_mean  mpiw90_C_mean  auroc_ge45_mean
                            lstm       0.0871      0.0024      0.0479      -0.0015                     0.3910          NaN            NaN              NaN
                             gru       0.0912      0.0016      0.0523       0.0029                     0.3622          NaN            NaN              NaN
                     transformer       0.0959      0.0073      0.0506      -0.0059                     0.3296          NaN            NaN              NaN
                hybrid_conformal       0.0965      0.0012      0.0519      -0.0088                     0.3253       0.9699         0.3597              NaN
                   adaptive_gate       0.0967      0.0012      0.0520      -0.0086                     0.3240       0.9699         0.3598              NaN
                     physics_gru       0.0982      0.0018      0.0564       0.0025                     0.3133       0.9584         0.3757              NaN
hist_gradient_boosting_increment       0.0999      0.0022      0.0518      -0.0104                     0.3015          NaN            NaN              NaN
           extra_trees_increment       0.1046      0.0011      0.0504      -0.0095                     0.2689          NaN            NaN              NaN
                     persistence       0.1430      0.0000      0.0748       0.0015                     0.0000          NaN            NaN              NaN
                 ridge_increment       0.1629      0.0010      0.1163      -0.0163                    -0.1385          NaN            NaN              NaN
```
