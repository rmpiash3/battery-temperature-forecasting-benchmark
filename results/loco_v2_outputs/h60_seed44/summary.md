# Leave-one-cell-out / leave-one-protocol-out, Oxford, h = 60 s, seed 44

## RMSE across folds

```
scheme                            model  folds  rmse_mean_C  rmse_min_C  rmse_max_C  skill_mean  skill_min  bias_mean_C
  LOCO                      transformer      6       0.0639      0.0342      0.1026      0.4905     0.3160      -0.0009
  LOCO                              gru      6       0.0648      0.0349      0.0995      0.4766     0.2738      -0.0028
  LOCO                             lstm      6       0.0659      0.0344      0.1081      0.4745     0.2678      -0.0004
  LOCO                 hybrid_conformal      6       0.0695      0.0382      0.1155      0.4493     0.3056      -0.0004
  LOCO            extra_trees_increment      6       0.0697      0.0390      0.1148      0.4437     0.3062      -0.0006
  LOCO hist_gradient_boosting_increment      6       0.0709      0.0383      0.1182      0.4399     0.2801      -0.0012
  LOCO                    adaptive_gate      6       0.0826      0.0390      0.1733      0.4005     0.3064      -0.0018
  LOCO                      physics_gru      6       0.0859      0.0400      0.1736      0.3695     0.2193      -0.0030
  LOCO                  ridge_increment      6       0.1105      0.0554      0.1900      0.1716     0.0434      -0.0013
  LOCO                      persistence      6       0.1466      0.0618      0.2809      0.0000     0.0000       0.0046
  LOPO                 hybrid_conformal      3       0.1023      0.0433      0.1899      0.2946     0.2565       0.0019
  LOPO                             lstm      3       0.1036      0.0383      0.1948      0.3010     0.2143      -0.0043
  LOPO            extra_trees_increment      3       0.1037      0.0440      0.1936      0.2865     0.2565      -0.0013
  LOPO hist_gradient_boosting_increment      3       0.1045      0.0438      0.1956      0.2838     0.2517       0.0084
  LOPO                              gru      3       0.1058      0.0391      0.1960      0.2796     0.1673      -0.0082
  LOPO                    adaptive_gate      3       0.1090      0.0429      0.2105      0.2718     0.2366       0.0002
  LOPO                      transformer      3       0.1103      0.0371      0.2195      0.2888     0.2037      -0.0106
  LOPO                      physics_gru      3       0.1141      0.0463      0.2103      0.2137     0.1338      -0.0015
  LOPO                  ridge_increment      3       0.1202      0.0594      0.2088      0.1235     0.0627      -0.0029
  LOPO                      persistence      3       0.1460      0.0634      0.2757      0.0000     0.0000       0.0051
```

## Paired bootstrap tally (significant at 95 %)

```
scheme                            model             reference  folds  better_sig  worse_sig  mean_diff_C
  LOCO                    adaptive_gate extra_trees_increment      6           2          2       0.0129
  LOCO                    adaptive_gate           persistence      6           6          0      -0.0640
  LOCO            extra_trees_increment           persistence      6           6          0      -0.0768
  LOCO                              gru extra_trees_increment      6           5          1      -0.0049
  LOCO                              gru           persistence      6           6          0      -0.0818
  LOCO hist_gradient_boosting_increment extra_trees_increment      6           3          3       0.0012
  LOCO hist_gradient_boosting_increment           persistence      6           6          0      -0.0756
  LOCO                 hybrid_conformal extra_trees_increment      6           3          2      -0.0002
  LOCO                 hybrid_conformal           persistence      6           6          0      -0.0770
  LOCO                             lstm extra_trees_increment      6           5          1      -0.0038
  LOCO                             lstm           persistence      6           6          0      -0.0806
  LOCO                      physics_gru extra_trees_increment      6           1          5       0.0162
  LOCO                      physics_gru           persistence      6           6          0      -0.0606
  LOCO                  ridge_increment extra_trees_increment      6           0          6       0.0408
  LOCO                  ridge_increment           persistence      6           6          0      -0.0361
  LOCO                      transformer extra_trees_increment      6           6          0      -0.0058
  LOCO                      transformer           persistence      6           6          0      -0.0826
  LOPO                    adaptive_gate extra_trees_increment      3           1          1       0.0053
  LOPO                    adaptive_gate           persistence      3           3          0      -0.0370
  LOPO            extra_trees_increment           persistence      3           3          0      -0.0423
  LOPO                              gru extra_trees_increment      3           1          2       0.0021
  LOPO                              gru           persistence      3           3          0      -0.0402
  LOPO hist_gradient_boosting_increment extra_trees_increment      3           0          1       0.0007
  LOPO hist_gradient_boosting_increment           persistence      3           3          0      -0.0415
  LOPO                 hybrid_conformal extra_trees_increment      3           2          0      -0.0015
  LOPO                 hybrid_conformal           persistence      3           3          0      -0.0437
  LOPO                             lstm extra_trees_increment      3           1          1      -0.0001
  LOPO                             lstm           persistence      3           3          0      -0.0424
  LOPO                      physics_gru extra_trees_increment      3           0          3       0.0103
  LOPO                      physics_gru           persistence      3           3          0      -0.0319
  LOPO                  ridge_increment extra_trees_increment      3           0          3       0.0165
  LOPO                  ridge_increment           persistence      3           3          0      -0.0258
  LOPO                      transformer extra_trees_increment      3           1          1       0.0066
  LOPO                      transformer           persistence      3           3          0      -0.0357
```

## Cross-cell conformal calibration of the gate std

```
{
 "std_scale_pooled_6cells": 0.7824844343328982,
 "persistence_q90_pooled_C": 0.26688842773437504
}
```

```
held_out_cell  std_scale_from_other_cells  picp90_gate  mpiw90_gate_C  picp90_persistence_conformal  mpiw90_persistence_conformal_C
    BMP_cell1                      0.8504       0.9915         0.2885                        0.9931                          0.6109
    BMP_cell2                      0.8463       0.9864         0.2650                        0.9919                          0.6097
    BMR_cell1                      0.7674       0.8763         0.3265                        0.6700                          0.3921
    BMR_cell2                      0.7717       0.8834         0.2758                        0.6654                          0.3896
    SPM_cell1                      0.6908       0.7474         0.0986                        0.9740                          0.5937
    SPM_cell2                      0.7604       0.8654         0.1248                        0.9719                          0.5919
```
