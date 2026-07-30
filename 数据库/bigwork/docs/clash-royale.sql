/*==============================================================*/
/* DBMS name:      MySQL 5.0                                    */
/* Created on:     2026/5/10                                    */
/*==============================================================*/

SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

drop table if exists chest_drop;
drop table if exists ownership;
drop table if exists upgrade_rule;
drop table if exists building;
drop table if exists spell;
drop table if exists troop;
drop table if exists card;
drop table if exists chest;
drop table if exists card_rarity;
drop table if exists player;

/*==============================================================*/
/* Table: player                                                */
/*==============================================================*/
create table player
(
   player_id            int not null auto_increment,
   nickname             varchar(64) not null,
   trophies             int default 0,
   arena                int default 0,
   gold                 int default 1000,
   gems                 int default 100,
   last_login           datetime,
   primary key (player_id)
);

/*==============================================================*/
/* Table: card_rarity                                           */
/*==============================================================*/
create table card_rarity
(
   rarity_id            varchar(64) not null,
   rarity_name          varchar(64) not null,
   primary key (rarity_id)
);

/*==============================================================*/
/* Table: chest                                                 */
/*==============================================================*/
create table chest
(
   chest_level          int not null,
   chest_name          varchar(64) not null,
   upgrade_rate         float not null,
   primary key (chest_level)
);

/*==============================================================*/
/* Table: card                                                  */
/*==============================================================*/
create table card
(
   card_id              int not null auto_increment,
   rarity_id            varchar(64) not null,
   card_name            varchar(64) not null,
   elixir_cost          int not null,
   unlock_arena         int not null,
   card_type            enum('troop', 'spell', 'building') not null,
   primary key (card_id),
   foreign key (rarity_id) references card_rarity (rarity_id)
);

/*==============================================================*/
/* Table: troop                                                 */
/*==============================================================*/
create table troop
(
   card_id              int not null,
   hit_points           int not null,
   damage               int not null,
   attack_speed         float not null,
   targets_air          bool default 0,
   primary key (card_id),
   foreign key (card_id) references card (card_id)
);

/*==============================================================*/
/* Table: spell                                                 */
/*==============================================================*/
create table spell
(
   card_id              int not null,
   radius               float not null,
   duration             decimal(5,2) not null,
   damage               int not null,
   primary key (card_id),
   foreign key (card_id) references card (card_id)
);

/*==============================================================*/
/* Table: building                                              */
/*==============================================================*/
create table building
(
   card_id              int not null,
   lifetime             decimal(5,2) not null,
   hit_points           int not null,
   producible           bool default 0,
   primary key (card_id),
   foreign key (card_id) references card (card_id)
);

/*==============================================================*/
/* Table: upgrade_rule                                          */
/*==============================================================*/
create table upgrade_rule
(
   level_number         int not null,
   rarity_id            varchar(64) not null,
   required_count       int not null,
   gold_required        int not null,
   primary key (level_number, rarity_id),
   foreign key (rarity_id) references card_rarity (rarity_id)
);

/*==============================================================*/
/* Table: ownership                                             */
/*==============================================================*/
create table ownership
(
   card_id              int not null,
   player_id            int not null,
   current_level        int not null default 1,
   quantity             int not null default 1,
   primary key (card_id, player_id),
   foreign key (card_id) references card (card_id),
   foreign key (player_id) references player (player_id)
);

/*==============================================================*/
/* Table: chest_drop                                            */
/*==============================================================*/
create table chest_drop
(
   card_id              int not null,
   chest_level          int not null,
   quantity             int default 1,
   primary key (card_id, chest_level),
   foreign key (card_id) references card (card_id),
   foreign key (chest_level) references chest (chest_level)
);
