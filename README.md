# drone_gnss_guard

## 概要

ドローンがホームから離れすぎていないか、GNSSの測位結果を見張るノードです。
ドローンを操作するものではなく、GNSSの精度を良くするものでもありません。

## 動作確認環境

- ROS 2 Jazzy
- 追加で必要なROS以外のソフト：なし


## ビルドと実行

```bash
cd ~/ros2_ws
colcon build --packages-select drone_gnss_guard
source install/setup.bash
ros2 run drone_gnss_guard gnss_guard
```


## ノード

- `gnss_guard`
- 最初に受け取った正常な位置情報をホームにする
- ホームからの距離と、ホームへ戻る方角を出す


## トピックとサービス

### 購読

| トピック | 型 | 説明 |
| --- | --- | --- |
| `fix` | `sensor_msgs/msg/NavSatFix` | GNSSの位置情報 |

### 出版

| トピック | 型 | 説明 |
| --- | --- | --- |
| `~/status` | `std_msgs/msg/String` | 状態 |
| `~/distance_from_home` | `std_msgs/msg/Float64` | ホームからの距離（m） |
| `~/bearing_to_home` | `std_msgs/msg/Float64` | ホームへ戻る方角（度） |
| `~/inside_geofence` | `std_msgs/msg/Bool` | 上限距離の内側にいるかどうか |

### サービス

| サービス | 型 | 説明 |
| --- | --- | --- |
| `~/reset_home` | `std_srvs/srv/Trigger` | 今の位置をホームに決め直す |

## パラメータ

| パラメータ | 初期値 | 説明 |
| --- | --- | --- |
| `max_distance_m` | 100.0 | ホームからの最大距離（m） |
| `max_relative_altitude_m` | 50.0 | ホームからの最大高度差（m） |
| `warning_ratio` | 0.8 | 上限の何割で警告するか |
| `hysteresis` | 5.0 | 内側に戻ったと判定する余裕（m） |
| `fix_timeout_sec` | 3.0 | 位置情報が止まったと判定する時間（秒） |

## 状態

| 状態 | 意味 |
| --- | --- |
| `NO_HOME` | まだ位置情報を受け取っていない |
| `OK` | 通常の範囲 |
| `WARNING` | 距離か高度差が上限の8割以上 |
| `GNSS_LOST` | 位置情報が止まっている |

## 状態の意味

| 状態 | 意味 |

| --- | --- |

| `NO_HOME` | まだ位置情報を受け取っていない |

| `OK` | 通常の範囲 |

| `WARNING` | 距離か高度差が上限の8割以上 |

| `GNSS_LOST` | 位置情報が止まっている |



## テスト

```bash
cd ~/ros2_ws
colcon test --packages-select drone_gnss_guard
colcon test-result --verbose
```

## ライセンス

BSD-3-Clause

