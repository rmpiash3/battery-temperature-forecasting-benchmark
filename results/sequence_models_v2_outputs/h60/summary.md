# Sequence models v2, h = 60 s

Seeds [42, 43, 44]; epochs 8; train ends 120,000; eval ends <= 40,000; runtime 2205 s.

## calce_cx2_external (n = 5,920, target std 9.563 C)

```
                           model  rmse_C_mean  rmse_C_std  mae_C_mean  bias_C_mean  skill_vs_persistence_mean  picp90_mean  mpiw90_C_mean  auroc_ge45_mean
                     persistence       0.9227      0.0000      0.2183      -0.0123                     0.0000          NaN            NaN              NaN
                     physics_gru       0.9313      0.0043      0.2942      -0.0668                    -0.0093       0.7226         0.3923           0.9993
                   adaptive_gate       0.9323      0.0041      0.2976      -0.0679                    -0.0103       0.7269         0.4178           0.9993
hist_gradient_boosting_increment       0.9332      0.0038      0.3161      -0.0887                    -0.0113          NaN            NaN              NaN
                     transformer       0.9338      0.0014      0.2645      -0.0387                    -0.0120          NaN            NaN              NaN
                hybrid_conformal       0.9351      0.0035      0.3154      -0.1025                    -0.0134       0.8105         0.6056           0.9997
                             gru       0.9354      0.0049      0.3164      -0.0140                    -0.0137          NaN            NaN              NaN
                            lstm       0.9364      0.0048      0.3072       0.0072                    -0.0148          NaN            NaN              NaN
           extra_trees_increment       0.9491      0.0006      0.3831      -0.1933                    -0.0285          NaN            NaN              NaN
                 ridge_increment       1.0268      0.0011      0.4489       0.0038                    -0.1128          NaN            NaN              NaN
```

## oxford_chron_test (n = 40,000, target std 1.257 C)

```
                           model  rmse_C_mean  rmse_C_std  mae_C_mean  bias_C_mean  skill_vs_persistence_mean  picp90_mean  mpiw90_C_mean  auroc_ge45_mean
                hybrid_conformal       0.0804      0.0003      0.0472       0.0013                     0.4473       0.9332         0.2513              NaN
           extra_trees_increment       0.0805      0.0003      0.0476      -0.0007                     0.4466          NaN            NaN              NaN
                            lstm       0.0826      0.0027      0.0470       0.0019                     0.4322          NaN            NaN              NaN
hist_gradient_boosting_increment       0.0828      0.0002      0.0482       0.0037                     0.4309          NaN            NaN              NaN
                             gru       0.0830      0.0014      0.0472       0.0065                     0.4297          NaN            NaN              NaN
                     transformer       0.0833      0.0016      0.0459       0.0043                     0.4276          NaN            NaN              NaN
                   adaptive_gate       0.0858      0.0016      0.0486       0.0004                     0.4105       0.9373         0.2521              NaN
                     physics_gru       0.0880      0.0030      0.0485       0.0026                     0.3956       0.8489         0.1767              NaN
                 ridge_increment       0.1132      0.0005      0.0697       0.0113                     0.2226          NaN            NaN              NaN
                     persistence       0.1456      0.0000      0.0712       0.0031                     0.0000          NaN            NaN              NaN
```

## oxford_cross_test (n = 40,000, target std 1.124 C)

```
                           model  rmse_C_mean  rmse_C_std  mae_C_mean  bias_C_mean  skill_vs_persistence_mean  picp90_mean  mpiw90_C_mean  auroc_ge45_mean
                     transformer       0.0604      0.0008      0.0348       0.0003                     0.5833          NaN            NaN              NaN
                            lstm       0.0604      0.0017      0.0359      -0.0050                     0.5832          NaN            NaN              NaN
                             gru       0.0619      0.0009      0.0368      -0.0052                     0.5731          NaN            NaN              NaN
           extra_trees_increment       0.0632      0.0002      0.0388      -0.0078                     0.5641          NaN            NaN              NaN
hist_gradient_boosting_increment       0.0633      0.0002      0.0388      -0.0084                     0.5632          NaN            NaN              NaN
                hybrid_conformal       0.0634      0.0008      0.0383      -0.0068                     0.5621       0.9237         0.1951              NaN
                   adaptive_gate       0.0667      0.0003      0.0389      -0.0081                     0.5397       0.9221         0.1898              NaN
                     physics_gru       0.0777      0.0031      0.0413      -0.0069                     0.4635       0.9174         0.1781              NaN
                 ridge_increment       0.1056      0.0001      0.0635       0.0028                     0.2714          NaN            NaN              NaN
                     persistence       0.1449      0.0000      0.0762       0.0027                     0.0000          NaN            NaN              NaN
```

## oxford_cross_val (n = 40,000, target std 0.561 C)

```
                           model  rmse_C_mean  rmse_C_std  mae_C_mean  bias_C_mean  skill_vs_persistence_mean  picp90_mean  mpiw90_C_mean  auroc_ge45_mean
                     transformer       0.0370      0.0011      0.0213      -0.0016                     0.4225          NaN            NaN              NaN
                            lstm       0.0394      0.0007      0.0226      -0.0017                     0.3851          NaN            NaN              NaN
                             gru       0.0402      0.0010      0.0231      -0.0037                     0.3730          NaN            NaN              NaN
                     physics_gru       0.0416      0.0005      0.0226      -0.0040                     0.3500       0.9317         0.1170              NaN
                   adaptive_gate       0.0434      0.0002      0.0236      -0.0067                     0.3220       0.9521         0.1403              NaN
                hybrid_conformal       0.0434      0.0003      0.0236      -0.0067                     0.3219       0.9522         0.1404              NaN
hist_gradient_boosting_increment       0.0443      0.0003      0.0242      -0.0076                     0.3083          NaN            NaN              NaN
           extra_trees_increment       0.0452      0.0003      0.0244      -0.0081                     0.2940          NaN            NaN              NaN
                 ridge_increment       0.0602      0.0001      0.0416      -0.0137                     0.0598          NaN            NaN              NaN
                     persistence       0.0640      0.0000      0.0324       0.0002                     0.0000          NaN            NaN              NaN
```
