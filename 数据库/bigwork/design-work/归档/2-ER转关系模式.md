## 2-ER转关系模式  
```
player(
    player_id,
    nickname,
    trophies,
    arena,
    gold,
    gems,
    last_login
)
PK: player_id

```
  
## chest  
```
chest(
    chest_level,
    upgrade_rate
)
PK: chest_level

```
  
## card_rarity  
```
card_rarity(
    rarity_id,
    rarity_name
)
PK: rarity_id

```
  
## card  
```
card(
    card_id,
    card_name,
    elixir_cost,
    unlock_arena,
    rarity_id
)
PK: card_id
FK: rarity_id REFERENCES card_rarity(rarity_id)

```
  
## troop  
```
troop(
    card_id,
    hit_points,
    damage,
    attack_speed,
    targets_air
)
PK: card_id
FK: card_id REFERENCES card(card_id)

```
  
## building  
```
building(
    card_id,
    lifetime,
    hit_points,
    producible
)
PK: card_id
FK: card_id REFERENCES card(card_id)

```
  
## spell  
```
spell(
    card_id,
    radius,
    duration,
    damage
)
PK: card_id
FK: card_id REFERENCES card(card_id)

```
  
## ownership  
```
ownership(
    player_id,
    card_id,
    current_level,
    quantity
)
PK: player_id, card_id
FK: player_id REFERENCES player(player_id)
FK: card_id REFERENCES card(card_id)

```
  
## chest_drop  
```
chest_drop(
    chest_level,
    card_id,
    upgrade_rate,
    quantity
)
PK: chest_level, card_id
FK: chest_level REFERENCES chest(chest_level)
FK: card_id REFERENCES card(card_id)

```
  
## upgrade_rule  
```
upgrade_rule(
    rarity_id,
    level_number,
    required_count,
    gold_required
)
PK: rarity_id, level_number
FK: rarity_id REFERENCES card_rarity(rarity_id)

```
## 文字版说明  
根据 E-R 图到关系模式的转换原则，首先将独立实体 player、chest、card、card_rarity 分别转换为对应的关系模式，并将实体的标识符作为主键。对于 card 的泛化层次，将超类 card 的主键 card_id 同时作为子类 troop、building、spell 的主键和外键。对于 player 与 card 之间的多对多联系 ownership，将其转换为独立关系模式，并以 player_id 和 card_id 作为联合主键。对于 chest 与 card 之间的多对多联系 chest_drop，同样转换为独立关系模式，并以 chest_level 和 card_id 作为联合主键。对于 card 与 card_rarity之间的一对多联系，将一端 card_rarity 的主键 rarity_id 加入多端 card 中作为外键。对于 card_rarity 与 upgrade_rule 之间的一对多联系，将 rarity_id 加入 upgrade_rule 中作为外键，并与 level_number 共同组成联合主键，以表示不同稀有度在不同等级下对应不同的升级规则。  
