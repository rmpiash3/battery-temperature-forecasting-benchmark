# Leave-one-cell-out / leave-one-protocol-out, Oxford, h = 600 s, seed 42

## RMSE across folds

```
scheme                            model  folds  rmse_mean_C  rmse_min_C  rmse_max_C  skill_mean  skill_min  bias_mean_C
  LOCO                              gru      6       0.1931      0.0759      0.3797      0.4649     0.2159       0.0023
  LOCO                             lstm      6       0.1951      0.0712      0.4307      0.4825     0.2903      -0.0072
  LOCO            extra_trees_increment      6       0.1974      0.0783      0.4133      0.4601     0.2692      -0.0048
  LOCO hist_gradient_boosting_increment      6       0.1981      0.0740      0.4099      0.4614     0.2271      -0.0063
  LOCO                      transformer      6       0.2031      0.0745      0.4160      0.4574     0.2162      -0.0083
  LOCO                 hybrid_conformal      6       0.2116      0.0763      0.4430      0.4580     0.2844      -0.0031
  LOCO                    adaptive_gate      6       0.3451      0.0806      0.8217      0.3382     0.2542      -0.0066
  LOCO                      physics_gru      6       0.3818      0.0775      0.9495      0.2805     0.1988      -0.0224
  LOCO                  ridge_increment      6       0.3990      0.1194      0.8191      0.0562    -0.3134      -0.0101
  LOCO                      persistence      6       0.5038      0.1375      1.1959      0.0000     0.0000       0.0041
  LOPO                              gru      3       0.4149      0.0866      0.8927      0.1364    -0.2019      -0.0321
  LOPO                 hybrid_conformal      3       0.4154      0.1090      0.9405      0.1742     0.1092      -0.0179
  LOPO            extra_trees_increment      3       0.4168      0.1111      0.9272      0.1503     0.0400      -0.0275
  LOPO                    adaptive_gate      3       0.4201      0.0949      0.9689      0.1991     0.1106      -0.0027
  LOPO                      transformer      3       0.4202      0.0866      0.8932      0.1132    -0.2713      -0.0236
  LOPO                             lstm      3       0.4243      0.0920      0.9119      0.1131    -0.2179      -0.0447
  LOPO hist_gradient_boosting_increment      3       0.4314      0.1109      0.9479      0.1094    -0.0662      -0.0110
  LOPO                      physics_gru      3       0.4340      0.1035      0.9715      0.1321    -0.0284      -0.0049
  LOPO                  ridge_increment      3       0.4530      0.1357      0.9142     -0.0493    -0.3996       0.0088
  LOPO                      persistence      3       0.4995      0.1440      1.1337      0.0000     0.0000       0.0046
```

## Paired bootstrap tally (significant at 95 %)

```
scheme                            model             reference  folds  better_sig  worse_sig  mean_diff_C
  LOCO                    adaptive_gate extra_trees_increment      6           2          2       0.1478
  LOCO                    adaptive_gate           persistence      6           6          0      -0.1586
  LOCO            extra_trees_increment           persistence      6           6          0      -0.3064
  LOCO                              gru extra_trees_increment      6           2          2      -0.0043
  LOCO                              gru           persistence      6           6          0      -0.3107
  LOCO hist_gradient_boosting_increment extra_trees_increment      6           1          2       0.0007
  LOCO hist_gradient_boosting_increment           persistence      6           6          0      -0.3057
  LOCO                 hybrid_conformal extra_trees_increment      6           4          2       0.0142
  LOCO                 hybrid_conformal           persistence      6           6          0      -0.2922
  LOCO                             lstm extra_trees_increment      6           4          1      -0.0023
  LOCO                             lstm           persistence      6           6          0      -0.3087
  LOCO                      physics_gru extra_trees_increment      6           0          4       0.1845
  LOCO                      physics_gru           persistence      6           6          0      -0.1219
  LOCO                  ridge_increment extra_trees_increment      6           0          6       0.2016
  LOCO                  ridge_increment           persistence      6           4          2      -0.1048
  LOCO                      transformer extra_trees_increment      6           1          2       0.0057
  LOCO                      transformer           persistence      6           6          0      -0.3007
  LOPO                    adaptive_gate extra_trees_increment      3           2          1       0.0033
  LOPO                    adaptive_gate           persistence      3           3          0      -0.0795
  LOPO            extra_trees_increment           persistence      3           3          0      -0.0828
  LOPO                              gru extra_trees_increment      3           2          1      -0.0018
  LOPO                              gru           persistence      3           2          1      -0.0846
  LOPO hist_gradient_boosting_increment extra_trees_increment      3           0          2       0.0146
  LOPO hist_gradient_boosting_increment           persistence      3           2          1      -0.0681
  LOPO                 hybrid_conformal extra_trees_increment      3           2          1      -0.0014
  LOPO                 hybrid_conformal           persistence      3           3          0      -0.0841
  LOPO                             lstm extra_trees_increment      3           2          1       0.0075
  LOPO                             lstm           persistence      3           2          1      -0.0753
  LOPO                      physics_gru extra_trees_increment      3           0          2       0.0173
  LOPO                      physics_gru           persistence      3           2          0      -0.0655
  LOPO                  ridge_increment extra_trees_increment      3           1          2       0.0362
  LOPO                  ridge_increment           persistence      3           2          1      -0.0465
  LOPO                      transformer extra_trees_increment      3           2          1       0.0034
  LOPO                      transformer           persistence      3           2          1      -0.0793
```

## Cross-cell conformal calibration of the gate std

```
{
 "std_scale_pooled_6cells": 0.7113765536573159,
 "persistence_q90_pooled_C": 0.7424461364746094
}
```

```
held_out_cell  std_scale_from_other_cells  picp90_gate  mpiw90_gate_C  picp90_persistence_conformal  mpiw90_persistence_conformal_C
    BMP_cell1                      0.7758       0.9945         0.7493                        0.9960                          1.7073
    BMP_cell2                      0.7711       0.9888         0.6207                        0.9961                          1.7077
    BMR_cell1                      0.6465       0.7785         0.9015                        0.6374                          1.0035
    BMR_cell2                      0.6930       0.8680         1.1601                        0.6163                          0.9728
    SPM_cell1                      0.6729       0.8328         0.3141                        0.9886                          1.6882
    SPM_cell2                      0.6994       0.8801         0.3193                        0.9870                          1.6842
```
