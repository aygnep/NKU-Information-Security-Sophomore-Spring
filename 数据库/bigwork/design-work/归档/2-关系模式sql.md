# 2-关系模式sql  
```
CREATE DATABASE IF NOT EXISTS clash_royale_db
DEFAULT CHARACTER SET utf8mb4
DEFAULT COLLATE utf8mb4_unicode_ci;

USE clash_royale_db;

```
  
## 1. 玩家表  
```
CREATE TABLE player (
    player_id INT NOT NULL,
    nickname VARCHAR(64) NOT NULL,
    trophies INT NOT NULL DEFAULT 0,
    arena INT NOT NULL DEFAULT 1,
    gold INT NOT NULL DEFAULT 0,
    gems INT NOT NULL DEFAULT 0,
    last_login DATETIME,

    PRIMARY KEY (player_id),

    CHECK (trophies >= 0),
    CHECK (arena >= 0),
    CHECK (gold >= 0),
    CHECK (gems >= 0)
);

```
  
## 2. 卡牌稀有度表  
```
CREATE TABLE card_rarity (
    rarity_id INT NOT NULL,
    rarity_name VARCHAR(64) NOT NULL,

    PRIMARY KEY (rarity_id),
    UNIQUE (rarity_name)
);

```
  
## 3. 卡牌表  
```
CREATE TABLE card (
    card_id INT NOT NULL,
    card_name VARCHAR(64) NOT NULL,
    elixir_cost INT NOT NULL,
    unlock_arena INT NOT NULL,
    rarity_id INT NOT NULL,

    PRIMARY KEY (card_id),

    CONSTRAINT fk_card_rarity
        FOREIGN KEY (rarity_id)
        REFERENCES card_rarity(rarity_id),

    CHECK (elixir_cost >= 0),
    CHECK (unlock_arena >= 0)
);

```
  
## 4. 军队卡牌表  
```
CREATE TABLE troop (
    card_id INT NOT NULL,
    hit_points INT NOT NULL,
    damage INT NOT NULL,
    attack_speed FLOAT NOT NULL,
    targets_air BOOLEAN NOT NULL DEFAULT FALSE,

    PRIMARY KEY (card_id),

    CONSTRAINT fk_troop_card
        FOREIGN KEY (card_id)
        REFERENCES card(card_id)
        ON DELETE CASCADE,

    CHECK (hit_points >= 0),
    CHECK (damage >= 0),
    CHECK (attack_speed >= 0)
);

```
  
## 5. 建筑卡牌表  
```
CREATE TABLE building (
    card_id INT NOT NULL,
    lifetime DECIMAL(5,2) NOT NULL,
    hit_points INT NOT NULL,
    producible BOOLEAN NOT NULL DEFAULT FALSE,

    PRIMARY KEY (card_id),

    CONSTRAINT fk_building_card
        FOREIGN KEY (card_id)
        REFERENCES card(card_id)
        ON DELETE CASCADE,

    CHECK (lifetime >= 0),
    CHECK (hit_points >= 0)
);

```
  
## 6. 法术卡牌表  
```
CREATE TABLE spell (
    card_id INT NOT NULL,
    radius FLOAT NOT NULL,
    duration DECIMAL(5,2) NOT NULL,
    damage INT NOT NULL,

    PRIMARY KEY (card_id),

    CONSTRAINT fk_spell_card
        FOREIGN KEY (card_id)
        REFERENCES card(card_id)
        ON DELETE CASCADE,

    CHECK (radius >= 0),
    CHECK (duration >= 0),
    CHECK (damage >= 0)
);

```
  
## 7. 玩家卡牌拥有关系表  
```
CREATE TABLE ownership (
    player_id INT NOT NULL,
    card_id INT NOT NULL,
    current_level INT NOT NULL DEFAULT 1,
    quantity INT NOT NULL DEFAULT 0,

    PRIMARY KEY (player_id, card_id),

    CONSTRAINT fk_ownership_player
        FOREIGN KEY (player_id)
        REFERENCES player(player_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_ownership_card
        FOREIGN KEY (card_id)
        REFERENCES card(card_id)
        ON DELETE CASCADE,

    CHECK (current_level >= 1),
    CHECK (quantity >= 0)
);

```
  
## 8. 宝箱表  
```
CREATE TABLE chest (
    chest_level INT NOT NULL,
    upgrade_rate FLOAT NOT NULL,

    PRIMARY KEY (chest_level),

    CHECK (chest_level >= 1),
    CHECK (upgrade_rate >= 0 AND upgrade_rate <= 1)
);

```
  
## 9. 宝箱掉落规则表  
```
CREATE TABLE chest_drop (
    chest_level INT NOT NULL,
    card_id INT NOT NULL,
    upgrade_rate FLOAT NOT NULL,
    quantity INT NOT NULL,

    PRIMARY KEY (chest_level, card_id),

    CONSTRAINT fk_chest_drop_chest
        FOREIGN KEY (chest_level)
        REFERENCES chest(chest_level)
        ON DELETE CASCADE,

    CONSTRAINT fk_chest_drop_card
        FOREIGN KEY (card_id)
        REFERENCES card(card_id)
        ON DELETE CASCADE,

    CHECK (upgrade_rate >= 0 AND upgrade_rate <= 1),
    CHECK (quantity >= 0)
);

```
  
## 10. 卡牌升级规则表  
```
CREATE TABLE upgrade_rule (
    rarity_id INT NOT NULL,
    level_number INT NOT NULL,
    required_count INT NOT NULL,
    gold_required INT NOT NULL,

    PRIMARY KEY (rarity_id, level_number),

    CONSTRAINT fk_upgrade_rule_rarity
        FOREIGN KEY (rarity_id)
        REFERENCES card_rarity(rarity_id)
        ON DELETE CASCADE,

    CHECK (level_number >= 1),
    CHECK (required_count >= 0),
    CHECK (gold_required >= 0)
);

```
  
## 四、最终建表顺序  
为了避免外键引用不存在的表，建表顺序如下：  
```
1. player
2. card_rarity
3. card
4. troop
5. building
6. spell
7. ownership
8. chest
9. chest_drop
10. upgrade_rule

```
其中 player 和 card_rarity 谁先建都可以，因为它们没有依赖其他表。 card 必须在 card_rarity 之后创建。 troop、building、spell、ownership、chest_drop 都依赖 card。 upgrade_rule 依赖 card_rarity。  
