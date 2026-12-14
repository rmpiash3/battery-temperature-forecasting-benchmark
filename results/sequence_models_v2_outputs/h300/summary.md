# Sequence models v2, h = 300 s

Seeds [42, 43, 44]; epochs 8; train ends 120,000; eval ends <= 40,000; runtime 2046 s.

## calce_cx2_external (n = 5,016, target std 9.518 C)

```
                           model  rmse_C_mean  rmse_C_std  mae_C_mean  bias_C_mean  skill_vs_persistence_mean  picp90_mean  mpiw90_C_mean  auroc_ge45_mean
                     persistence       1.9048      0.0000      0.5775      -0.0667                     0.0000          NaN            NaN              NaN
                     physics_gru       1.9094      0.0033      0.6636      -0.0684                    -0.0024       0.6617         1.0038           0.9968
                   adaptive_gate       1.9104      0.0057      0.6665      -0.0715                    -0.0030       0.6717         1.0927           0.9966
                             gru       1.9210      0.0094      0.7180       0.0430                    -0.0085          NaN            NaN              NaN
                            lstm       1.9394      0.0061      0.7742       0.0144                    -0.0182          NaN            NaN              NaN
                     transformer       1.9452      0.0062      0.6985      -0.0812                    -0.0212          NaN            NaN              NaN
                hybrid_conformal       2.0608      0.0252      1.0970      -0.7803                    -0.0819       0.5930         2.4076           0.9983
           extra_trees_increment       2.0987      0.0262      1.1584      -0.8728                    -0.1018          NaN            NaN              NaN
hist_gradient_boosting_increment       2.1193      0.0274      1.2006      -0.9010                    -0.1126          NaN            NaN              NaN
                 ridge_increment       2.1912      0.0268      1.1168      -0.1092                    -0.1504          NaN            NaN              NaN
```

## oxford_chron_test (n = 40,000, target std 1.251 C)

```
                           model  rmse_C_mean  rmse_C_std  mae_C_mean  bias_C_mean  skill_vs_persistence_mean  picp90_mean  mpiw90_C_mean  auroc_ge45_mean
                             gru       0.1456      0.0062      0.0778       0.0092                     0.5839          NaN            NaN              NaN
                hybrid_conformal       0.1472      0.0034      0.0768      -0.0044                     0.5794       0.9564         0.4712              NaN
                     transformer       0.1483      0.0035      0.0779       0.0010                     0.5762          NaN            NaN              NaN
                            lstm       0.1487      0.0086      0.0778       0.0026                     0.5752          NaN            NaN              NaN
           extra_trees_increment       0.1495      0.0041      0.0771      -0.0077                     0.5729          NaN            NaN              NaN
hist_gradient_boosting_increment       0.1511      0.0041      0.0787       0.0007                     0.5684          NaN            NaN              NaN
                   adaptive_gate       0.1999      0.0161      0.0855      -0.0066                     0.4287       0.9561         0.4679              NaN
                     physics_gru       0.2041      0.0171      0.0869      -0.0029                     0.4168       0.8567         0.3269              NaN
                 ridge_increment       0.2573      0.0003      0.1394       0.0246                     0.2647          NaN            NaN              NaN
                     persistence       0.3500      0.0000      0.1382       0.0030                     0.0000          NaN            NaN              NaN
```

## oxford_cross_test (n = 40,000, target std 1.122 C)

```
                           model  rmse_C_mean  rmse_C_std  mae_C_mean  bias_C_mean  skill_vs_persistence_mean  picp90_mean  mpiw90_C_mean  auroc_ge45_mean
           extra_trees_increment       0.0993      0.0004      0.0589      -0.0108                     0.6973          NaN            NaN              NaN
hist_gradient_boosting_increment       0.1023      0.0003      0.0606      -0.0131                     0.6883          NaN            NaN              NaN
                            lstm       0.1027      0.0021      0.0585      -0.0132                     0.6868          NaN            NaN              NaN
                     transformer       0.1035      0.0041      0.0582      -0.0004                     0.6844          NaN            NaN              NaN
                hybrid_conformal       0.1068      0.0026      0.0606      -0.0102                     0.6744       0.9432         0.3796              NaN
                             gru       0.1073      0.0020      0.0608      -0.0107                     0.6728          NaN            NaN              NaN
                   adaptive_gate       0.1702      0.0158      0.0684      -0.0112                     0.4812       0.9424         0.3701              NaN
                     physics_gru       0.1953      0.0185      0.0793      -0.0026                     0.4047       0.9399         0.3834              NaN
                 ridge_increment       0.2270      0.0007      0.1179       0.0085                     0.3079          NaN            NaN              NaN
                     persistence       0.3281      0.0000      0.1431       0.0037                     0.0000          NaN            NaN              NaN
```

## oxford_cross_val (n = 40,000, target std 0.562 C)

```
                           model  rmse_C_mean  rmse_C_std  mae_C_mean  bias_C_mean  skill_vs_persistence_mean  picp90_mean  mpiw90_C_mean  auroc_ge45_mean
                     transformer       0.0584      0.0017      0.0337      -0.0042                     0.4148          NaN            NaN              NaN
                             gru       0.0619      0.0005      0.0357      -0.0047                     0.3797          NaN            NaN              NaN
                            lstm       0.0619      0.0003      0.0348      -0.0076                     0.3797          NaN            NaN              NaN
                hybrid_conformal       0.0632      0.0004      0.0358      -0.0089                     0.3668       0.9649         0.2354              NaN
                   adaptive_gate       0.0632      0.0003      0.0359      -0.0089                     0.3663       0.9649         0.2354              NaN
hist_gradient_boosting_increment       0.0646      0.0004      0.0366      -0.0104                     0.3522          NaN            NaN              NaN
           extra_trees_increment       0.0653      0.0004      0.0361      -0.0103                     0.3459          NaN            NaN              NaN
                     physics_gru       0.0656      0.0008      0.0381       0.0017                     0.3429       0.9550         0.2280              NaN
                     persistence       0.0998      0.0000      0.0523       0.0004                     0.0000          NaN            NaN              NaN
                 ridge_increment       0.1049      0.0006      0.0745      -0.0180                    -0.0517          NaN            NaN              NaN
```
