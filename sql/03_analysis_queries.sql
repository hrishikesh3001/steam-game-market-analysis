-- All queries start from v_games (in-scope games, 2014-2025).
-- owner shares use only games with owner data; "0 - 0" is treated as missing, not zero.
-- pct_20k_plus = share of games whose estimated owners start at 20,000 or more.
use steam_market;

-- q1a: release timing by year
select release_year,
       count(*) as games,
       round(100 * avg(is_free), 1) as pct_free,
       round(100 * avg(case when has_owner_data then owners_min >= 20000 end), 1) as pct_20k_plus
from v_games
group by release_year
order by release_year;

-- q1b: release timing by month (all years combined)
select release_month,
       count(*) as games,
       round(100 * avg(case when has_owner_data then owners_min >= 20000 end), 1) as pct_20k_plus
from v_games
group by release_month
order by release_month;

-- q2: price band against reach and reception
select price_band,
       count(*) as games,
       round(100 * avg(case when has_owner_data then owners_min >= 20000 end), 1)  as pct_20k_plus,
       round(100 * avg(case when has_owner_data then owners_min >= 100000 end), 1) as pct_100k_plus,
       count(positive_share) as games_with_share,   -- only games with 20+ reviews
       round(100 * avg(positive_share), 1) as avg_positive_pct
from v_games
group by price_band
order by price_band;

-- q3: genre saturation (real genres only; a game with 2 genres is counted in both)
select g.genre_name,
       count(*) as games,
       count(case when v.release_year >= 2023 then 1 end) as games_2023_2025,
       round(100 * avg(case when v.has_owner_data then v.owners_min >= 20000 end), 1)  as pct_20k_plus,
       round(100 * avg(case when v.has_owner_data then v.owners_min >= 100000 end), 1) as pct_100k_plus
from v_games v
join game_genres gg on gg.app_id = v.app_id
join genres g on g.genre_id = gg.genre_id
where g.genre_type = 'genre'
group by g.genre_name
order by games desc;

-- q4: indie vs established publishers (games with no publisher are left out)
select studio_type,
       count(*) as games,
       round(avg(price), 2) as avg_price,
       round(100 * avg(is_free), 1) as pct_free,
       round(100 * avg(case when has_owner_data then owners_min >= 20000 end), 1)  as pct_20k_plus,
       round(100 * avg(case when has_owner_data then owners_min >= 100000 end), 1) as pct_100k_plus,
       count(positive_share) as games_with_share,
       round(100 * avg(positive_share), 1) as avg_positive_pct
from v_games
where studio_type is not null
group by studio_type;