use steam_market;

create or replace view v_games as
with pub as (
  -- window function: attaches the number of in-scope games from the same publisher
  -- to every row, without collapsing rows the way group by does
  select app_id,
         count(*) over (partition by publishers) as publisher_titles
  from games
  where in_scope and publishers is not null
)
select g.app_id, g.name, g.release_year, g.release_month,
       g.price, g.is_free,
       g.owners_min, g.owners_max, g.owners_mid, g.has_owner_data,
       g.total_reviews, g.positive_share,
       g.developers, g.publishers,
       p.publisher_titles,
       -- cutoff of 5 sits at the break in the publisher size distribution;
       -- games with no publisher get null and stay out of the comparison
       case when p.publisher_titles <= 5 then 'indie'
            when p.publisher_titles >  5 then 'established' end as studio_type,
       (g.developers = g.publishers) as self_published,
       -- numbered labels so the bands sort in the right order in power bi
       case when g.is_free      then '1 free'
            when g.price < 5    then '2 under 5'
            when g.price < 10   then '3 5 to 9.99'
            when g.price < 20   then '4 10 to 19.99'
            when g.price < 30   then '5 20 to 29.99'
            else                     '6 30 and over' end as price_band
from games g
left join pub as p 
on p.app_id = g.app_id
where g.in_scope;

-- check 1: should be exactly 111101
select count(*) as in_scope_games from v_games;

-- check 2: expect indie 78419, established 32168, null 514
select studio_type, count(*) as games from v_games group by studio_type;

-- check 3: the known companies should all be established
select publishers, studio_type, count(*) as titles
from v_games
where publishers in ('Valve', 'Capcom', 'Electronic Arts', 'Devolver Digital', 'Square Enix')
group by publishers, studio_type;