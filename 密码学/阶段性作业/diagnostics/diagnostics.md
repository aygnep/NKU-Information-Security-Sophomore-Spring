# k-错线性逼近诊断记录

本报告只统计候选分布，不覆盖 `results.json`。

## 说明

- `best_period_p` 和 `power2_period_p` 都是取周期模式后截取前 1000 位，再用 BM 对这 1000 位计算线性复杂度。
- 因此候选 LC 不一定等于周期长度。比如周期 128 的前 1000 位可能由更低阶递推生成，BM 得到 127、71 或更低都正常；它反映的是有限前缀的线性复杂度，而不是简单的 period 数值。
- recurrence 候选使用当前 `recurrence_search` 的 taps 生成方式，并按指定 LC 目标做贪心解码诊断。

## 序列 1

### 当前最优结果

| sequence_id | source | k | LC | k+LC | score |
|---:|---|---:|---:|---:|---:|
| 1 | `current_best_period_45` | 402 | 38 | 440 | 0.772727 |

### 周期候选 Top 20

| sequence_id | source | k | LC | k+LC | score |
|---:|---|---:|---:|---:|---:|
| 1 | `best_period_45` | 402 | 38 | 440 | 0.772727 |
| 1 | `best_period_27` | 423 | 26 | 449 | 0.727171 |
| 1 | `best_period_31` | 419 | 30 | 449 | 0.727171 |
| 1 | `best_period_51` | 399 | 50 | 449 | 0.727171 |
| 1 | `best_period_93` | 361 | 88 | 449 | 0.727171 |
| 1 | `best_period_57` | 393 | 57 | 450 | 0.722222 |
| 1 | `best_period_68` | 383 | 67 | 450 | 0.722222 |
| 1 | `best_period_111` | 340 | 110 | 450 | 0.722222 |
| 1 | `best_period_53` | 400 | 52 | 452 | 0.712389 |
| 1 | `best_period_59` | 394 | 59 | 453 | 0.707506 |
| 1 | `best_period_29` | 426 | 28 | 454 | 0.702643 |
| 1 | `best_period_65` | 391 | 64 | 455 | 0.697802 |
| 1 | `best_period_67` | 388 | 67 | 455 | 0.697802 |
| 1 | `best_period_81` | 377 | 78 | 455 | 0.697802 |
| 1 | `best_period_62` | 394 | 62 | 456 | 0.692982 |
| 1 | `best_period_15` | 444 | 13 | 457 | 0.688184 |
| 1 | `best_period_22` | 435 | 22 | 457 | 0.688184 |
| 1 | `best_period_44` | 413 | 44 | 457 | 0.688184 |
| 1 | `best_period_54` | 407 | 50 | 457 | 0.688184 |
| 1 | `best_period_79` | 378 | 79 | 457 | 0.688184 |

### recurrence 候选 Top 20

| sequence_id | source | k | LC | k+LC | score |
|---:|---|---:|---:|---:|---:|
| 1 | `recurrence_lc80_random_taps_1,79,80` | 378 | 79 | 457 | 0.688184 |
| 1 | `recurrence_lc32_fixed_taps_32` | 429 | 32 | 461 | 0.669197 |
| 1 | `recurrence_lc64_fixed_taps_64` | 398 | 63 | 461 | 0.669197 |
| 1 | `recurrence_lc40_fixed_taps_40` | 429 | 36 | 465 | 0.650538 |
| 1 | `recurrence_lc48_fixed_taps_48` | 420 | 46 | 466 | 0.645923 |
| 1 | `recurrence_lc112_fixed_taps_112` | 366 | 110 | 476 | 0.600840 |
| 1 | `recurrence_lc32_random_taps_1,5,6,8,10,17,20,23,32` | 448 | 30 | 478 | 0.592050 |
| 1 | `recurrence_lc96_fixed_taps_96` | 384 | 94 | 478 | 0.592050 |
| 1 | `recurrence_lc40_random_taps_1,10,15,20,24,30,40` | 441 | 38 | 479 | 0.587683 |
| 1 | `recurrence_lc32_fixed_taps_1,10,21,32` | 452 | 32 | 484 | 0.566116 |
| 1 | `recurrence_lc32_fixed_taps_1,16,32` | 452 | 32 | 484 | 0.566116 |
| 1 | `recurrence_lc32_fixed_taps_1,32` | 452 | 32 | 484 | 0.566116 |
| 1 | `recurrence_lc32_random_taps_1,8,10,26,32` | 454 | 31 | 485 | 0.561856 |
| 1 | `recurrence_lc32_random_taps_1,7,12,14,15,17,18,22,32` | 453 | 32 | 485 | 0.561856 |
| 1 | `recurrence_lc32_random_taps_1,11,32` | 456 | 30 | 486 | 0.557613 |
| 1 | `recurrence_lc40_fixed_taps_1,13,26,40` | 450 | 38 | 488 | 0.549180 |
| 1 | `recurrence_lc32_random_taps_1,14,17,27,32` | 457 | 32 | 489 | 0.544990 |
| 1 | `recurrence_lc40_random_taps_1,4,30,37,40` | 456 | 34 | 490 | 0.540816 |
| 1 | `recurrence_lc40_random_taps_1,17,33,39,40` | 454 | 36 | 490 | 0.540816 |
| 1 | `recurrence_lc80_fixed_taps_80` | 410 | 80 | 490 | 0.540816 |

### 判断

周期信号存在，但目前主要仍是低 LC 周期近似，距离没有降下来；需要在周期模型里引入更强的约束或分段结构。

## 序列 2

### 当前最优结果

| sequence_id | source | k | LC | k+LC | score |
|---:|---|---:|---:|---:|---:|
| 2 | `current_best_period_68` | 385 | 51 | 436 | 1.587156 |

### 周期候选 Top 20

| sequence_id | source | k | LC | k+LC | score |
|---:|---|---:|---:|---:|---:|
| 2 | `best_period_68` | 385 | 51 | 436 | 1.587156 |
| 2 | `best_period_37` | 405 | 37 | 442 | 1.524887 |
| 2 | `best_period_14` | 433 | 12 | 445 | 1.494382 |
| 2 | `best_period_74` | 373 | 72 | 445 | 1.494382 |
| 2 | `best_period_56` | 393 | 55 | 448 | 1.464286 |
| 2 | `best_period_28` | 421 | 28 | 449 | 1.454343 |
| 2 | `best_period_73` | 378 | 72 | 450 | 1.444444 |
| 2 | `best_period_75` | 376 | 74 | 450 | 1.444444 |
| 2 | `best_period_107` | 343 | 107 | 450 | 1.444444 |
| 2 | `best_period_8` | 444 | 7 | 451 | 1.434590 |
| 2 | `best_period_24` | 428 | 24 | 452 | 1.424779 |
| 2 | `best_period_29` | 423 | 29 | 452 | 1.424779 |
| 2 | `best_period_34` | 418 | 34 | 452 | 1.424779 |
| 2 | `best_period_43` | 410 | 42 | 452 | 1.424779 |
| 2 | `best_period_51` | 403 | 49 | 452 | 1.424779 |
| 2 | `best_period_17` | 436 | 17 | 453 | 1.415011 |
| 2 | `best_period_32` | 421 | 32 | 453 | 1.415011 |
| 2 | `best_period_49` | 405 | 48 | 453 | 1.415011 |
| 2 | `best_period_91` | 366 | 87 | 453 | 1.415011 |
| 2 | `best_period_16` | 439 | 16 | 455 | 1.395604 |

### recurrence 候选 Top 20

| sequence_id | source | k | LC | k+LC | score |
|---:|---|---:|---:|---:|---:|
| 2 | `recurrence_lc32_fixed_taps_32` | 421 | 31 | 452 | 1.424779 |
| 2 | `recurrence_lc40_fixed_taps_40` | 418 | 39 | 457 | 1.376368 |
| 2 | `recurrence_lc64_fixed_taps_64` | 393 | 64 | 457 | 1.376368 |
| 2 | `recurrence_lc48_fixed_taps_48` | 410 | 48 | 458 | 1.366812 |
| 2 | `recurrence_lc112_fixed_taps_112` | 353 | 112 | 465 | 1.301075 |
| 2 | `recurrence_lc32_fixed_taps_1,32` | 437 | 32 | 469 | 1.264392 |
| 2 | `recurrence_lc80_fixed_taps_80` | 392 | 77 | 469 | 1.264392 |
| 2 | `recurrence_lc96_fixed_taps_96` | 383 | 95 | 478 | 1.184100 |
| 2 | `recurrence_lc128_fixed_taps_128` | 353 | 125 | 478 | 1.184100 |
| 2 | `recurrence_lc32_random_taps_1,9,11,13,16,18,28,31,32` | 448 | 31 | 479 | 1.175365 |
| 2 | `recurrence_lc48_random_taps_1,22,48` | 433 | 47 | 480 | 1.166667 |
| 2 | `recurrence_lc32_random_taps_1,3,8,9,14,15,17,26,32` | 454 | 31 | 485 | 1.123711 |
| 2 | `recurrence_lc32_random_taps_1,17,28,31,32` | 457 | 31 | 488 | 1.098361 |
| 2 | `recurrence_lc40_random_taps_1,14,21,29,40` | 449 | 39 | 488 | 1.098361 |
| 2 | `recurrence_lc32_random_taps_1,6,13,14,16,20,24,25,32` | 457 | 32 | 489 | 1.089980 |
| 2 | `recurrence_lc48_fixed_taps_1,16,32,48` | 441 | 48 | 489 | 1.089980 |
| 2 | `recurrence_lc32_fixed_taps_1,2,32` | 458 | 32 | 490 | 1.081633 |
| 2 | `recurrence_lc32_random_taps_1,27,32` | 459 | 32 | 491 | 1.073320 |
| 2 | `recurrence_lc32_fixed_taps_1,10,21,32` | 460 | 32 | 492 | 1.065041 |
| 2 | `recurrence_lc48_random_taps_1,3,11,19,22,26,48` | 445 | 48 | 493 | 1.056795 |

### 判断

周期信号存在，但目前主要仍是低 LC 周期近似，距离没有降下来；需要在周期模型里引入更强的约束或分段结构。

## 序列 3

### 当前最优结果

| sequence_id | source | k | LC | k+LC | score |
|---:|---|---:|---:|---:|---:|
| 3 | `current_best_period_34` | 405 | 32 | 437 | 2.364989 |

### 周期候选 Top 20

| sequence_id | source | k | LC | k+LC | score |
|---:|---|---:|---:|---:|---:|
| 3 | `best_period_34` | 405 | 32 | 437 | 2.364989 |
| 3 | `best_period_23` | 422 | 22 | 444 | 2.256757 |
| 3 | `best_period_28` | 416 | 28 | 444 | 2.256757 |
| 3 | `best_period_56` | 394 | 52 | 446 | 2.226457 |
| 3 | `best_period_68` | 379 | 67 | 446 | 2.226457 |
| 3 | `best_period_50` | 400 | 48 | 448 | 2.196429 |
| 3 | `best_period_12` | 439 | 10 | 449 | 2.181514 |
| 3 | `best_period_38` | 411 | 38 | 449 | 2.181514 |
| 3 | `best_period_53` | 396 | 53 | 449 | 2.181514 |
| 3 | `best_period_41` | 409 | 41 | 450 | 2.166667 |
| 3 | `best_period_46` | 404 | 46 | 450 | 2.166667 |
| 3 | `best_period_84` | 372 | 78 | 450 | 2.166667 |
| 3 | `best_period_24` | 427 | 24 | 451 | 2.151885 |
| 3 | `best_period_33` | 421 | 31 | 452 | 2.137168 |
| 3 | `best_period_43` | 409 | 43 | 452 | 2.137168 |
| 3 | `best_period_67` | 385 | 67 | 452 | 2.137168 |
| 3 | `best_period_77` | 376 | 77 | 453 | 2.122517 |
| 3 | `best_period_86` | 367 | 86 | 453 | 2.122517 |
| 3 | `best_period_17` | 438 | 16 | 454 | 2.107930 |
| 3 | `best_period_51` | 404 | 50 | 454 | 2.107930 |

### recurrence 候选 Top 20

| sequence_id | source | k | LC | k+LC | score |
|---:|---|---:|---:|---:|---:|
| 3 | `recurrence_lc48_fixed_taps_48` | 409 | 43 | 452 | 2.137168 |
| 3 | `recurrence_lc32_random_taps_1,3,14,31,32` | 432 | 29 | 461 | 2.007592 |
| 3 | `recurrence_lc40_fixed_taps_40` | 426 | 35 | 461 | 2.007592 |
| 3 | `recurrence_lc32_fixed_taps_32` | 439 | 31 | 470 | 1.882979 |
| 3 | `recurrence_lc80_random_taps_1,79,80` | 391 | 80 | 471 | 1.869427 |
| 3 | `recurrence_lc96_fixed_taps_96` | 377 | 94 | 471 | 1.869427 |
| 3 | `recurrence_lc112_fixed_taps_112` | 359 | 112 | 471 | 1.869427 |
| 3 | `recurrence_lc32_random_taps_1,10,22,23,26,30,32` | 445 | 31 | 476 | 1.802521 |
| 3 | `recurrence_lc40_random_taps_1,37,40` | 437 | 39 | 476 | 1.802521 |
| 3 | `recurrence_lc32_fixed_taps_1,32` | 445 | 32 | 477 | 1.789308 |
| 3 | `recurrence_lc80_fixed_taps_80` | 400 | 79 | 479 | 1.763048 |
| 3 | `recurrence_lc32_fixed_taps_1,10,21,32` | 449 | 32 | 481 | 1.737006 |
| 3 | `recurrence_lc32_random_taps_1,18,32` | 453 | 31 | 484 | 1.698347 |
| 3 | `recurrence_lc40_random_taps_1,31,40` | 453 | 32 | 485 | 1.685567 |
| 3 | `recurrence_lc64_fixed_taps_64` | 423 | 62 | 485 | 1.685567 |
| 3 | `recurrence_lc40_random_taps_1,4,8,18,23,25,40` | 447 | 39 | 486 | 1.672840 |
| 3 | `recurrence_lc32_random_taps_1,3,32` | 456 | 32 | 488 | 1.647541 |
| 3 | `recurrence_lc32_fixed_taps_1,2,32` | 458 | 32 | 490 | 1.622449 |
| 3 | `recurrence_lc32_fixed_taps_1,16,32` | 460 | 31 | 491 | 1.609980 |
| 3 | `recurrence_lc32_random_taps_1,6,17,18,21,24,30,31,32` | 460 | 31 | 491 | 1.609980 |

### 判断

周期信号存在，但目前主要仍是低 LC 周期近似，距离没有降下来；需要在周期模型里引入更强的约束或分段结构。

## 序列 6

### 当前最优结果

| sequence_id | source | k | LC | k+LC | score |
|---:|---|---:|---:|---:|---:|
| 6 | `current_best_period_54` | 387 | 49 | 436 | 4.761468 |

### 周期候选 Top 20

| sequence_id | source | k | LC | k+LC | score |
|---:|---|---:|---:|---:|---:|
| 6 | `best_period_54` | 387 | 49 | 436 | 4.761468 |
| 6 | `best_period_62` | 375 | 62 | 437 | 4.729977 |
| 6 | `best_period_27` | 414 | 27 | 441 | 4.605442 |
| 6 | `best_period_31` | 411 | 30 | 441 | 4.605442 |
| 6 | `best_period_50` | 393 | 50 | 443 | 4.544018 |
| 6 | `best_period_57` | 386 | 57 | 443 | 4.544018 |
| 6 | `best_period_46` | 399 | 46 | 445 | 4.483146 |
| 6 | `best_period_101` | 345 | 100 | 445 | 4.483146 |
| 6 | `best_period_19` | 430 | 18 | 448 | 4.392857 |
| 6 | `best_period_25` | 423 | 25 | 448 | 4.392857 |
| 6 | `best_period_49` | 399 | 49 | 448 | 4.392857 |
| 6 | `best_period_91` | 359 | 90 | 449 | 4.363029 |
| 6 | `best_period_34` | 417 | 33 | 450 | 4.333333 |
| 6 | `best_period_37` | 413 | 37 | 450 | 4.333333 |
| 6 | `best_period_61` | 390 | 60 | 450 | 4.333333 |
| 6 | `best_period_78` | 372 | 78 | 450 | 4.333333 |
| 6 | `best_period_39` | 414 | 38 | 452 | 4.274336 |
| 6 | `best_period_72` | 381 | 71 | 452 | 4.274336 |
| 6 | `best_period_38` | 417 | 37 | 454 | 4.215859 |
| 6 | `best_period_41` | 414 | 40 | 454 | 4.215859 |

### recurrence 候选 Top 20

| sequence_id | source | k | LC | k+LC | score |
|---:|---|---:|---:|---:|---:|
| 6 | `recurrence_lc32_random_taps_1,31,32` | 411 | 30 | 441 | 4.605442 |
| 6 | `recurrence_lc48_fixed_taps_48` | 415 | 44 | 459 | 4.071895 |
| 6 | `recurrence_lc32_fixed_taps_32` | 428 | 32 | 460 | 4.043478 |
| 6 | `recurrence_lc96_fixed_taps_96` | 369 | 96 | 465 | 3.903226 |
| 6 | `recurrence_lc40_fixed_taps_40` | 426 | 40 | 466 | 3.875536 |
| 6 | `recurrence_lc64_fixed_taps_64` | 404 | 64 | 468 | 3.820513 |
| 6 | `recurrence_lc32_fixed_taps_1,32` | 439 | 32 | 471 | 3.738854 |
| 6 | `recurrence_lc112_fixed_taps_112` | 369 | 109 | 478 | 3.552301 |
| 6 | `recurrence_lc32_random_taps_1,12,32` | 450 | 31 | 481 | 3.474012 |
| 6 | `recurrence_lc32_random_taps_1,5,10,18,22,30,32` | 449 | 32 | 481 | 3.474012 |
| 6 | `recurrence_lc80_fixed_taps_80` | 401 | 80 | 481 | 3.474012 |
| 6 | `recurrence_lc40_random_taps_1,2,10,13,16,27,32,35,40` | 446 | 37 | 483 | 3.422360 |
| 6 | `recurrence_lc40_random_taps_1,38,40` | 443 | 40 | 483 | 3.422360 |
| 6 | `recurrence_lc48_fixed_taps_1,48` | 435 | 48 | 483 | 3.422360 |
| 6 | `recurrence_lc32_random_taps_1,29,32` | 453 | 32 | 485 | 3.371134 |
| 6 | `recurrence_lc32_fixed_taps_1,2,32` | 456 | 31 | 487 | 3.320329 |
| 6 | `recurrence_lc48_fixed_taps_1,16,32,48` | 442 | 48 | 490 | 3.244898 |
| 6 | `recurrence_lc32_fixed_taps_1,10,21,32` | 459 | 32 | 491 | 3.219959 |
| 6 | `recurrence_lc128_fixed_taps_128` | 363 | 128 | 491 | 3.219959 |
| 6 | `recurrence_lc32_random_taps_1,6,7,9,16,26,29,30,32` | 461 | 31 | 492 | 3.195122 |

### 判断

周期信号存在，但目前主要仍是低 LC 周期近似，距离没有降下来；需要在周期模型里引入更强的约束或分段结构。

## 序列 7

### 当前最优结果

| sequence_id | source | k | LC | k+LC | score |
|---:|---|---:|---:|---:|---:|
| 7 | `current_lfsr_lc40_random_taps_1,39,40` | 393 | 36 | 429 | 5.817016 |

### 周期候选 Top 20

| sequence_id | source | k | LC | k+LC | score |
|---:|---|---:|---:|---:|---:|
| 7 | `best_period_39` | 393 | 39 | 432 | 5.703704 |
| 7 | `best_period_14` | 424 | 13 | 437 | 5.518307 |
| 7 | `best_period_50` | 390 | 50 | 440 | 5.409091 |
| 7 | `best_period_28` | 421 | 22 | 443 | 5.301354 |
| 7 | `best_period_51` | 394 | 50 | 444 | 5.265766 |
| 7 | `best_period_65` | 380 | 64 | 444 | 5.265766 |
| 7 | `best_period_42` | 407 | 38 | 445 | 5.230337 |
| 7 | `best_period_56` | 396 | 52 | 448 | 5.125000 |
| 7 | `best_period_73` | 376 | 73 | 449 | 5.090200 |
| 7 | `best_period_100` | 350 | 99 | 449 | 5.090200 |
| 7 | `best_period_70` | 382 | 68 | 450 | 5.055556 |
| 7 | `best_period_27` | 426 | 25 | 451 | 5.021064 |
| 7 | `best_period_78` | 374 | 77 | 451 | 5.021064 |
| 7 | `best_period_57` | 396 | 56 | 452 | 4.986726 |
| 7 | `best_period_91` | 363 | 90 | 453 | 4.952539 |
| 7 | `best_period_25` | 430 | 24 | 454 | 4.918502 |
| 7 | `best_period_84` | 382 | 72 | 454 | 4.918502 |
| 7 | `best_period_55` | 400 | 55 | 455 | 4.884615 |
| 7 | `best_period_61` | 394 | 61 | 455 | 4.884615 |
| 7 | `best_period_101` | 355 | 100 | 455 | 4.884615 |

### recurrence 候选 Top 20

| sequence_id | source | k | LC | k+LC | score |
|---:|---|---:|---:|---:|---:|
| 7 | `recurrence_lc112_fixed_taps_112` | 347 | 109 | 456 | 4.850877 |
| 7 | `recurrence_lc64_fixed_taps_64` | 409 | 63 | 472 | 4.330508 |
| 7 | `recurrence_lc32_fixed_taps_1,32` | 444 | 32 | 476 | 4.205882 |
| 7 | `recurrence_lc48_fixed_taps_48` | 429 | 47 | 476 | 4.205882 |
| 7 | `recurrence_lc40_fixed_taps_40` | 437 | 40 | 477 | 4.175052 |
| 7 | `recurrence_lc32_fixed_taps_32` | 451 | 32 | 483 | 3.992754 |
| 7 | `recurrence_lc40_random_taps_1,20,21,26,27,28,31,36,40` | 443 | 40 | 483 | 3.992754 |
| 7 | `recurrence_lc96_fixed_taps_96` | 388 | 95 | 483 | 3.992754 |
| 7 | `recurrence_lc32_random_taps_1,16,23,30,32` | 454 | 30 | 484 | 3.962810 |
| 7 | `recurrence_lc32_random_taps_1,4,15,26,32` | 455 | 32 | 487 | 3.873717 |
| 7 | `recurrence_lc32_random_taps_1,10,14,28,32` | 456 | 32 | 488 | 3.844262 |
| 7 | `recurrence_lc80_fixed_taps_80` | 408 | 80 | 488 | 3.844262 |
| 7 | `recurrence_lc32_random_taps_1,27,32` | 459 | 30 | 489 | 3.814928 |
| 7 | `recurrence_lc40_random_taps_1,3,10,21,23,33,34,39,40` | 450 | 40 | 490 | 3.785714 |
| 7 | `recurrence_lc40_random_taps_1,5,18,24,33,38,40` | 455 | 36 | 491 | 3.756619 |
| 7 | `recurrence_lc40_fixed_taps_1,40` | 451 | 40 | 491 | 3.756619 |
| 7 | `recurrence_lc48_fixed_taps_1,16,32,48` | 443 | 48 | 491 | 3.756619 |
| 7 | `recurrence_lc32_fixed_taps_1,2,32` | 461 | 31 | 492 | 3.727642 |
| 7 | `recurrence_lc32_fixed_taps_1,10,21,32` | 460 | 32 | 492 | 3.727642 |
| 7 | `recurrence_lc40_fixed_taps_1,13,26,40` | 454 | 38 | 492 | 3.727642 |

### 判断

周期信号存在，但目前主要仍是低 LC 周期近似，距离没有降下来；需要在周期模型里引入更强的约束或分段结构。
