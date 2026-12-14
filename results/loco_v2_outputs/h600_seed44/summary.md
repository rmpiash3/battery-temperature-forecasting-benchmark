# Leave-one-cell-out / leave-one-protocol-out, Oxford, h = 600 s, seed 44

## RMSE across folds

```
scheme                            model  folds  rmse_mean_C  rmse_min_C  rmse_max_C  skill_mean  skill_min  bias_mean_C
  LOCO            extra_trees_increment      6       0.1948      0.0765      0.4038      0.4674     0.2668      -0.0045
  LOCO                             lstm      6       0.1951      0.0734      0.3704      0.4836     0.2946      -0.0119
  LOCO                              gru      6       0.2045      0.0741      0.3947      0.4614     0.2606      -0.0081
  LOCO hist_gradient_boosting_increment      6       0.2059      0.0734      0.4633      0.4617     0.2494      -0.0064
  LOCO                 hybrid_conformal      6       0.2060      0.0740      0.4261      0.4670     0.2637      -0.0025
  LOCO                      transformer      6       0.2089      0.0733      0.4276      0.4482     0.2187      -0.0017
  LOCO                    adaptive_gate      6       0.2989      0.0783      0.8112      0.3816     0.2617      -0.0128
  LOCO                      physics_gru      6       0.3189      0.0789      0.8176      0.3440     0.2374      -0.0180
  LOCO                  ridge_increment      6       0.3999      0.1186      0.8196      0.0526    -0.3330      -0.0068
  LOCO                      persistence      6       0.5038      0.1375      1.1959      0.0000     0.0000       0.0041
  LOPO                              gru      3       0.4051      0.0895      0.8737      0.1555    -0.1414      -0.0338
  LOPO                 hybrid_conformal      3       0.4088      0.1037      0.9199      0.1836     0.0824      -0.0219
  LOPO                    adaptive_gate      3       0.4097      0.0952      0.9324      0.2012     0.0873      -0.0041
  LOPO            extra_trees_increment      3       0.4109      0.1073      0.9210      0.1723     0.0745      -0.0295
  LOPO hist_gradient_boosting_increment      3       0.4172      0.1040      0.9268      0.1535     0.0001      -0.0096
  LOPO                      physics_gru      3       0.4186      0.0988      0.9370      0.1641     0.0045      -0.0110
  LOPO                             lstm      3       0.4191      0.0898      0.9205      0.1488    -0.1181      -0.0416
  LOPO                      transformer      3       0.4228      0.0901      0.9313      0.1450    -0.1181      -0.0365
  LOPO                  ridge_increment      3       0.4506      0.1361      0.9095     -0.0445    -0.3865       0.0077
  LOPO                      persistence      3       0.4995      0.1440      1.1337      0.0000     0.0000       0.0046
```

## Paired bootstrap tally (significant at 95 %)

```
scheme                            model             reference  folds  better_sig  worse_sig  mean_diff_C
  LOCO                    adaptive_gate extra_trees_increment      6           2          3       0.1041
  LOCO                    adaptive_gate           persistence      6           6          0      -0.2049
  LOCO            extra_trees_increment           persistence      6           6          0      -0.3090
  LOCO                              gru extra_trees_increment      6           3          2       0.0096
  LOCO                              gru           persistence      6           6          0      -0.2993
  LOCO hist_gradient_boosting_increment extra_trees_increment      6           2          3       0.0111
  LOCO hist_gradient_boosting_increment           persistence      6           6          0      -0.2978
  LOCO                 hybrid_conformal extra_trees_increment      6           3          2       0.0112
  LOCO                 hybrid_conformal           persistence      6           6          0      -0.2978
  LOCO                             lstm extra_trees_increment      6           4          2       0.0003
  LOCO                             lstm           persistence      6           6          0      -0.3086
  LOCO                      physics_gru extra_trees_increment      6           1          5       0.1241
  LOCO                      physics_gru           persistence      6           6          0      -0.1849
  LOCO                  ridge_increment extra_trees_increment      6           0          6       0.2051
  LOCO                  ridge_increment           persistence      6           3          2      -0.1039
  LOCO                      transformer extra_trees_increment      6           2          4       0.0140
  LOCO                      transformer           persistence      6           6          0      -0.2949
  LOPO                    adaptive_gate extra_trees_increment      3           2          1      -0.0012
  LOPO                    adaptive_gate           persistence      3           3          0      -0.0898
  LOPO            extra_trees_increment           persistence      3           3          0      -0.0886
  LOPO                              gru extra_trees_increment      3           2          1      -0.0058
  LOPO                              gru           persistence      3           2          1      -0.0944
  LOPO hist_gradient_boosting_increment extra_trees_increment      3           0          2       0.0063
  LOPO hist_gradient_boosting_increment           persistence      3           2          0      -0.0823
  LOPO                 hybrid_conformal extra_trees_increment      3           2          0      -0.0022
  LOPO                 hybrid_conformal           persistence      3           3          0      -0.0908
  LOPO                             lstm extra_trees_increment      3           1          1       0.0082
  LOPO                             lstm           persistence      3           2          1      -0.0804
  LOPO                      physics_gru extra_trees_increment      3           1          2       0.0076
  LOPO                      physics_gru           persistence      3           2          0      -0.0810
  LOPO                  ridge_increment extra_trees_increment      3           1          2       0.0397
  LOPO                  ridge_increment           persistence      3           2          1      -0.0489
  LOPO                      transformer extra_trees_increment      3           1          2       0.0119
  LOPO                      transformer           persistence      3           2          1      -0.0768
```

## Cross-cell conformal calibration of the gate std

```
{
 "std_scale_pooled_6cells": 0.716727716416288,
 "persistence_q90_pooled_C": 0.7424461364746094
}
```

```
held_out_cell  std_scale_from_other_cells  picp90_gate  mpiw90_gate_C  picp90_persistence_conformal  mpiw90_persistence_conformal_C
    BMP_cell1                      0.7835       0.9953         0.7649                        0.9960                          1.7073
    BMP_cell2                      0.7789       0.9896         0.6244                        0.9961                          1.7077
    BMR_cell1                      0.6566       0.7884         0.8491                        0.6374                          1.0035
    BMR_cell2                      0.6899       0.8514         0.8346                        0.6163                          0.9728
    SPM_cell1                      0.6812       0.8358         0.3137                        0.9886                          1.6882
    SPM_cell2                      0.7064       0.8820         0.3267                        0.9870                          1.6842
```
