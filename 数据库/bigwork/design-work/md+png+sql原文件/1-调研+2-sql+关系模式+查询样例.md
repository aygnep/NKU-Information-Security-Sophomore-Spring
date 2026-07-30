# **1.应用领域调研与需求描述**
## **1. 应用背景**
随着移动端策略卡牌类游戏的发展，玩家在游戏中通常需要通过收集卡牌、升级卡牌、获取资源以及开启宝箱等方式提升账号实力。以 Clash Royale 类游戏为代表，这类游戏的核心玩法不仅包括实时对战，还包括长期的卡牌收集与养成系统。  
在此类游戏中，玩家拥有一定数量的金币、宝石、奖杯数、竞技场等级等账号数据；游戏中存在大量不同类型的卡牌，例如军队卡牌、建筑卡牌和法术卡牌；不同卡牌具有不同的稀有度，不同稀有度和等级又对应不同的升级消耗。玩家可以通过开启不同等级的宝箱获得不同数量、不同稀有度的卡牌，从而逐步提升卡牌等级。  
本数据库系统主要面向 **卡牌养成与宝箱掉落管理场景**，用于管理玩家信息、卡牌信息、玩家拥有的卡牌数量与等级、卡牌稀有度、卡牌升级规则、宝箱等级以及宝箱掉落规则等数据。该系统可以作为游戏后台管理系统的一部分，为玩家卡牌成长、奖励发放和资源管理提供数据支持。  
  
## **2. 系统总体需求**
本系统需要完成对类 Clash Royale 游戏中核心数据的管理，主要包括玩家管理、卡牌管理、卡牌分类管理、稀有度管理、玩家卡牌持有管理、升级规则管理以及宝箱掉落规则管理。  
系统应能够记录每个玩家的基本账号信息和资源情况，记录游戏中所有卡牌的基础属性，并根据卡牌的具体类型区分为军队卡牌、建筑卡牌和法术卡牌。系统还需要维护卡牌稀有度信息，例如普通、稀有、史诗、传奇等类别，并根据不同稀有度和等级设置对应的升级所需卡牌数量和金币数量。  
此外，系统还需要描述不同等级宝箱的升级概率和掉落规则。例如，高等级宝箱可能掉落更多数量的卡牌，也可能具有更高概率掉落高稀有度卡牌。通过宝箱掉落规则，系统能够描述某种宝箱等级会掉落哪些稀有度的卡牌，以及每类卡牌的掉落数量。  
  
## **3. 主要用户与使用场景**
本系统的主要使用对象可以分为两类：  
第一类是普通游戏玩家。玩家在游戏过程中拥有账号资源，包括金币、宝石、奖杯数量、竞技场等级等。玩家可以通过开启宝箱获得卡牌，也可以消耗已有卡牌和金币对卡牌进行升级。系统需要记录玩家当前拥有的每一张卡牌的等级和数量。  
第二类是游戏后台管理员或策划人员。管理员需要维护游戏中的卡牌数据、稀有度数据、升级规则和宝箱掉落规则。例如，当游戏新增一种卡牌时，需要录入卡牌名称、圣水消耗、所属竞技场、卡牌类型和稀有度；当游戏平衡性调整时，也可能需要修改不同等级卡牌升级所需的卡牌数量和金币数量。  
  
## **4. 功能需求描述**
## **4.1 玩家信息管理需求**
系统需要记录玩家的基本信息，包括玩家编号、昵称、奖杯数、当前竞技场等级、金币数量、宝石数量和最后登录时间。  
每个玩家在系统中具有唯一的玩家编号，用于区分不同玩家。玩家昵称用于在游戏中展示身份。奖杯数反映玩家的对战成绩，竞技场等级用于表示玩家当前所处的游戏阶段。金币和宝石是玩家用于卡牌升级和其他游戏操作的重要资源。最后登录时间用于记录玩家最近一次进入游戏的时间，方便后续进行活跃度分析或账号管理。  
玩家信息应满足以下要求：  
1. 每个玩家必须拥有唯一的玩家编号；  
2. 玩家昵称可以重复，但玩家编号不能重复；  
3. 玩家金币、宝石、奖杯数等数值应为非负数；  
4. 系统需要能够查询某个玩家当前拥有的资源情况和卡牌情况。  
## **4.2 卡牌信息管理需求**
系统需要维护游戏中的所有卡牌信息。每张卡牌具有唯一的卡牌编号、卡牌名称、圣水消耗、解锁竞技场等基础属性。  
卡牌编号用于唯一标识一张卡牌。卡牌名称用于显示卡牌的名称。圣水消耗表示玩家在战斗中使用该卡牌所需的资源。解锁竞技场表示玩家达到某个竞技场等级后才能获得或使用该卡牌。  
卡牌根据功能不同，可以分为三种子类型：军队卡牌、建筑卡牌和法术卡牌。  
军队卡牌具有生命值、伤害值、攻击速度以及是否对空等属性，适合表示游戏中的作战单位。  
建筑卡牌具有持续时间、生命值以及是否可以生产单位等属性，适合表示防御建筑或生成类建筑。  
法术卡牌具有作用半径、持续时间和伤害值等属性，适合表示范围性技能或即时效果技能。  
卡牌信息应满足以下要求：  
1. 每张卡牌必须拥有唯一的卡牌编号；  
2. 每张卡牌必须属于某一种稀有度；  
3. 每张卡牌可以进一步划分为军队、建筑或法术三种类型之一；  
4. 不同类型的卡牌具有不同的扩展属性；  
5. 系统需要能够按照卡牌名称、稀有度、类型或解锁竞技场查询卡牌信息。  
## **4.3 卡牌稀有度管理需求**
系统需要维护卡牌稀有度信息。稀有度用于表示卡牌的获取难度和培养成本，例如普通卡、稀有卡、史诗卡、传奇卡等。  
每种稀有度具有唯一的稀有度编号和稀有度名称。卡牌与稀有度之间存在关联关系，即一张卡牌只能属于一种稀有度，而一种稀有度可以对应多张卡牌。  
稀有度信息在系统中具有重要作用。一方面，它会影响宝箱掉落规则，不同等级宝箱可能对应不同稀有度卡牌的掉落数量；另一方面，它会影响升级规则，不同稀有度的卡牌在不同等级升级时所需要的卡牌数量和金币数量可能不同。  
稀有度管理应满足以下要求：  
1. 每种稀有度必须拥有唯一编号；  
2. 稀有度名称不能随意重复；  
3. 每张卡牌必须关联一种稀有度；  
4. 系统可以根据稀有度查询该稀有度下的全部卡牌；  
5. 系统可以根据稀有度维护对应的升级规则和掉落规则。  
## **4.4 玩家卡牌持有管理需求**
玩家与卡牌之间存在多对多关系。一个玩家可以拥有多张不同卡牌，一张卡牌也可以被多个玩家拥有。因此，系统需要设置玩家卡牌持有关系，用于记录某个玩家拥有某张卡牌的当前等级和数量。  
该关系中需要记录玩家编号、卡牌编号、当前等级和当前持有数量。当前等级表示该玩家拥有的这张卡牌已经升级到的等级，数量表示该玩家当前剩余的该卡牌数量，通常用于判断是否满足升级条件。  
玩家卡牌持有管理应满足以下要求：  
1. 一个玩家可以拥有多张卡牌；  
2. 一张卡牌可以被多个玩家拥有；  
3. 同一个玩家对同一张卡牌只能有一条持有记录；  
4. 系统需要记录玩家拥有该卡牌的当前等级；  
5. 系统需要记录玩家当前拥有该卡牌的数量；  
6. 当玩家通过宝箱获得卡牌时，系统应增加对应卡牌的持有数量；  
7. 当玩家升级卡牌时，系统应减少对应卡牌数量和金币数量，同时提升该卡牌等级。  
## **4.5 卡牌升级规则管理需求**
卡牌升级是卡牌养成系统的核心功能之一。不同稀有度、不同等级的卡牌升级所需资源不同，因此系统需要维护卡牌升级规则。  
升级规则主要包括等级编号、升级所需卡牌数量和升级所需金币数量。系统可以根据卡牌的稀有度和当前等级，查询该卡牌升级到下一等级所需的资源。  
例如，普通卡牌从 1 级升到 2 级可能只需要较少数量的卡牌和金币，而高等级或高稀有度卡牌升级时可能需要更多卡牌和金币。通过升级规则表，系统可以灵活管理不同等级、不同稀有度卡牌的升级条件。  
升级规则应满足以下要求：  
1. 每条升级规则应对应一个等级；  
2. 升级规则需要记录所需卡牌数量；  
3. 升级规则需要记录所需金币数量；  
4. 不同稀有度的卡牌可以具有不同的升级消耗；  
5. 当玩家升级卡牌时，系统需要检查玩家是否拥有足够的卡牌数量和金币；  
6. 若资源充足，则系统扣除对应资源并提升卡牌等级；  
7. 若资源不足，则系统不允许升级。  
## **4.6 宝箱信息管理需求**
宝箱是玩家获得卡牌的重要途径。系统需要维护不同等级宝箱的信息，包括宝箱等级和升级概率。  
宝箱等级用于区分不同类型或不同品质的宝箱。升级概率用于表示宝箱在奖励生成或成长过程中提升等级的概率。一般来说，宝箱等级越高，掉落奖励越丰富，也越可能掉落高稀有度卡牌。  
宝箱信息管理应满足以下要求：  
1. 每个宝箱等级必须唯一；  
2. 宝箱需要记录对应的升级概率；  
3. 不同等级宝箱可以对应不同的掉落规则；  
4. 系统需要能够查询某一等级宝箱的基础信息；  
5. 系统需要能够根据宝箱等级查询该宝箱可能掉落的卡牌稀有度和数量。  
## **4.7 宝箱掉落规则管理需求**
宝箱掉落规则用于描述不同等级宝箱可以掉落哪些稀有度的卡牌，以及对应的掉落数量。由于宝箱等级与卡牌稀有度之间存在多对多关系，因此需要通过宝箱掉落规则进行管理。  
例如，一个低级宝箱可能主要掉落普通卡和少量稀有卡，而高级宝箱可能掉落更多数量的卡牌，并且包含史诗卡或传奇卡的概率更高。系统通过宝箱等级、卡牌稀有度、升级概率和掉落数量等信息描述宝箱奖励机制。  
宝箱掉落规则应满足以下要求：  
1. 一个宝箱等级可以对应多种卡牌稀有度；  
2. 一种卡牌稀有度也可以出现在多个宝箱等级的掉落规则中；  
3. 每条掉落规则需要记录宝箱等级、卡牌稀有度和掉落数量；  
4. 系统可以根据宝箱等级查询该宝箱的全部掉落规则；  
5. 系统可以根据卡牌稀有度查询哪些宝箱可能掉落该稀有度卡牌；  
6. 当玩家开启宝箱时，系统可以根据宝箱等级和掉落规则生成奖励，并增加玩家对应卡牌的持有数量。  
## **5. 业务流程描述**
本系统的典型业务流程如下：  
首先，系统维护基础数据，包括玩家信息、卡牌信息、卡牌稀有度、宝箱等级、宝箱掉落规则和升级规则。  
当玩家获得宝箱并开启宝箱时，系统根据宝箱等级查询对应的掉落规则，确定该宝箱可能掉落的卡牌稀有度和数量。随后，系统在对应稀有度的卡牌中生成具体卡牌奖励，并将奖励卡牌加入玩家的卡牌持有记录中。如果玩家此前已经拥有该卡牌，则增加卡牌数量；如果玩家此前没有该卡牌，则新增一条玩家卡牌持有记录。  
当玩家希望升级某张卡牌时，系统首先查询玩家当前拥有该卡牌的等级和数量，再根据该卡牌的稀有度和当前等级查询升级规则，判断玩家是否拥有足够的卡牌数量和金币。如果满足升级条件，系统扣除相应数量的卡牌和金币，并将该卡牌等级提升一级；如果不满足升级条件，系统提示资源不足，升级失败。  
后台管理员可以根据游戏平衡性需求维护卡牌数据、稀有度数据、升级规则和宝箱掉落规则。例如，当某类卡牌升级成本过高时，可以调整对应升级规则；当某等级宝箱奖励过低时，可以修改对应掉落数量或掉落稀有度配置。  
  
## **6. 数据管理需求总结**
根据上述需求，本系统至少需要管理以下几类核心数据：  
1. 玩家数据：包括玩家编号、昵称、奖杯数、竞技场等级、金币、宝石和最后登录时间；  
2. 卡牌数据：包括卡牌编号、卡牌名称、圣水消耗和解锁竞技场；  
3. 卡牌类型数据：包括军队卡牌、建筑卡牌和法术卡牌的特有属性；  
4. 稀有度数据：包括稀有度编号和稀有度名称；  
5. 玩家卡牌持有数据：包括玩家编号、卡牌编号、当前等级和持有数量；  
6. 升级规则数据：包括等级编号、所需卡牌数量和所需金币数量；  
7. 宝箱数据：包括宝箱等级和升级概率；  
8. 宝箱掉落规则数据：包括宝箱等级、卡牌稀有度和掉落数量。  
这些数据之间具有较强的关联性。玩家与卡牌之间是多对多关系，卡牌与稀有度之间是一对多关系，宝箱等级与卡牌稀有度之间也是多对多关系，卡牌与不同子类型之间体现了泛化与特化关系。因此，该应用场景适合使用 ER 图或 CDM 图进行概念建模，并进一步转换为关系模式。  
  
## **7. 系统边界说明**
本系统主要关注类 Clash Royale 游戏中的 **卡牌养成与宝箱掉落管理模块**，不重点实现完整的实时对战系统。因此，战斗匹配、实时攻击过程、战斗日志、排行榜、公会系统、好友系统、商城支付系统等内容不作为本次数据库设计的核心范围。  
本次数据库设计的重点是保证玩家、卡牌、卡牌类型、稀有度、升级规则、宝箱和掉落规则之间的数据关系清晰合理，能够满足卡牌收集、卡牌升级和宝箱奖励管理等基本需求。  
# 2.a&b-ER图+ER转关系模式
<view type="2">

  <file token="BGEgbtPPcoLwt2xcTVjcwexWnhf" name="5A354B34-E95F-4896-856F-33193367B61A.pdf"/>

</view>

## **player**
```plaintext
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

## **chest**
```plaintext
chest(
    chest_level,
    upgrade_rate
)
PK: chest_level
```

## **card_rarity**
```plaintext
card_rarity(
    rarity_id,
    rarity_name
)
PK: rarity_id
```

## **card**
```plaintext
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

## **troop**
```plaintext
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

## **building**
```plaintext
building(
    card_id,
    lifetime,
    hit_points,
    producible
)
PK: card_id
FK: card_id REFERENCES card(card_id)
```

## **spell**
```plaintext
spell(
    card_id,
    radius,
    duration,
    damage
)
PK: card_id
FK: card_id REFERENCES card(card_id)
```

## **ownership**
```plaintext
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

## **chest_drop**
```plaintext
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

## **upgrade_rule**
```plaintext
upgrade_rule(
    rarity_id,
    level_number,
    required_count,
    gold_required
)
PK: rarity_id, level_number
FK: rarity_id REFERENCES card_rarity(rarity_id)
```

## **文字版说明**
根据 E-R 图到关系模式的转换原则，首先将独立实体 player、chest、card、card_rarity 分别转换为对应的关系模式，并将实体的标识符作为主键。
对于 card 的泛化层次，将超类 card 的主键 card_id 同时作为子类 troop、building、spell 的主键和外键。
对于 player 与 card 之间的多对多联系 ownership，将其转换为独立关系模式，并以 player_id 和 card_id 作为联合主键。
对于 chest 与 card 之间的多对多联系 chest_drop，同样转换为独立关系模式，并以 chest_level 和 card_id 作为联合主键。
对于 card 与 card_rarity之间的一对多联系，将一端 card_rarity 的主键 rarity_id 加入多端 card 中作为外键。
对于 card_rarity 与 upgrade_rule 之间的一对多联系，将 rarity_id 加入 upgrade_rule 中作为外键，并与 level_number 共同组成联合主键，以表示不同稀有度在不同等级下对应不同的升级规则。  
# 2.c-用sql创建关系模式
```plaintext
CREATE DATABASE IF NOT EXISTS clash_royale_db
DEFAULT CHARACTER SET utf8mb4
DEFAULT COLLATE utf8mb4_unicode_ci;

USE clash_royale_db;
```

## **1. 玩家表**
```plaintext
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

## **2. 卡牌稀有度表**
```plaintext
CREATE TABLE card_rarity (
    rarity_id INT NOT NULL,
    rarity_name VARCHAR(64) NOT NULL,

    PRIMARY KEY (rarity_id),
    UNIQUE (rarity_name)
);
```

## **3. 卡牌表**
```plaintext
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

## **4. 军队卡牌表**
```plaintext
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

## **5. 建筑卡牌表**
```plaintext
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

## **6. 法术卡牌表**
```plaintext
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

## **7. 玩家卡牌拥有关系表**
```plaintext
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

## **8. 宝箱表**
```plaintext
CREATE TABLE chest (
    chest_level INT NOT NULL,
    upgrade_rate FLOAT NOT NULL,

    PRIMARY KEY (chest_level),

    CHECK (chest_level >= 1),
    CHECK (upgrade_rate >= 0 AND upgrade_rate <= 1)
);
```

## **9. 宝箱掉落规则表**
```plaintext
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

## **10. 卡牌升级规则表**
```plaintext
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

## **四、最终建表顺序**
为了避免外键引用不存在的表，建表顺序如下：  
```plaintext
player
card_rarity
card
troop
building
spell
ownership
chest
chest_drop
upgrade_rule
```

其中 player 和 card_rarity 谁先建都可以，因为它们没有依赖其他表。
card 必须在 card_rarity 之后创建。
troop、building、spell、ownership、chest_drop 都依赖 card。
upgrade_rule 依赖 card_rarity。  
# 2.d-查询语句样例
表名按照前面 SQL 建表语句中的小写形式来写。  
## **1. 单表查询**
**查询奖杯数大于 3000 的玩家信息。**  
```plaintext
SELECT 
    player_id,
    nickname,
    trophies,
    arena,
    gold,
    gems
FROM player
WHERE trophies > 3000;
```

只涉及 player 一张表，属于单表查询。  
  
## **2. 多表连接查询**
**查询所有卡牌的名称、圣水消耗、解锁竞技场以及对应的稀有度名称。**  
```plaintext
SELECT
    c.card_id,
    c.card_name,
    c.elixir_cost,
    c.unlock_arena,
    r.rarity_name
FROM card c
JOIN card_rarity r
    ON c.rarity_id = r.rarity_id;
```

连接了 card 和 card_rarity 两张表，用于查询卡牌及其稀有度信息，属于多表连接查询。  
  
## **3. 多表嵌套查询**
**查询拥有“Legendary”稀有度卡牌的玩家信息。**  
```plaintext
SELECT
    p.player_id,
    p.nickname,
    p.trophies,
    p.arena
FROM player p
WHERE p.player_id IN (
    SELECT o.player_id
    FROM ownership o
    WHERE o.card_id IN (
        SELECT c.card_id
        FROM card c
        WHERE c.rarity_id = (
            SELECT r.rarity_id
            FROM card_rarity r
            WHERE r.rarity_name = 'Legendary'
        )
    )
);
```

该查询通过嵌套子查询，先找到稀有度为 Legendary 的卡牌，再查找拥有这些卡牌的玩家，属于多表嵌套查询。  
如果你的数据里稀有度名称使用中文，也可以改成：  
```plaintext
WHERE r.rarity_name = '传奇'
```

  
## **4. EXISTS 查询**
**查询至少拥有一张卡牌数量大于 50 的玩家。**  
```plaintext
SELECT
    p.player_id,
    p.nickname,
    p.trophies,
    p.arena
FROM player p
WHERE EXISTS (
    SELECT 1
    FROM ownership o
    WHERE o.player_id = p.player_id
      AND o.quantity > 50
);
```

该查询使用 EXISTS 判断某个玩家是否存在至少一条满足条件的卡牌拥有记录，属于 EXISTS 查询。  
  
## **5. 聚合操作查询**
**查询每个玩家拥有的卡牌种类数和卡牌总数量。**  
```plaintext
SELECT
    p.player_id,
    p.nickname,
    COUNT(o.card_id) AS card_type_count,
    SUM(o.quantity) AS total_card_quantity
FROM player p
LEFT JOIN ownership o
    ON p.player_id = o.player_id
GROUP BY
    p.player_id,
    p.nickname;
```

该查询使用了 COUNT() 和 SUM() 聚合函数，统计每个玩家拥有的卡牌种类数量和卡牌总数量，属于聚合操作查询。  
  
## **汇总版**
```plaintext
-- 1. 单表查询：查询奖杯数大于 3000 的玩家
SELECT 
    player_id,
    nickname,
    trophies,
    arena,
    gold,
    gems
FROM player
WHERE trophies > 3000;


-- 2. 多表连接查询：查询卡牌及其稀有度信息
SELECT
    c.card_id,
    c.card_name,
    c.elixir_cost,
    c.unlock_arena,
    r.rarity_name
FROM card c
JOIN card_rarity r
    ON c.rarity_id = r.rarity_id;


-- 3. 多表嵌套查询：查询拥有 Legendary 稀有度卡牌的玩家
SELECT
    p.player_id,
    p.nickname,
    p.trophies,
    p.arena
FROM player p
WHERE p.player_id IN (
    SELECT o.player_id
    FROM ownership o
    WHERE o.card_id IN (
        SELECT c.card_id
        FROM card c
        WHERE c.rarity_id = (
            SELECT r.rarity_id
            FROM card_rarity r
            WHERE r.rarity_name = 'Legendary'
        )
    )
);


-- 4. EXISTS 查询：查询至少拥有一张数量大于 50 的卡牌的玩家
SELECT
    p.player_id,
    p.nickname,
    p.trophies,
    p.arena
FROM player p
WHERE EXISTS (
    SELECT 1
    FROM ownership o
    WHERE o.player_id = p.player_id
      AND o.quantity > 50
);


-- 5. 聚合操作查询：统计每个玩家拥有的卡牌种类数和卡牌总数量
SELECT
    p.player_id,
    p.nickname,
    COUNT(o.card_id) AS card_type_count,
    SUM(o.quantity) AS total_card_quantity
FROM player p
LEFT JOIN ownership o
    ON p.player_id = o.player_id
GROUP BY
    p.player_id,
    p.nickname;
```


