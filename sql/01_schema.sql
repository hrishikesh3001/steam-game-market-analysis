-- utf8mb4 so non-latin game names and emoji are stored correctly
create database if not exists steam_market
  character set utf8mb4 collate utf8mb4_0900_ai_ci;
use steam_market;

-- drop in this order because game_genres depends on the other two
drop table if exists game_genres;
drop table if exists genres;
drop table if exists games;

-- one row per game: price, timing, owners, reviews and indie questions use this table
create table games (
  app_id               int unsigned  not null,
  name                 varchar(1000) not null,
  release_dt           date          not null,
  release_year         smallint      not null,
  release_month        tinyint       not null,
  price                decimal(8,2)  not null,   -- decimal, not float, so money does not round oddly
  is_free              boolean       not null,
  owners_min           int unsigned  not null,   -- steam gives ranges, not exact counts
  owners_max           int unsigned  not null,
  owners_mid           decimal(12,1) not null,   -- rough estimate: (min + max) / 2
  has_owner_data       boolean       not null,   -- false when the range is "0 - 0"
  peak_ccu             int unsigned  not null,
  metacritic_score     tinyint unsigned not null, -- 0 means no score
  positive             int unsigned  not null,
  negative             int unsigned  not null,
  total_reviews        int unsigned  not null,
  positive_share       decimal(5,4)  null,       -- null below the 20-review cutoff
  avg_playtime_forever int unsigned  not null,   -- minutes
  developers           text          null,       -- can list several names, so no length limit
  publishers           text          null,
  is_stub              boolean       not null,
  is_non_game          boolean       not null,
  in_scope             boolean       not null,   -- 2014-2025, not a stub, not software or video
  primary key (app_id)
);

-- one row per genre value (33 in total); the type lets us keep only the 9 real genres
create table genres (
  genre_id   int auto_increment primary key,
  genre_name varchar(100) not null unique,
  genre_type enum('genre','label','content','software','media') not null
);

-- bridge table: one row per game and genre pair, which is where multi-counting comes from
create table game_genres (
  app_id   int unsigned not null,
  genre_id int          not null,
  primary key (app_id, genre_id),   -- stops the same pair appearing twice
  foreign key (app_id)   references games(app_id),
  foreign key (genre_id) references genres(genre_id)
);

show tables;